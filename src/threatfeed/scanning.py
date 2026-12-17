"""Check redacted Gitleaks results against the exact SGB rows of the scanned revision."""

import json
import re
import subprocess
from collections.abc import Iterator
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


def token_finding(
    item: dict[str, Any], line: bytes, rows: dict[bytes, set[bytes]], inventory: bool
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
    for match in TOKEN.finditer(value, query):
        if (
            item["Match"] == match[1].decode() + "=REDACTED" + '"' * quote
            and abs(item["StartColumn"] - 1 - offset - match.start(1)) <= 1
            and abs(item["EndColumn"] - quote - offset - match.end(2)) <= 1
        ):
            return True
    return False


def reviewed(items: list[dict[str, Any]], cfg: Settings, root: Path, history: bool) -> bool:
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
        if number < 1 or not token_finding(item, data.splitlines()[number - 1], cache[rev], inv):
            return False
    return bool(items)


def scan(cfg: Settings, candidate: Path | None = None) -> None:
    history = candidate is None
    root = (candidate or Path.cwd()).resolve()
    result = subprocess.run(
        [
            "gitleaks",
            "git" if history else "dir",
            "--redact",
            "--ignore-gitleaks-allow",
            "--exit-code=42",
            "--report-format=json",
            "--report-path=-",
            str(root),
        ],
        capture_output=True,
        timeout=600 if history else 300,
    )
    if result.returncode == 0:
        return
    ok = False
    if result.returncode == 42:
        try:
            items = json.loads(result.stdout)
            ok = reviewed(items, cfg, root, history)
        except (
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            AttributeError,
            OSError,
            subprocess.SubprocessError,
        ):
            pass
    require(ok, "Gitleaks gizli bilgi denetimi başarısız", "validation")
    print(f"SGB envanteriyle eşleşen genel token uyarısı: {len(items)}")


if __name__ == "__main__":
    try:
        scan(load(Path("config/settings.toml")))
    except (Failure, OSError, subprocess.SubprocessError):
        raise SystemExit("Git geçmişi gizli bilgi denetiminden geçmedi") from None
