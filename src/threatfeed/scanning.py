"""Check redacted Gitleaks results against the exact SGB rows of the scanned revision."""

import json
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .config import Settings, load
from .models import Failure, require

FEED = re.compile(r"feeds/(?:categories/[\w-]+/|vendors/[\w-]+/[\w-]+/)?(?:all|urls)(?:-\d+)?\.txt")
TOKEN = re.compile(rb"(?i)[?&#;]([a-z0-9_.-]*token)=([^&#;\s\"]+)")


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True, timeout=90).stdout


def inventory_lines(root: Path, state: str, revision: str) -> Iterator[bytes]:
    if revision:
        yield from git(
            "grep", "-h", "-F", "-e", '","url","', revision, "--", f"{state}/part-*.jsonl"
        ).splitlines()
    else:
        for path in (root / state).glob("part-*.jsonl"):
            with path.open("rb") as stream:
                for line in stream:
                    if b'","url","' in line:
                        yield line.rstrip(b"\n")


def sgb_rows(root: Path, cfg: Settings, revision: str) -> dict[bytes, set[bytes]]:
    sources = {
        k
        for k, src in cfg.sources.items()
        if src.enabled and src.adapter == "sgb" and src.redistribution
    }
    rows: dict[bytes, set[bytes]] = {}
    for raw in inventory_lines(root, cfg.state, revision):
        if b"token" not in raw.lower():
            continue
        row = json.loads(raw)
        if (
            row[1] == "url"
            and row[2] in sources
            and row[3].isdigit()
            and row[-1].get("type") == "url"
        ):
            value = row[0].encode()
            if TOKEN.search(value):
                rows.setdefault(value, set()).add(raw)
    return rows


FLAGS = [
    "--redact",
    "--ignore-gitleaks-allow",
    "--exit-code=42",
    "--report-format=json",
    "--report-path=-",
]


def rescan_line(
    item: dict[str, Any], line: bytes, rows: dict[bytes, set[bytes]], inventory: bool
) -> bool:
    result = subprocess.run(
        ["gitleaks", "stdin", *FLAGS], input=line + b"\n", capture_output=True, timeout=10
    )
    if result.returncode != 42:
        return False
    hits = json.loads(result.stdout)
    if not isinstance(hits, list) or len(hits) != 1:
        return False
    hit = hits[0]
    return bool(
        hit["StartLine"] == 1
        and hit["Match"] == item["Match"]
        and hit["StartColumn"] - item["StartColumn"] == hit["EndColumn"] - item["EndColumn"]
        and token_finding(hit, line, rows, inventory)
    )


def token_finding(
    item: dict[str, Any],
    line: bytes,
    rows: dict[bytes, set[bytes]],
    inventory: bool,
    *,
    retry: bool = False,
) -> bool:
    # A finding elsewhere on the same line, even in the same URL, still blocks release.
    if item["RuleID"] != "generic-api-key" or item["StartLine"] != item["EndLine"]:
        return False
    if inventory:
        value = json.loads(line)[0].encode()
        if line not in rows.get(value, set()) or not line.startswith(b'["' + value + b'"'):
            return False
        offset = 2
    else:
        value, offset = line, 0
        if value not in rows:
            return False
    query = min((i for i in (value.find(b"?"), value.find(b"#")) if i >= 0), default=len(value))
    # The scanner can count the closing JSON quote in its inclusive byte range.
    quote = int(inventory and item["Match"].endswith('"'))
    shifted = False
    for match in TOKEN.finditer(value, query):
        if item["Match"] != match[1].decode() + "=REDACTED" + '"' * quote:
            continue
        start = item["StartColumn"] - 1 - offset - match.start(1)
        end = item["EndColumn"] - quote - offset - match.end(2)
        if abs(start) <= 1 and abs(end) <= 1:
            return True
        # A split line can have chunk-relative columns. Never widen the tolerance.
        if 1 <= item["StartColumn"] <= item["EndColumn"] and start == end < -1:
            shifted = True
    if retry and shifted:
        print("Gitleaks sütun kayması, tek satır yeniden denetleniyor.")
        return rescan_line(item, line, rows, inventory)
    return False


def reviewed(items: list[dict[str, Any]], cfg: Settings, root: Path, history: bool) -> bool:
    def location(item: dict[str, Any]) -> tuple[str, str, int]:
        return item["Commit"] if history else "", item["File"], item["StartLine"]

    counts = Counter(location(item) for item in items)
    cache: dict[str, dict[bytes, set[bytes]]] = {}
    for item in items:
        if item["RuleID"] != "generic-api-key":
            return False
        rev = item["Commit"] if history else ""
        name = item["File"] if history else str(Path(item["File"]).relative_to(root))
        inv = bool(re.fullmatch(re.escape(cfg.state) + r"/part-\d+\.jsonl", name))
        if not (inv or FEED.fullmatch(name)):
            return False
        if history:
            if not re.fullmatch("[0-9a-f]{40}", rev):
                return False
            git("merge-base", "--is-ancestor", rev, "refs/remotes/origin/" + cfg.branch)
        if rev not in cache:
            cache[rev] = sgb_rows(root, cfg, rev)
        data = git("cat-file", "blob", rev + ":" + name) if history else (root / name).read_bytes()
        number = item["StartLine"]
        if number < 1 or not token_finding(
            item, data.splitlines()[number - 1], cache[rev], inv, retry=counts[location(item)] == 1
        ):
            print(
                f"Gitleaks doğrulaması reddedildi. Tür={'envanter' if inv else 'liste'} satır={int(number)}"
            )
            return False
    return bool(items)


# Below Gitleaks 8.30.1's 100,000-byte file buffer. Only independent records may split.
BLOCK_SIZE = 96_000


def blocks(path: Path) -> Iterator[tuple[int, bytes]]:
    offset = 0
    with path.open("rb") as stream:
        while data := stream.read(BLOCK_SIZE + 1):
            if len(data) > BLOCK_SIZE:
                end = data.rfind(b"\n", 0, BLOCK_SIZE) + 1
                require(end > 0, "Gitleaks satır boyutu aşıldı", "validation")
                stream.seek(end - len(data), 1)
                data = data[:end]
            yield offset, data
            offset += data.count(b"\n")


def candidate_files(root: Path) -> Iterator[Path]:
    # iterdir propagates unreadable directory errors instead of silently skipping files.
    for path in root.iterdir():
        require(not path.is_symlink(), "Yayın ağacında sembolik bağlantı", "validation")
        if path.is_dir():
            yield from candidate_files(path)
        else:
            require(path.is_file(), "Geçersiz yayın dosyası", "validation")
            yield path


@contextmanager
def scan_tree(
    root: Path, cfg: Settings, history: bool
) -> Iterator[tuple[Path, dict[str, tuple[str, int]]]]:
    if history:
        yield root, {}
        return
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder).resolve()
        mapping: dict[str, tuple[str, int]] = {}
        for path in candidate_files(root):
            name = path.relative_to(root)
            records = (name.parts[0] == "feeds" and path.suffix == ".txt") or (
                path.parent == root / cfg.state and path.match("part-*.jsonl")
            )
            if records and path.stat().st_size > BLOCK_SIZE:
                for index, (offset, data) in enumerate(blocks(path)):
                    part = target / str(index) / name
                    part.parent.mkdir(parents=True, exist_ok=True)
                    part.write_bytes(data)
                    mapping[str(part)] = (str(path), offset)
            else:
                copy = target / "original" / name
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, copy)
                mapping[str(copy)] = (str(path), 0)
        yield target, mapping


def scan(cfg: Settings, candidate: Path | None = None) -> None:
    history = candidate is None
    root = (candidate or Path.cwd()).resolve()
    with scan_tree(root, cfg, history) as (target, mapping):
        result = subprocess.run(
            ["gitleaks", "git" if history else "dir", *FLAGS, str(target)],
            capture_output=True,
            timeout=600 if history else 300,
        )
    if result.returncode == 0:
        return
    ok = False
    if result.returncode == 42:
        try:
            items = json.loads(result.stdout)
            if not history:
                for item in items:
                    item["File"], offset = mapping[item["File"]]
                    if item["StartLine"] < 1 or item["EndLine"] < 1:
                        raise ValueError
                    item["StartLine"] += offset
                    item["EndLine"] += offset
            ok = reviewed(items, cfg, root, history)
        except (
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            AttributeError,
            OSError,
            subprocess.SubprocessError,
        ) as exc:
            print(f"Gitleaks rapor denetimi tamamlanamadı ({type(exc).__name__}).")
    require(ok, "Gitleaks gizli bilgi denetimi başarısız", "validation")
    print(f"SGB envanteriyle eşleşen genel token uyarısı: {len(items)}")


if __name__ == "__main__":
    try:
        scan(load(Path("config/settings.toml")))
    except (Failure, OSError, subprocess.SubprocessError):
        raise SystemExit("Git geçmişi gizli bilgi denetiminden geçmedi") from None
