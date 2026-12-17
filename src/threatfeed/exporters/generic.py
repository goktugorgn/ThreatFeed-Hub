import hashlib
import os
import shutil
import sqlite3
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from ..config import Settings
from ..models import TYPES, require
from ..normalization import NAMES


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class Feeds:
    def __init__(
        self,
        root: Path,
        db: sqlite3.Connection,
        cfg: Settings,
        now: str,
        previous: Path | None,
        old: dict[str, Any],
    ):
        self.root, self.db, self.cfg, self.now, self.previous, self.old = (
            root,
            db,
            cfg,
            now,
            previous,
            old,
        )
        self.items: dict[str, Any] = {}
        self.warnings: list[str] = []

    def write(
        self,
        name: str,
        kind: str,
        rows: Iterable[tuple[str, str]],
        cat: str = "",
        vendor: str = "",
        profile: str = "",
    ) -> None:
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        old = self.old.get(name, {})
        prior = self.previous / name if self.previous else None
        sha = hashlib.sha256()
        sources = set()
        size = count = 0
        # Compare the incoming stream against the previous file, copying only the
        # common prefix on the first discrepancy. Unchanged files use a hard link.
        from contextlib import ExitStack

        with ExitStack() as stack:
            ref = (
                stack.enter_context(prior.open("rb")) if prior and old and prior.is_file() else None
            )
            out = None
            last = ""
            for value, source in rows:
                sources.update(source.split(","))
                if value == last:
                    continue
                last = value
                line = (value + "\n").encode()
                if out is None and (ref is None or ref.readline() != line):
                    out = stack.enter_context(path.open("xb"))
                    if ref:
                        ref.seek(0)
                        remaining = size
                        while remaining:
                            block = ref.read(min(1048576, remaining))
                            require(block, "Önceki liste eksik")
                            out.write(block)
                            remaining -= len(block)
                if out:
                    out.write(line)
                count += 1
                size += len(line)
                sha.update(line)
                require(
                    count <= self.cfg.max_records and size <= self.cfg.max_bytes,
                    "Liste sınırı aşıldı",
                )
            if out is None:
                if prior and ref and not ref.read(1):
                    try:
                        os.link(prior, path)
                    except OSError:
                        shutil.copyfile(prior, path)
                elif ref:
                    ref.seek(0)
                    with path.open("xb") as cut:
                        for _ in range(count):
                            cut.write(ref.readline())
                else:
                    path.touch()
        checksum = sha.hexdigest()
        self.items[name] = dict(
            file=name,
            description=" ".join(filter(None, [vendor, profile, cat, kind, "göstergeleri"])),
            indicator_type=kind,
            category=cat,
            sources=sorted(sources),
            count=count,
            bytes=size,
            sha256=checksum,
            changed_at=old["changed_at"] if old.get("sha256") == checksum else self.now,
            validated_at=self.now,
            format="text/plain",
            status="published" if count else "empty",
            vendor=vendor,
            profile=profile,
            verified=bool(
                vendor and vendor != "pihole" and not (vendor == "sophos" and kind == "url")
            ),
        )

    def generic(self, categories: list[str]) -> None:
        for cat in ["", *sorted(categories)]:
            folder = f"feeds/categories/{cat}/" if cat else "feeds/"
            for kind in (*TYPES, "url-hosts", "all"):
                args: list[str] = []
                query = "SELECT value,source FROM records WHERE allowed=1"
                if kind == "url-hosts":
                    query = "SELECT value,source FROM hosts WHERE 1"
                elif kind != "all":
                    query += " AND kind=?"
                    args.append(kind)
                if cat:
                    query += " AND cat=?"
                    args.append(cat)
                if self.cfg.include_url_hosts and kind in {"domain", "all"}:
                    query += " UNION ALL SELECT value,source FROM hosts"
                    if cat:
                        query += " WHERE cat=?"
                        args.append(cat)

                def stream(query: str = query, args: list[str] = args) -> Iterator[tuple[str, str]]:
                    yield from self.db.execute(query + " ORDER BY value", args)

                self.write(folder + NAMES.get(kind, kind) + ".txt", kind, stream(), cat)
