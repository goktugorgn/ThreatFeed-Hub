import hashlib
import json
import os
import re
import shutil
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .config import Settings
from .exporters.generic import digest
from .models import Failure, require
from .normalization import NAMES, normalize

SCHEMA = 1


def write(path: Path, data: Any) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )


def read(path: Path) -> Any:
    return json.loads(path.read_text("utf8"))


def safe_tree(root: Path) -> None:
    require(root.is_dir() and not root.is_symlink(), "Geçersiz yayın dizini", "state")
    for p in root.rglob("*"):
        require(
            not p.is_symlink()
            and (p.is_dir() or p.is_file())
            and re.fullmatch(r"[A-Za-z0-9_.-]+", p.name)
            and p.name != ".git",
            "Güvensiz yayın dosyası",
            "state",
        )


def hashes(root: Path) -> dict[str, str]:
    return {
        p.relative_to(root).as_posix(): digest(p)
        for p in root.rglob("*")
        if p.is_file() and p != root / "seal.json"
    }


def validate(root: Path, cfg: Settings, deep: bool = True) -> dict[str, Any]:
    safe_tree(root)
    require(read(root / "seal.json") == hashes(root), "Yayın bütünlüğü doğrulanamadı", "state")
    meta = root / "metadata"
    state = read(root / cfg.state / "state.json")
    status = read(meta / "status.json")
    manifest = read(meta / "manifest.json")
    stats = read(meta / "statistics.json")
    require(
        state["schema"] == SCHEMA
        and read(meta / "history.json")
        == {"revision": state["revision"], "points": state["history"]}
        and bool(state["sources"])
        and state["history"][-1]["total"] == stats["total"]
        and read(meta / "metrics.json")["threatfeed_records_total"] == stats["total"]
        and state["revision"] == manifest["revision"] == status["revision"] == stats["revision"]
        and status["manifest_id"] == digest(meta / "manifest.json")
        and state["statistics"] == stats
        and state["sources"] == status["sources"],
        "Durum bilgisi tutarsız",
        "state",
    )
    items = manifest["feeds"]
    checks = {key: info["sha256"] for key, info in items.items()}
    require(
        checks == state["hashes"]
        and set(items) == {p.relative_to(root).as_posix() for p in (root / "feeds").rglob("*.txt")},
        "Beklenmeyen liste kümesi",
        "state",
    )
    require(
        (meta / "checksums.sha256").read_bytes() == checksums(checks),
        "Sağlama toplamı dizini tutarsız",
    )
    require(
        sum(stats["types"].values()) == stats["total"]
        and items["feeds/all.txt"]["count"] == stats["published"],
        "Toplam tutarsız",
    )
    for kind, name in NAMES.items():
        if kind != "domain" or not state["include_url_hosts"]:
            require(
                items[f"feeds/{name}.txt"]["count"] == stats["types"].get(kind, 0),
                "Tür sayısı tutarsız",
            )
    if not state["include_url_hosts"]:
        require(stats["total"] == stats["published"], "Toplam gösterge sayısı tutarsız")
        for cat, n in stats["categories"].items():
            require(
                items[f"feeds/categories/{cat}/all.txt"]["count"] == n, "Kategori sayısı tutarsız"
            )
    inventory = 0
    sgb_urls: set[str] = set()
    sgb_sources = {key for key, src in cfg.sources.items() if src.adapter == "sgb"}
    for part in (root / cfg.state).glob("part-*.jsonl"):
        with part.open("rb") as f:
            for line in f:
                inventory += 1
                if deep and b'","url","' in line:
                    row = json.loads(line)
                    if row[1] == "url" and row[2] in sgb_sources:
                        sgb_urls.add(row[0])
    require(inventory == stats["inventory"], "Envanter sayısı tutarsız", "state")
    for name, info in items.items():
        path = root / name
        require(
            info["file"] == name
            and info["bytes"] == path.stat().st_size <= cfg.max_bytes
            and info["count"] <= cfg.max_records
            and info["sha256"] == digest(path),
            "Liste bilgisi tutarsız",
        )
        if not deep:
            continue
        count = 0
        unique: set[str] = set()
        last = ""
        kind = info["indicator_type"]
        with path.open("rb") as stream:
            for raw in stream:
                value = raw.decode("utf8").removesuffix("\n")
                require(
                    value
                    and value.isprintable()
                    and not any(c.isspace() for c in value)
                    and raw.endswith(b"\n")
                    and (info["vendor"] or value > last),
                    "Sıralama veya kodlama hatası",
                )
                if name == f"feeds/{NAMES.get(kind, kind)}.txt" and kind != "all":
                    hint = "domain" if kind == "url-hosts" else kind
                    require(
                        normalize(
                            value, hint, cfg.special_ips, sgb=hint == "url" and value in sgb_urls
                        )[0]
                        == value,
                        "Geçersiz normalleştirilmiş değer",
                    )
                if info["vendor"]:
                    require(value not in unique, "Tekrarlanan ürün kaydı")
                    unique.add(value)
                last = value
                count += 1
        require(count == info["count"], "Listedeki kayıt sayısı tutarsız")
    require(isinstance(state, dict), "Geçersiz durum")
    return dict(state)


def checksums(checks: dict[str, str]) -> bytes:
    return "".join(f"{checks[name]}  {name}\n" for name in sorted(checks)).encode()


PANEL_ASSETS = ("index.html", "app.js", "style.css", "icon.png")


def dashboard(root: Path) -> None:
    assets = Path(__file__).parent / "web"
    for name in PANEL_ASSETS:
        source = assets / name
        if name == "icon.png" and not source.is_file():
            # The wheel bundles the repository's original icon inside web/.
            source = assets.parents[1] / "media" / name
        shutil.copyfile(source, root / name)


def current(base: Path) -> Path | None:
    link = base / "current"
    if not link.is_symlink():
        require(not link.exists(), "Yönetilmeyen current dizini", "state")
        return None
    target = link.resolve()
    require(
        target.parent == base.resolve() / "releases" and re.fullmatch("[a-f0-9]{32}", target.name),
        "Geçersiz yayın bağlantısı",
        "state",
    )
    return target


@contextmanager
def lock(base: Path) -> Iterator[None]:
    require(
        not base.is_symlink() and not (base / "releases").is_symlink(),
        "Güvensiz çıktı yolu",
        "state",
    )
    base.mkdir(parents=True, exist_ok=True)
    guard = base / ".sync-lock"
    try:
        guard.mkdir()
    except FileExistsError as exc:
        raise Failure("publishing", "Çıktı başka bir işlem tarafından kilitlendi") from exc
    try:
        yield
    finally:
        guard.rmdir()


def switch(base: Path, stage: Path, revision: str) -> None:
    releases = base / "releases"
    releases.mkdir(exist_ok=True)
    target = releases / revision
    stage.rename(target)
    link = base / (".current-" + revision)
    link.symlink_to(Path("releases") / revision, target_is_directory=True)
    os.replace(link, base / "current")


def fingerprint(cfg: Settings, name: str) -> str:
    s = cfg.sources[name]
    return hashlib.sha256(
        str((s.adapter, s.endpoint, s.types, cfg.special_ips, s.date_filter)).encode()
    ).hexdigest()
