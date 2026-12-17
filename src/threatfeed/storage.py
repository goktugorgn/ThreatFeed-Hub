"""Disk-backed working inventory. SQLite never enters the published tree."""

import json
import sqlite3
from collections.abc import Iterator
from dataclasses import fields
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .config import Settings
from .models import IOC, Failure, category, require
from .normalization import Rules, SensitiveURL, entries, normalize

COLUMNS = [f.name for f in fields(IOC)]


def encode(row: IOC) -> str:
    return json.dumps(
        [getattr(row, k) for k in COLUMNS],
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def publication_time(value: str | None) -> str | None:
    """Lite karşılaştırmalarında saat dilimi belirtilmeyen tarihleri UTC kabul et."""
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(value)
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=UTC)
        return stamp.astimezone(UTC).isoformat(timespec="microseconds")
    except (ValueError, OverflowError):
        return None


class Inventory:
    def __init__(self, db: sqlite3.Connection, cfg: Settings):
        self.db, self.cfg = db, cfg
        db.executescript("""
        PRAGMA journal_mode=OFF;
        PRAGMA synchronous=OFF;
        PRAGMA temp_store=FILE;
        PRAGMA cache_size=-64000;
        CREATE TABLE old(source TEXT,id TEXT,value TEXT,body TEXT,PRIMARY KEY(source,id)) WITHOUT ROWID;
        CREATE TABLE records(source TEXT,id TEXT,value TEXT,kind TEXT,code TEXT,cat TEXT,host TEXT,critical INTEGER,confidence INTEGER,body TEXT,allowed INTEGER,published TEXT,PRIMARY KEY(source,id)) WITHOUT ROWID;
        CREATE TABLE seen(source TEXT,id TEXT,PRIMARY KEY(source,id)) WITHOUT ROWID;
        CREATE TABLE filtered(value TEXT,rule TEXT,PRIMARY KEY(value,rule)) WITHOUT ROWID;
        """)
        self.rules = Rules(cfg)

    def restore(self, folder: Path) -> None:
        for path in sorted(folder.glob("part-*.jsonl")):
            with path.open(encoding="utf8") as f:
                for line in f:
                    row = IOC(*json.loads(line))
                    self.db.execute(
                        "INSERT INTO old VALUES(?,?,?,?)",
                        (row.source, row.source_record_id, row.indicator, line.rstrip("\n")),
                    )

    def insert(self, row: IOC, existing: str | None = None) -> None:
        value, kind = row.indicator, row.indicator_type
        source = self.cfg.sources.get(row.source)
        host = (
            normalize(
                value,
                kind,
                self.cfg.special_ips,
                sgb=source is not None and source.adapter == "sgb",
            )[2]
            if kind == "url"
            else ""
        )
        match = self.rules.match(value, kind, host)
        if match:
            self.db.execute("INSERT OR IGNORE INTO filtered VALUES(?,?)", (value, match))
        if host and (":" in host or host.split(".")[-1].isdigit()):
            host = ""
        body = existing or encode(row)
        if not existing and (
            prior := self.db.execute(
                "SELECT body FROM old WHERE source=? AND id=?", (row.source, row.source_record_id)
            ).fetchone()
        ):
            candidate = json.loads(prior[0])
            candidate[COLUMNS.index("retrieved_at")] = row.retrieved_at
            if candidate == json.loads(body):
                body = prior[0]
        score = row.confidence
        if score is None and row.source in self.cfg.sources:
            score = self.cfg.sources[row.source].default_confidence
        self.db.execute(
            "INSERT INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                row.source,
                row.source_record_id,
                value,
                kind,
                row.category,
                category(row.category),
                host,
                row.criticality_level,
                score,
                body,
                not match,
                publication_time(row.published_at),
            ),
        )

    def merge(self, name: str, rows: Iterator[IOC | None], mode: str) -> dict[str, int]:
        s = self.cfg.sources[name]
        downloaded = invalid = 0
        for row in rows:
            downloaded += 1
            require(downloaded <= s.max_records, "Kaynak kayıt sınırı aşıldı")
            if not row or row.indicator_type not in s.types:
                invalid += 1
                continue
            try:
                self.db.execute("INSERT INTO seen VALUES(?,?)", (name, row.source_record_id))
            except sqlite3.IntegrityError as exc:
                if s.adapter == "file":
                    continue
                raise Failure("pagination", "Tekrarlanan kayıt kimliği") from exc
            self.insert(row)
        require(
            not downloaded
            or (invalid < downloaded and invalid / downloaded <= self.cfg.max_invalid),
            "Geçersiz gösterge oranı aşıldı",
            "normalization",
        )
        if mode != "full":
            for (body,) in self.db.execute(
                "SELECT body FROM old WHERE source=? AND NOT EXISTS(SELECT 1 FROM seen WHERE seen.source=old.source AND seen.id=old.id)",
                (name,),
            ):
                try:
                    self.insert(IOC(*json.loads(body)), body)
                except SensitiveURL:
                    # Purge legacy rows from the next inventory as well as all derived lists.
                    continue
        total = self.db.execute("SELECT count(*) FROM records WHERE source=?", (name,)).fetchone()[
            0
        ]
        require(
            s.min_records <= total <= s.max_records,
            "Kaynak kayıt sayısı izin verilen aralığın dışında",
        )
        return dict(downloaded=downloaded, invalid=invalid, valid=downloaded - invalid, total=total)

    def prepare(self, now: str) -> dict[str, Any]:
        if self.cfg.denylist:
            import hashlib

            seen = set()
            for value, kind, _, _ in entries(self.cfg.folder, "denylist", self.cfg.special_ips):
                if value not in seen:
                    self.insert(
                        IOC(
                            value,
                            kind,
                            "denylist",
                            hashlib.sha256(value.encode()).hexdigest(),
                            "LOCAL",
                            now,
                        )
                    )
                    seen.add(value)
        self.db.executescript("""
        CREATE INDEX oldval ON old(value);
        CREATE INDEX byval ON records(value);
        CREATE INDEX bytype ON records(kind,value) WHERE allowed=1;
        CREATE INDEX bydate ON records(kind,published) WHERE allowed=1 AND published IS NOT NULL;
        CREATE INDEX bycat ON records(cat,kind,value) WHERE allowed=1;
        CREATE TABLE hosts AS SELECT DISTINCT host AS value,source,cat FROM records WHERE allowed=1 AND kind='url' AND host!='';
        """)
        self.db.execute("CREATE INDEX hval ON hosts(value)")

        def count(sql: str) -> int:
            return int(self.db.execute(sql).fetchone()[0])

        stats: dict[str, Any] = {
            "added": count(
                "SELECT count(*) FROM (SELECT value FROM records EXCEPT SELECT value FROM old)"
            ),
            "removed": count(
                "SELECT count(*) FROM (SELECT value FROM old EXCEPT SELECT value FROM records)"
            ),
            "modified": count(
                "SELECT count(DISTINCT records.value) FROM records JOIN old USING(source,id) WHERE old.body!=records.body"
            ),
            "filtered": count("SELECT count(DISTINCT value) FROM filtered"),
            "inventory": count("SELECT count(*) FROM records"),
            "total": count("SELECT count(DISTINCT value) FROM records WHERE allowed=1"),
            "categories": dict(
                self.db.execute(
                    "SELECT cat,count(DISTINCT value) FROM records WHERE allowed=1 GROUP BY cat"
                )
            ),
            "codes": dict(
                self.db.execute("SELECT code,cat FROM records GROUP BY code ORDER BY code")
            ),
            "types": dict(
                self.db.execute(
                    "SELECT kind,count(DISTINCT value) FROM records WHERE allowed=1 GROUP BY kind"
                )
            ),
        }
        require(stats["total"] >= self.cfg.min_valid, "Çıktı boş veya çok küçük")
        require(len(stats["codes"]) <= 128, "Kategori sınırı aşıldı")
        return stats

    def dump(self, folder: Path) -> None:
        folder.mkdir()
        cur = self.db.execute("SELECT body FROM records ORDER BY source,id")
        i = 0
        while batch := cur.fetchmany(12000):
            with (folder / f"part-{i:06d}.jsonl").open("w", encoding="utf8", newline="\n") as f:
                f.writelines(body + "\n" for (body,) in batch)
            i += 1
