from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Protocol

from ..config import Source
from ..models import IOC, require
from ..normalization import normalize


class Adapter(Protocol):
    @property
    def requests(self) -> int: ...
    def fetch(self, since: datetime | None) -> Iterator[IOC | None]: ...


class FileSource:
    requests = 0

    def __init__(self, name: str, settings: Source, folder: Path, now: str, special: bool):
        self.name, self.cfg, self.path, self.now, self.special = (
            name,
            settings,
            folder / settings.endpoint,
            now,
            special,
        )

    def fetch(self, since: datetime | None) -> Iterator[IOC | None]:
        import hashlib

        require(
            not self.path.is_symlink()
            and self.path.is_file()
            and self.path.stat().st_size <= self.cfg.max_response,
            "Kaynak dosya güvensiz veya çok büyük",
            "configuration",
        )
        with self.path.open(encoding="utf8") as stream:
            for line in stream:
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                try:
                    value, kind, _ = normalize(line, "", self.special)
                except ValueError:
                    yield None
                    continue
                yield IOC(
                    value,
                    kind,
                    self.name,
                    hashlib.sha256(line.strip().encode()).hexdigest(),
                    "LOCAL",
                    self.now,
                )
