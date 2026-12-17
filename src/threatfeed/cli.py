import argparse
import csv
import json
import logging
import os
import shutil
import sqlite3
import sys
import tempfile
import uuid
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from .config import Settings, Vendor, load
from .exporters import PRODUCTS
from .exporters.generic import Feeds
from .exporters.vendor import export
from .models import Failure, require
from .notifications import notify
from .publishing import current, dashboard, read, validate
from .sources.sgb import SGBSource
from .storage import Inventory
from .sync import sync


class TurkishParser(argparse.ArgumentParser):
    def __init__(self, *args: Any, **kwargs: Any):
        show_help = kwargs.get("add_help", True)
        kwargs["add_help"] = False
        super().__init__(*args, **kwargs)
        self._optionals.title = "Seçenekler"
        self._positionals.title = "Komutlar"
        if show_help:
            self.add_argument("-h", "--help", action="help", help="Yardımı göster ve çık")

    def format_help(self) -> str:
        return super().format_help().replace("usage:", "Kullanım:")


def parser() -> argparse.ArgumentParser:
    root = TurkishParser(prog="threatfeed")
    opts = TurkishParser(add_help=False, argument_default=argparse.SUPPRESS)
    opts._optionals.title = "Ortak seçenekler"
    opts.add_argument("--config", type=Path, help="TOML ayarları (varsayılan config/settings.toml)")
    opts.add_argument("--verbose", action="store_true", help="Ayrıntılı günlük yaz")
    opts.add_argument("--json-log", action="store_true", help="Standart hata akışına JSON yaz")
    groups = root.add_subparsers(dest="command", required=True)
    for cmd, help_text in {
        "sync": "Yayını hazırla ve doğrula",
        "check-api": "SGB bağlantısını iki kayıtla denetle",
        "validate": "Geçerli yayını doğrula",
        "status": "Son işlemi ve güncelliği göster",
        "stats": "Gösterge sayılarını göster",
        "list-feeds": "Liste bilgilerini göster",
        "list-sources": "Kaynakları göster",
        "export": "Yerel çıktı oluştur",
        "dashboard": "Statik paneli hazırla",
    }.items():
        sub = groups.add_parser(cmd, help=help_text, description=help_text, parents=[opts])
        if cmd == "sync":
            sub.add_argument("--mode", choices=["auto", "full", "delta"], default="auto")
            sub.add_argument("--source", help="Yenilenecek kaynak adı")
            sub.add_argument("--dry-run", action="store_true", help="Yayımlamadan doğrula")
            sub.add_argument(
                "--approve-volume", action="store_true", help="Yalnızca oransal değişimleri onayla"
            )
        if cmd == "status":
            sub.add_argument("--healthcheck", action="store_true")
        if cmd == "dashboard":
            sub.add_argument("action", choices=["build"])
        if cmd == "export":
            choice = sub.add_mutually_exclusive_group(required=True)
            choice.add_argument("--vendor", choices=sorted(PRODUCTS))
            choice.add_argument("--format", choices=["json", "csv"])
    return root


def local_export(cfg: Settings, root: Path, args: argparse.Namespace) -> str:
    target = Path(cfg.output) / ("export-" + uuid.uuid4().hex)
    with tempfile.TemporaryDirectory(dir=cfg.output) as tmp:
        stage = Path(tmp) / "result"
        stage.mkdir()
        if args.command == "dashboard":
            dashboard(stage)
            for folder in ("metadata", "feeds"):
                shutil.copytree(root / folder, stage / folder)
        elif args.vendor:
            with closing(sqlite3.connect(Path(tmp) / "query.db")) as db:
                inv = Inventory(db, cfg)
                inv.restore(root / cfg.state)
                from .models import IOC

                for (line,) in db.execute("SELECT body FROM old"):
                    inv.insert(IOC(*json.loads(line)), line)
                obj = Feeds(stage, db, cfg, datetime.now(UTC).isoformat(), None, {})
                export(obj, args.vendor, cfg.vendors.get(args.vendor, Vendor(["full"])))
                from .publishing import write

                write(stage / "manifest.json", obj.items)
        else:
            with (
                (root / "feeds/all.txt").open(encoding="utf8") as src,
                (stage / ("all." + args.format)).open("x", encoding="utf8", newline="") as dst,
            ):
                if args.format == "csv":
                    writer = csv.writer(dst, lineterminator="\n")
                    writer.writerow(["indicator"])
                    writer.writerows([line.strip()] for line in src)
                else:
                    dst.write("[")
                    for i, line in enumerate(src):
                        dst.write(("," if i else "") + json.dumps(line.strip()))
                    dst.write("]\n")
        stage.rename(target)
    return str(target)


def execute(cfg: Settings, args: argparse.Namespace) -> Any:
    cmd = args.command
    if cmd == "list-sources":
        return {
            k: dict(
                adapter=v.adapter,
                enabled=v.enabled,
                redistribution=v.redistribution,
                terms=v.terms,
                types=v.types,
            )
            for k, v in cfg.sources.items()
        }
    if cmd == "check-api":
        source = next((v for v in cfg.sources.values() if v.adapter == "sgb"), None)
        if source is None:
            raise Failure("configuration", "SGB yapılandırılmadı")
        adapter = SGBSource(
            "sgb",
            replace(source, page_size=2, retries=0),
            datetime.now(UTC).isoformat(),
            cfg.special_ips,
        )
        page = adapter.page(1, None)
        require(
            page["models"] and all(adapter.record(r) for r in page["models"]), "Geçerli örnek yok"
        )
        return {k: v for k, v in page.items() if k != "models"}
    if cmd == "sync":
        report = sync(cfg, args.mode, args.dry_run, args.source, args.approve_volume)
        if not args.dry_run and not os.getenv("GITHUB_ACTIONS"):
            if report["mode"] == "full":
                notify(cfg, "full_success")
            if any("güncel değil" in w for w in report["warnings"]):
                notify(cfg, "stale")
            if report["warnings"]:
                notify(cfg, "warnings")
        return report
    root = current(Path(cfg.output))
    if root is None:
        raise Failure("state", "Yayın yok. Önce tam senkronizasyon çalıştırın.")
    state = validate(root, cfg, cmd == "validate")
    if cmd == "validate":
        return {"verified": state["revision"]}
    if cmd == "stats":
        return state["statistics"]
    if cmd == "list-feeds":
        return read(root / "metadata/manifest.json")["feeds"]
    if cmd == "status":
        result = read(root / "metadata/status.json")
        age = max(
            datetime.now(UTC) - datetime.fromisoformat(x["watermark"])
            for x in result["sources"].values()
        )
        result["health"] = (
            "stale"
            if age > timedelta(hours=cfg.stale_hours)
            else "degraded"
            if result["warnings"]
            else "healthy"
        )
        if args.healthcheck:
            require(result["health"] != "stale", "Güncel olmayan yayın", "state")
        return result
    return {"directory": local_export(cfg, root, args)}


class LogFormat(logging.Formatter):
    def __init__(self, structured: bool, operation: str):
        super().__init__()
        self.structured, self.operation, self.run = structured, operation, uuid.uuid4().hex

    def format(self, record: logging.LogRecord) -> str:
        entry = dict(
            timestamp=datetime.now(UTC).isoformat(),
            severity=record.levelname,
            run=self.run,
            operation=self.operation,
            message=record.getMessage(),
        )
        if self.structured:
            return json.dumps(
                {
                    **entry,
                    **{
                        k: getattr(record, k)
                        for k in ("source", "duration", "counters", "error_category")
                        if hasattr(record, k)
                    },
                },
                ensure_ascii=False,
            )
        return " ".join(entry.values())


def main() -> int:
    args = parser().parse_args()
    handler = logging.StreamHandler()
    handler.setFormatter(LogFormat(getattr(args, "json_log", False), args.command))
    logging.basicConfig(handlers=[handler], level="INFO", force=True)
    cfg = None
    try:
        cfg = load(getattr(args, "config", Path("config/settings.toml")))
        logging.getLogger().setLevel("DEBUG" if getattr(args, "verbose", False) else cfg.level)
        result = execute(cfg, args)
        if args.command == "sync":
            logging.info(
                "Doğrulama tamamlandı",
                extra={
                    "duration": result["elapsed"],
                    "counters": {k: result["statistics"][k] for k in ("total", "added", "removed")},
                },
            )
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (Failure, ValueError, OSError, sqlite3.Error, KeyError, TypeError) as exc:
        kind = (
            exc.kind
            if isinstance(exc, Failure)
            else "publishing"
            if isinstance(exc, OSError)
            else "validation"
        )
        logging.error(
            "%s %s",
            kind,
            str(exc) if isinstance(exc, Failure) else type(exc).__name__,
            extra={"error_category": kind},
        )
        if cfg and args.command == "sync" and not args.dry_run:
            notify(cfg, kind + "_failure")
        return 2 if kind == "configuration" else 1


if __name__ == "__main__":
    sys.exit(main())
