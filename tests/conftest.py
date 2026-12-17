from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from threatfeed.config import load
from threatfeed.network import Client


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)

    def blocked(*args, **kwargs):
        raise AssertionError("Network access blocked")

    monkeypatch.setattr("socket.getaddrinfo", blocked)


@pytest.fixture
def cfg(tmp_path):
    c = load(Path("config/settings.toml"))
    c.output = str(tmp_path / "out")
    c.folder = tmp_path
    s = c.sources["sgb"]
    s.enabled = True
    s.redistribution = False
    s.interval_minutes = 0
    s.min_records = 1
    s.page_size = 2
    c.special_ips = True
    return c


def row(i, kind="domain", value=None, code="PH"):
    return dict(
        id=i,
        url=value or f"h{i}.example.org",
        type=kind,
        desc=code,
        source="TEST",
        date="2026-12-15 02:09:09.126",
        criticality_level=4,
        connectiontype="PH",
    )


@pytest.fixture
def api(monkeypatch):
    rows = [row(i) for i in range(1, 5)]

    def get(self, path):
        self.requests += 1
        args = parse_qs(urlsplit(path).query)
        n = int(args["page"][0]) - 1
        size = int(args["per-page"][0])
        batch = rows[n * size : (n + 1) * size]
        return dict(
            page=n,
            pageCount=(len(rows) + size - 1) // size,
            totalCount=len(rows),
            count=len(batch),
            models=batch,
        )

    monkeypatch.setattr(Client, "get", get)
    return rows
