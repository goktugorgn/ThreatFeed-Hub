from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

from ..config import LITE_DAYS, Vendor
from ..models import Failure, require
from ..normalization import NAMES
from . import PRODUCTS
from .generic import Feeds


def selection(feeds: Feeds, kind: str, profile: str, v: Vendor) -> Iterator[tuple[str, str]]:
    query = "SELECT value,group_concat(DISTINCT source) FROM records WHERE allowed=1 AND kind=?"
    params: list[str | int] = [kind]
    if profile in LITE_DAYS:
        end = datetime.fromisoformat(feeds.now).astimezone(UTC)
        start = end - timedelta(days=LITE_DAYS[profile])
        query += " AND published BETWEEN ? AND ?"
        params.extend(t.isoformat(timespec="microseconds") for t in (start, end))
    elif profile == "critical":
        query += " AND critical>=?"
        params.append(v.critical)
    elif profile == "high-confidence":
        query += " AND confidence>=?"
        params.append(v.confidence)
    elif profile == "custom":
        query += " AND code IN (" + ",".join("?" for _ in v.categories) + ")"
        params.extend(v.categories)
    elif profile != "full":
        query += " AND cat=?"
        params.append(profile)
    yield from feeds.db.execute(
        query + " GROUP BY value ORDER BY max(critical) DESC,max(confidence) DESC,value", params
    )


def export(feeds: Feeds, vendor: str, v: Vendor) -> None:
    for profile in v.profiles:
        for kind in PRODUCTS[vendor]:
            if profile in LITE_DAYS and kind not in {"domain", "ipv4"}:
                continue
            name = f"feeds/vendors/{vendor}/{profile}/{NAMES[kind]}"
            number = size = 0
            batch: list[tuple[str, str]] = []

            def flush(
                batch: list[tuple[str, str]],
                n: int,
                name: str = name,
                kind: str = kind,
                profile: str = profile,
            ) -> None:
                feeds.write(f"{name}-{n:03d}.txt", kind, batch, vendor=vendor, profile=profile)

            for row in selection(feeds, kind, profile, v):
                length = len(row[0].encode()) + 1
                require(length <= v.bytes, "Tek gösterge parça sınırını aşıyor")
                if len(batch) >= v.records or size + length > v.bytes:
                    number += 1
                    flush(batch, number)
                    if number >= v.shards:
                        raise Failure(
                            "validation",
                            f"{name} için ek parça gerekiyor. Kısmi yayın engellendi.",
                        )
                    size = 0
                    batch = []
                batch.append(row)
                size += length
            flush(batch, number + 1)
            if number:
                feeds.warnings.append(
                    f"{name} {number + 1} parçaya ayrıldı. Tüm parçalara abone olun."
                )
