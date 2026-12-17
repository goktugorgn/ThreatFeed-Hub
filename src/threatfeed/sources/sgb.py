from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlencode

from ..config import Source
from ..models import IOC, Failure, require
from ..network import Client
from ..normalization import normalize

KINDS = {"domain": "domain", "ip": "ipv4", "ip6": "ipv6", "ip6net": "ipv6-cidr", "url": "url"}


class SGBSource:
    def __init__(self, name: str, settings: Source, now: str, special: bool):
        self.name, self.cfg, self.now, self.special = name, settings, now, special
        self.client = Client(settings)

    @property
    def requests(self) -> int:
        return self.client.requests

    def page(self, number: int, since: datetime | None) -> dict[str, Any]:
        size = self.cfg.page_size
        params = {"page": str(number), "per-page": str(size)}
        if self.cfg.date_filter:
            # Keep one upper bound across pages, retries and the first-page recheck.
            params["date_lte"] = (
                datetime.fromisoformat(self.now).astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S")
            )
        if since:
            params["date_gte"] = since.date().isoformat()
        data = self.client.get("/api/address/index?" + urlencode(params))
        if not isinstance(data, dict) or not isinstance(data.get("models"), list):
            raise Failure("schema", "models dizisi bekleniyordu")
        for key in ("page", "pageCount", "totalCount", "count"):
            require(type(data.get(key)) is int and data[key] >= 0, f"Geçersiz {key}", "schema")
        total = data["totalCount"]
        require(
            total <= self.cfg.max_records
            and data["page"] == number - 1
            and data["pageCount"] == (total + size - 1) // size
            and len(data["models"]) == data["count"] == min(size, total - (number - 1) * size),
            "Sayfa eksik veya tutarsız",
            "pagination",
        )
        return data

    def record(self, r: Any) -> IOC | None:
        require(
            isinstance(r, dict)
            and type(r.get("id")) is int
            and r["id"] > 0
            and type(r.get("criticality_level")) is int
            and 1 <= r["criticality_level"] <= 10
            and all(
                isinstance(r.get(k), str) and 0 < len(r[k]) <= 100 and r[k].isprintable()
                for k in ("source", "type", "desc", "date", "connectiontype")
            )
            and isinstance(r.get("url"), str)
            and r["type"] in KINDS,
            "SGB kayıt şeması değişti",
            "schema",
        )
        try:
            datetime.fromisoformat(r["date"])
        except ValueError as exc:
            raise Failure("schema", "Geçersiz yayın tarihi") from exc
        try:
            value, kind, _ = normalize(r["url"], KINDS[r["type"]], self.special, sgb=True)
        except ValueError:
            return None
        return IOC(
            value,
            kind,
            self.name,
            str(r["id"]),
            r["desc"],
            self.now,
            r["date"],
            r["criticality_level"],
            r["connectiontype"],
            metadata={"publisher": r["source"], "type": r["type"]},
        )

    def fetch(self, since: datetime | None) -> Iterator[IOC | None]:
        first = self.page(1, since)
        pages = first["pageCount"]
        ids: set[int] = set()
        for number in range(1, pages + 1):
            page = first if number == 1 else self.page(number, since)
            require(
                page["totalCount"] == first["totalCount"],
                f"Tarama sırasında kayıt sayısı değişti (sayfa {number}, "
                f"{first['totalCount']} → {page['totalCount']})",
                "pagination",
            )
            for item in page["models"]:
                row = self.record(item)
                require(
                    item["id"] not in ids, "Sayfalarda aynı kayıt kimliği tekrarlandı", "pagination"
                )
                ids.add(item["id"])
                yield row
        if pages > 1:
            require(
                self.page(1, since) == first, "Tarama sırasında ilk sayfa değişti", "pagination"
            )
