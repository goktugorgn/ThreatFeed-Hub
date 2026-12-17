"""Offline, deterministic SGB-shaped pages. No outbound requests."""

import argparse
import json
import resource
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from threatfeed.config import load
from threatfeed.sync import sync


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10000)
    n = parser.parse_args().count
    cfg = load(Path("config/settings.toml"))
    s = cfg.sources["sgb"]
    s.enabled = True
    s.min_records = 1
    cfg.dashboard = False

    def page(client: object, path: str) -> dict:
        args = parse_qs(urlsplit(path).query)
        delta = "date_gte" in args
        count = max(1, n // 100) if delta else n
        offset = n if delta else 0
        size = s.page_size
        index = int(args["page"][0]) - 1
        rows = [
            dict(
                id=i,
                url=f"host{i:07}.example.org",
                type="domain",
                desc="PH",
                source="TEST",
                date="2026-01-01 00:00:00",
                criticality_level=4,
                connectiontype="PH",
            )
            for i in range(offset + index * size + 1, offset + min((index + 1) * size, count) + 1)
        ]
        return dict(
            page=index,
            pageCount=(count + size - 1) // size,
            models=rows,
            count=len(rows),
            totalCount=count,
        )

    with tempfile.TemporaryDirectory() as tmp, patch("threatfeed.network.Client.get", page):
        cfg.output = tmp
        cfg.folder = Path(tmp)
        for mode in ("full", "delta"):
            start = time.monotonic()
            cpu = time.process_time()
            r = sync(cfg, mode)
            print(
                json.dumps(
                    dict(
                        mode=mode,
                        records=r["statistics"]["total"],
                        seconds=round(time.monotonic() - start, 2),
                        cpu=round(time.process_time() - cpu, 2),
                        peak_mib=round(
                            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                            / (1048576 if sys.platform == "darwin" else 1024),
                            2,
                        ),
                    )
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
