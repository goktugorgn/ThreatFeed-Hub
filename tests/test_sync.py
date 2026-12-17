import os
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest
from conftest import row

from threatfeed.config import Source, Vendor
from threatfeed.models import Failure
from threatfeed.network import Client
from threatfeed.publishing import lock, read, validate
from threatfeed.sync import sync


def root(cfg):
    return Path(cfg.output) / "current"


def test_full_delta_reconcile_and_dry(cfg, api):
    first = sync(cfg)
    assert first["mode"] == "full" and first["sources"]["sgb"]["requests"] == 3
    f = root(cfg) / "feeds/domains.txt"
    before = f.stat().st_ino
    assert not sync(cfg, "full")["changed"]
    assert before == f.stat().st_ino
    initial = root(cfg).resolve()
    api[:] = [row(5)]
    assert sync(cfg, "delta", dry=True)["statistics"]["total"] == 5
    assert root(cfg).resolve() == initial
    report = sync(cfg)
    assert report["mode"] == "delta" and report["statistics"]["added"] == 1
    assert len(f.read_text().splitlines()) == 5
    api.clear()
    assert sync(cfg, "delta")["statistics"]["total"] == 5
    api.extend(row(i) for i in range(1, 5))
    api[0]["desc"] = "MC"
    stats = sync(cfg, "full")["statistics"]
    assert stats["removed"] == stats["modified"] == 1
    assert stats["categories"] == {"c2": 1, "phishing": 3}
    assert len(read(root(cfg) / "metadata/history.json")["points"]) == 5
    assert validate(root(cfg).resolve(), cfg)["statistics"] == stats


@pytest.mark.parametrize(
    "damage",
    [
        "empty",
        "duplicate",
        "malformed",
        "large",
        "small",
        "bad",
        "partial",
        "drift",
        "disk",
        "schema",
    ],
)
def test_preserve(cfg, api, damage, monkeypatch):
    sync(cfg)
    before = root(cfg).resolve()
    state = (before / "inventory/state.json").read_bytes()
    previous = Client.get

    def broken(self, path):
        result = previous(self, path)
        if result["page"] == 1:
            if damage == "partial":
                result["models"].pop()
            if damage == "drift":
                result["totalCount"] += 1
            if damage == "schema":
                del result["count"]
        return result

    monkeypatch.setattr(Client, "get", broken)
    if damage == "empty":
        api.clear()
    elif damage == "duplicate":
        api[-1] = api[0]
    elif damage == "malformed":
        del api[-1]["url"]
    elif damage == "large":
        api.extend(row(i) for i in range(5, 20))
    elif damage == "small":
        del api[1:]
    elif damage == "bad":
        api[0]["url"] = "invalid"
    elif damage == "disk":
        monkeypatch.setattr(
            os, "replace", lambda *args: (_ for _ in ()).throw(OSError("disk full"))
        )
    with pytest.raises((Failure, OSError)):
        sync(cfg, "full", approve=damage not in {"small", "large"})
    assert root(cfg).resolve() == before
    assert state == (before / "inventory/state.json").read_bytes()
    validate(before, cfg)
    if damage in {"small", "large"}:
        assert sync(cfg, "full", approve=True)["warnings"]


def test_policy_and_provenance(cfg, api):
    cfg.sources["local"] = Source("file", "private.txt", "owned", enabled=True)
    (cfg.folder / "private.txt").write_text(
        "h1.example.org\nh1.example.org\n192.0.2.1\n192.0.2.0/24\n2001:db8::1\n"
    )
    api.extend(
        [
            row(6, "url", "https://h2.example.org/Bad"),
            row(7, "url", "site.example.net/Path"),
            row(8, value="h1.example.org", code="BP"),
            row(9, value="h3.example.org", code="../../foo"),
        ]
    )
    allow = cfg.folder / "allowlist"
    deny = cfg.folder / "denylist"
    allow.mkdir()
    deny.mkdir()
    (allow / "domains.txt").write_text("H2.example.org\n*.safe.example.org")
    (allow / "ipv4.txt").write_text("192.0.2.1")
    (deny / "domains.txt").write_text("h2.example.org\na.safe.example.org\nh5.example.org")
    r = sync(cfg)
    assert r["statistics"]["filtered"] == 5
    assert len(list((Path(cfg.output) / "private").glob("*.jsonl"))) == 1
    base = root(cfg) / "feeds"
    for path in base.rglob("*.txt"):
        text = path.read_text()
        assert not any(k in text for k in ["h2.example", "safe.example", "192.0.2."])
    assert "site.example.net" not in (base / "domains.txt").read_text()
    assert (base / "url-hosts.txt").read_text() == "site.example.net\n"
    assert "h5.example.org" in (base / "all.txt").read_text()
    assert (base / "categories/financial-phishing/domains.txt").read_text() == "h1.example.org\n"
    api[:] = [row(2), row(3), row(4)]
    sync(cfg, "full", source="sgb", approve=True)
    assert "h1.example.org" in (base / "domains.txt").read_text()
    assert not any("allowlist" in p.name for p in root(cfg).rglob("*"))


def test_state_checksum_recovery_and_lock(cfg, api):
    sync(cfg)
    (root(cfg) / "inventory/state.json").write_text("{}")
    assert sync(cfg)["mode"] == "full"
    (root(cfg) / "feeds/domains.txt").write_bytes(b"bad\r\n")
    with pytest.raises(Failure):
        validate(root(cfg).resolve(), cfg)
    assert sync(cfg, approve=True)["mode"] == "full"
    with lock(Path(cfg.output)), pytest.raises(Failure):
        sync(cfg)


def test_vendor(cfg, api):
    cfg.vendors["sophos"] = Vendor(
        ["full", "phishing", "critical", "high-confidence", "custom"], records=2, categories=["PH"]
    )
    api[3]["criticality_level"] = 10
    api.append(row(5, "ip6", "2001:db8::2"))
    r = sync(cfg)
    assert r["warnings"]
    vendor = root(cfg) / "feeds/vendors/sophos"
    assert not (vendor / "full/ipv6-001.txt").exists()
    assert (vendor / "critical/domains-001.txt").read_text() == "h4.example.org\n"
    assert (vendor / "full/domains-001.txt").read_text().startswith("h4.")
    assert not (vendor / "high-confidence/domains-001.txt").read_text()
    cfg.vendors["sophos"].shards = 1
    with pytest.raises(Failure):
        sync(cfg, "full", approve=True)


def test_redistribution(cfg, api, monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with pytest.raises(Failure):
        sync(cfg)
    assert sync(cfg, dry=True)["publication"] == "dry-run"


def test_combined_domains(cfg, api):
    cfg.include_url_hosts = True
    api.extend(
        [row(9, "url", "https://path.example.org/One"), row(10, "url", "https://192.0.2.1/A")]
    )
    sync(cfg)
    assert (root(cfg) / "feeds/url-hosts.txt").read_text() == "path.example.org\n"
    assert "path.example.org" in (root(cfg) / "feeds/domains.txt").read_text()
    cfg.include_url_hosts = False
    sync(cfg, approve=True)
    assert "path.example.org" not in (root(cfg) / "feeds/domains.txt").read_text()


def test_symlink_escape(cfg, api, tmp_path):
    path = Path(cfg.output)
    path.mkdir()
    (path / "current").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(Failure):
        sync(cfg)


def test_bad_id_on_invalid_row(cfg, api):
    cfg.max_invalid = 0.5
    api.append(row(2, value="invalid"))
    with pytest.raises(Failure, match="kimliği"):
        sync(cfg, "full", approve=True)


def test_fixed_snapshot_time(cfg, api, monkeypatch):
    from urllib.parse import parse_qs, urlsplit

    from threatfeed.sources.sgb import SGBSource

    get = Client.get
    requests = []

    def capture(self, path):
        requests.append(parse_qs(urlsplit(path).query))
        return get(self, path)

    monkeypatch.setattr(Client, "get", capture)
    adapter = SGBSource("sgb", cfg.sources["sgb"], "2026-12-17T11:16:30.123+03:00", False)
    assert len(list(adapter.fetch(None))) == len(api)
    assert [q["page"][0] for q in requests] == ["1", "2", "1"]
    assert all(q["date_lte"] == ["2026-12-17 08:16:30"] for q in requests)


@pytest.mark.parametrize("mode", ["auto", "delta", "full"])
def test_remove_legacy_sensitive_url(cfg, api, mode, monkeypatch):
    api.extend(row(i, "url", f"example.org/{i}") for i in range(5, 10))
    value = "example.org/private?client_secret=sample"
    api.append(row(10, "url", value))
    cfg.sources["sgb"].interval_minutes = 55
    cfg.max_invalid = 0.15
    with monkeypatch.context() as old:
        old.setattr("threatfeed.normalization.check_parameters", lambda query, **kwargs: None)
        sync(cfg, "full")
    assert value in (root(cfg) / "feeds/urls.txt").read_text()
    if mode == "delta":
        api.clear()
    status = sync(cfg, mode)
    assert status["mode"] == ("cached" if mode == "auto" else mode)
    assert status["statistics"]["removed"] == 1
    assert status["statistics"]["inventory"] == 9
    for path in [*root(cfg).rglob("*.txt"), *root(cfg).rglob("*.jsonl")]:
        assert "example.org/private" not in path.read_text()


@pytest.mark.parametrize("mode", ["auto", "delta", "full"])
def test_sgb_token_urls_preserved(cfg, api, mode):
    urls = {"example.org/path?token=sample", "example.org/Other?xToken=value&xToken=sample"}
    api.extend(row(i, "url", v) for i, v in enumerate(sorted(urls), 5))
    cfg.sources["sgb"].interval_minutes = 55
    sync(cfg, "full")
    if mode == "delta":
        api.clear()
    sync(cfg, mode)
    validate(root(cfg).resolve(), cfg)
    for name in ("urls.txt", "categories/phishing/urls.txt", "vendors/sophos/full/urls-001.txt"):
        assert set((root(cfg) / "feeds" / name).read_text().splitlines()) == urls


def test_token_policy_stays_source_specific(cfg, api):
    from threatfeed.normalization import SensitiveURL, normalize
    from threatfeed.sources import FileSource

    value = "example.org/path?token=sample"
    src = Source("file", "custom.txt", "local", enabled=True)
    (cfg.folder / src.endpoint).write_text(value)
    assert list(FileSource("sgb", src, cfg.folder, "now", True).fetch(None)) == [None]
    with pytest.raises(SensitiveURL):
        normalize(value + "&password=sample", "url", sgb=True)


def test_lite_uses_publication_window_and_expires_on_delta(cfg, api, monkeypatch):
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz)

    monkeypatch.setattr("threatfeed.sync.datetime", Clock)
    dates = [
        now.replace(tzinfo=None),
        (now - timedelta(days=90)).astimezone(timezone(timedelta(hours=-3))),
        now - timedelta(days=90, microseconds=1),
        now - timedelta(days=180),
        now - timedelta(days=365),
        now - timedelta(days=366),
        now + timedelta(days=1),
        now,
    ]
    api[:] = [dict(row(i), date=d.isoformat()) for i, d in enumerate(dates, 1)]
    api.extend(
        [
            dict(row(9, value="h1.example.org"), date=now.isoformat()),
            dict(row(10, "ip", "192.0.2.1"), date=now.isoformat()),
        ]
    )
    for folder, value in (("allowlist", "h8"), ("denylist", "undated")):
        (cfg.folder / folder).mkdir()
        (cfg.folder / folder / "domains.txt").write_text(f"{value}.example.org\n")
    cfg.vendors["sophos"].records = 2
    sync(cfg, "full")
    base = root(cfg) / "feeds/vendors"

    def domains(profile):
        return [
            v
            for f in sorted((base / "sophos" / profile).glob("domains-*.txt"))
            for v in f.read_text().splitlines()
        ]

    full = domains("full")
    assert len(full) == 8 and "undated.example.org" in full
    for days, n in [(90, 2), (180, 4), (365, 5)]:
        profile = f"lite-{days}d"
        assert domains(profile) == [f"h{i}.example.org" for i in range(1, n + 1)]
        assert len(list((base / "sophos" / profile).glob("domains-*.txt"))) == (n + 1) // 2
        assert (base / "watchguard" / profile / "ipv4-001.txt").read_text() == "192.0.2.1\n"
    api.clear()
    now += timedelta(hours=1)
    assert sync(cfg, "delta")["mode"] == "delta"
    assert domains("full") == full
    assert domains("lite-90d") == ["h1.example.org"]
    assert domains("lite-180d") == ["h1.example.org", "h2.example.org", "h3.example.org"]
    assert len(domains("lite-365d")) == 4
    assert not (base / "sophos/lite-365d/domains-003.txt").exists()


def test_lite_device_matrix_and_opt_out(cfg, api):
    now = datetime.now(UTC).isoformat()
    api[:] = [dict(row(1), date=now), dict(row(2, "ip", "192.0.2.1"), date=now)]
    sync(cfg, "full")
    base = root(cfg) / "feeds/vendors"
    both = {"sophos", "fortigate", "paloalto"}
    expected = {
        "domains-001.txt": (both | {"pihole", "adguard"}, "h1.example.org\n"),
        "ipv4-001.txt": (both | {"watchguard", "pfsense", "opnsense"}, "192.0.2.1\n"),
    }
    for profile in ("lite-90d", "lite-180d", "lite-365d"):
        assert {f: f.read_text() for f in base.glob(f"*/{profile}/*.txt")} == {
            base / vendor / profile / filename: value
            for filename, (vendors, value) in expected.items()
            for vendor in vendors
        }
    cfg.vendors["fortigate"].profiles = ["full"]
    sync(cfg, "delta")
    assert not list((base / "fortigate").glob("lite-*"))
    assert (base / "fortigate/full/domains-001.txt").read_text() == "h1.example.org\n"
