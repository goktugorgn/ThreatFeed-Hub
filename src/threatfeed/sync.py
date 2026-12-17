import json
import logging
import os
import sqlite3
import tempfile
import time
import uuid
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from .config import Settings
from .exporters.generic import Feeds, digest
from .exporters.vendor import export
from .models import CATEGORIES, Failure, require
from .publishing import (
    SCHEMA,
    checksums,
    current,
    dashboard,
    fingerprint,
    hashes,
    lock,
    read,
    safe_tree,
    switch,
    validate,
    write,
)
from .sources import Adapter, FileSource
from .sources.sgb import SGBSource
from .storage import Inventory


def choose(request: str, cfg: Settings, name: str, last: dict[str, Any], now: datetime) -> str:
    src = cfg.sources[name]
    if request == "full" or not last or last.get("fingerprint") != fingerprint(cfg, name):
        return "full"
    full = datetime.fromisoformat(last["full"])
    watermark = datetime.fromisoformat(last["watermark"])
    if not full <= watermark <= now or now - full >= timedelta(hours=cfg.full_hours):
        return "full"
    if request == "auto" and now - watermark < timedelta(minutes=src.interval_minutes):
        return "cached"
    if src.adapter == "file" or not src.date_filter:
        return "full"
    return "delta"


def change(
    old: int, new: int, cfg: Settings, label: str, approve: bool, warnings: list[str]
) -> None:
    if old and (new < old * (1 - cfg.max_drop) or new > old * (1 + cfg.max_growth)):
        msg = f"Beklenmeyen kayıt değişimi {label} ({old} → {new})"
        require(
            approve, msg + " — inceleyip onaylamak için --approve-volume kullanın", "validation"
        )
        warnings.append(msg + " elle onaylandı")


def sync(
    cfg: Settings,
    mode: str = "auto",
    dry: bool = False,
    source: str | None = None,
    approve: bool = False,
) -> dict[str, Any]:
    start = time.monotonic()
    now = datetime.now(UTC)
    stamp = now.isoformat()
    revision = uuid.uuid4().hex
    base = Path(cfg.output)
    enabled = {k: s for k, s in cfg.sources.items() if s.enabled}
    require(
        enabled and (not source or source in enabled),
        "Etkin ve kullanım izni olan bir kaynak seçin",
        "configuration",
    )
    if os.environ.get("GITHUB_ACTIONS") == "true" and not dry:
        require(
            all(s.redistribution for s in enabled.values()),
            "Yeniden dağıtım onayı eksik",
            "configuration",
        )
    with (
        lock(base),
        tempfile.TemporaryDirectory(dir=base) as tmp,
        closing(sqlite3.connect(Path(tmp) / "work.db")) as db,
    ):
        stage = Path(tmp) / "candidate"
        stage.mkdir()
        meta = stage / "metadata"
        meta.mkdir()
        prior = current(base)
        old: dict[str, Any] = {}
        previous: dict[str, Any] = {}
        warnings: list[str] = []
        if prior:
            safe_tree(prior)
            try:
                old = validate(prior, cfg, False)
                previous = read(prior / "metadata/manifest.json")["feeds"]
                for name in enabled:
                    choose("auto", cfg, name, old["sources"].get(name, {}), now)
            except (OSError, Failure, KeyError, ValueError, TypeError, AttributeError):
                old = {}
                previous = {}
                warnings.append("Önceki durum geçersiz. Tüm kaynaklar yeniden oluşturuldu.")
                mode = "full"
        inv = Inventory(db, cfg)
        if prior and old:
            inv.restore(prior / cfg.state)
        health: dict[str, Any] = {}
        for name, s in enabled.items():
            last = old.get("sources", {}).get(name, {})
            op = choose(mode, cfg, name, last, now)
            if (
                source
                and name != source
                and last
                and last.get("fingerprint") == fingerprint(cfg, name)
            ):
                op = "cached"
            adapter: Adapter = (
                SGBSource(name, s, stamp, cfg.special_ips)
                if s.adapter == "sgb"
                else FileSource(name, s, cfg.folder, stamp, cfg.special_ips)
            )
            since = (
                datetime.fromisoformat(last["watermark"]) - timedelta(hours=cfg.overlap_hours)
                if op == "delta"
                else None
            )
            logging.info("Kaynak %s, yöntem %s", name, op, extra={"source": name})
            counts = inv.merge(name, adapter.fetch(since) if op != "cached" else iter(()), op)
            change(last.get("total", 0), counts["total"], cfg, name, approve, warnings)
            if op == "cached" and now - datetime.fromisoformat(last["watermark"]) > timedelta(
                hours=cfg.stale_hours
            ):
                warnings.append(f"{name} güncel değil")
            logging.debug("Kaynak kayıtları işlendi", extra={"source": name, "counters": counts})
            health[name] = {
                **counts,
                "mode": op,
                "status": "healthy",
                "requests": adapter.requests,
                "watermark": stamp if op != "cached" else last["watermark"],
                "full": stamp if op == "full" else last["full"],
                "delta": stamp if op == "delta" else last.get("delta"),
                "fingerprint": fingerprint(cfg, name),
            }
        stats = inv.prepare(stamp)
        feeds = Feeds(stage, db, cfg, stamp, prior, previous)
        feeds.generic(list(set(CATEGORIES.values()) | set(stats["categories"])))
        for key, profile in cfg.vendors.items():
            export(feeds, key, profile)
        warnings.extend(feeds.warnings)
        if prior:
            for dropped in sorted(set(previous) - set(feeds.items)):
                if dropped.startswith("feeds/vendors/"):
                    warnings.append(f"Önceki parça kaldırıldı • {dropped}")
            for key, item in feeds.items.items():
                if key.count("/") == 1:
                    count = previous.get(key, {}).get("count", 0)
                    if not old and (prior / key).is_file():
                        with (prior / key).open("rb") as f:
                            count = sum(1 for _ in f)
                    change(count, item["count"], cfg, key, approve, warnings)
        stats.update(revision=revision, published=feeds.items["feeds/all.txt"]["count"])
        if (
            old
            and stats["added"] == stats["removed"] == stats["modified"] == 0
            and stats["inventory"] == old["statistics"]["inventory"]
            and prior
            and not db.execute(
                "SELECT 1 FROM records r LEFT JOIN old o USING(source,id) WHERE o.id IS NULL OR r.body!=o.body LIMIT 1"
            ).fetchone()
        ):
            import shutil

            (stage / cfg.state).mkdir()
            for part in (prior / cfg.state).glob("part-*.jsonl"):
                try:
                    os.link(part, stage / cfg.state / part.name)
                except OSError:
                    shutil.copyfile(part, stage / cfg.state / part.name)
        else:
            inv.dump(stage / cfg.state)
        if cfg.dashboard:
            dashboard(stage)
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        import re

        require(
            not repo or re.fullmatch(r"[\w.-]+/[\w.-]+", repo),
            "Depo adı geçersiz",
            "configuration",
        )
        write(meta / "manifest.json", dict(revision=revision, feeds=feeds.items))
        check = {k: v["sha256"] for k, v in feeds.items.items()}
        (meta / "checksums.sha256").write_bytes(checksums(check))
        changed = sorted(
            k
            for k in set(previous) | set(check)
            if previous.get(k, {}).get("sha256") != check.get(k)
        )
        modes = {row["mode"] for row in health.values()}
        actual = next(iter(modes)) if len(modes) == 1 else "mixed"
        duration = round(time.monotonic() - start, 3)
        history = old.get("history", [])[-719:] + [
            dict(
                at=stamp,
                total=stats["total"],
                added=stats["added"],
                removed=stats["removed"],
                duration=duration,
            )
        ]
        status = dict(
            project=cfg.project,
            attribution={
                k: "T.C. Cumhurbaşkanlığı Siber Güvenlik Başkanlığı • https://siberguvenlik.gov.tr/zararli-baglantilar"
                if v.adapter == "sgb"
                else k
                for k, v in enabled.items()
            },
            revision=revision,
            manifest_id=digest(meta / "manifest.json"),
            repository=repo,
            branch=cfg.branch,
            started=stamp,
            finished=datetime.now(UTC).isoformat(),
            duration=duration,
            mode=actual,
            sources=health,
            stale_hours=cfg.stale_hours,
            warnings=warnings,
            quality="passed",
            last_error=None,
            changed=changed,
            result="success",
        )
        state = dict(
            schema=SCHEMA,
            include_url_hosts=cfg.include_url_hosts,
            revision=revision,
            attempted=stamp,
            successful=stamp,
            full=stamp if actual == "full" else old.get("full"),
            delta=stamp if "delta" in modes else old.get("delta"),
            mode=actual,
            sources=health,
            statistics=stats,
            duration=duration,
            hashes=check,
            history=history,
        )
        write(meta / "statistics.json", stats)
        write(meta / "status.json", status)
        write(meta / "history.json", dict(revision=revision, points=history))
        write(
            meta / "metrics.json",
            dict(
                threatfeed_last_success_timestamp=now.timestamp(),
                threatfeed_records_total=stats["total"],
                threatfeed_sync_duration_seconds=duration,
                threatfeed_sync_success=1,
                threatfeed_invalid_records_total=sum(s["invalid"] for s in health.values()),
            ),
        )
        write(stage / cfg.state / "state.json", state)
        write(stage / "seal.json", hashes(stage))
        validate(stage, cfg)
        if not dry:
            if stats["filtered"]:
                private = base / "private"
                require(not private.is_symlink(), "Güvensiz özel dizin")
                private.mkdir(mode=0o700, exist_ok=True)
                with (private / (revision + ".jsonl")).open("x", encoding="utf8") as f:
                    for value, rule in db.execute("SELECT value,rule FROM filtered ORDER BY value"):
                        f.write(json.dumps([value, rule]) + "\n")
            switch(base, stage, revision)
        return {
            **status,
            "statistics": stats,
            "publication": "dry-run" if dry else "local",
            "elapsed": round(time.monotonic() - start, 3),
        }
