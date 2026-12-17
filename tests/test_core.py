from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from threatfeed.config import load
from threatfeed.models import Failure, category
from threatfeed.normalization import Rules, normalize
from threatfeed.publishing import fingerprint
from threatfeed.sync import choose


@pytest.mark.parametrize(
    ("text", "result"),
    [
        (" ExAmPLE.ORG. ", "example.org"),
        ("faß.example", "xn--fa-hia.example"),
        ("2001:DB8::0001", "2001:db8::1"),
        ("192.0.2.0/24", "192.0.2.0/24"),
        ("2001:db8::/48", "2001:db8::/48"),
        ("Example.org/File?A=b#C", "example.org/File?A=b#C"),
        ("HTTP://EXAMPLE.org/aB%2F", "http://example.org/aB%2F"),
        ("https://[2001:db8::5]:443/Q", "https://[2001:db8::5]:443/Q"),
    ],
)
def test_normalization(text, result):
    assert normalize(text, special=True)[0] == result


@pytest.mark.parametrize(
    "text",
    [
        "*.example.org",
        ".example.org",
        "bad..example",
        "a_b.org",
        "example.123",
        "10.0.0.1",
        "::",
        "::1",
        "224.0.0.5",
        "127.0.0.1",
        "169.254.169.254",
        "1.2.3.999",
        "https://user@example.org",
        "https://example.org:99999/b",
        "example.org/%xx",
        "https://[::1]/x",
        "https://example.org/\na",
        "file:///etc/passwd",
        "0.0.0.0/0",
        "192.0.2.0/24",
        "xn--.example",
    ],
)
def test_reject(text):
    with pytest.raises(ValueError):
        normalize(text)


def test_category_and_type():
    assert category("MI") == category("MU") == "malware"
    assert "/" not in category("../../a")
    for value in ["example.org/path", "192.0.2.1"]:
        with pytest.raises(ValueError):
            normalize(value, "domain", True)


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("= 5000", "= 10000"),
        ("= 5000", "= -1"),
        ("siberguvenlik.gov.tr/api/address", "127.0.0.1/api/address"),
        ("= false", '= "false"'),
        ('"feeds"', '"main"'),
        ("0.02", "nan"),
        ("0.25", "1.1"),
        ("0.25", "-0.1"),
    ],
)
def test_bad_config(tmp_path, before, after):
    p = tmp_path / "conf.toml"
    p.write_text(Path("config/settings.toml").read_text().replace(before, after))
    with pytest.raises(Failure):
        load(p)


def test_wide_allowlist(cfg):
    folder = cfg.folder / "allowlist"
    folder.mkdir()
    (folder / "domains.txt").write_text("*.co.uk")
    with pytest.raises(ValueError):
        Rules(cfg)
    (folder / "domains.txt").write_text("")
    (folder / "networks.txt").write_text("0.0.0.0/0")
    with pytest.raises(ValueError):
        Rules(cfg)


def test_auto(cfg):
    now = datetime.now(UTC)
    last = dict(
        fingerprint=fingerprint(cfg, "sgb"), watermark=now.isoformat(), full=now.isoformat()
    )
    assert choose("auto", cfg, "sgb", last, now) == "delta"
    cfg.sources["sgb"].interval_minutes = 55
    assert choose("auto", cfg, "sgb", last, now) == "cached"
    assert choose("auto", cfg, "sgb", last, now + timedelta(days=1)) == "full"
    cfg.sources["sgb"].date_filter = False
    assert choose("delta", cfg, "sgb", last, now) == "full"


@pytest.mark.parametrize(
    "query",
    [
        "?access_token=sample",
        "?a=1&T%4Fken=sample",
        "#/view?API-Key=sample",
        "#client_secret=sample",
        "?a=1;password=sample",
    ],
)
def test_sensitive_url_is_rejected_without_echoing_value(query):
    from threatfeed.normalization import SensitiveURL

    with pytest.raises(SensitiveURL) as caught:
        normalize("example.org/path" + query)
    assert "sample" not in str(caught.value)
    assert normalize("example.org/path?token_type=public")[0].endswith("token_type=public")
