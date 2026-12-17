from pathlib import Path

import pytest

from scripts.readme_dashboard import counts, render

README = Path("README.md").read_text("utf8")


def sample():
    return counts(
        {
            "total": 1204,
            "types": {"domain": 1200, "ipv4": 3, "url": 1},
            "categories": {"phishing": 30, "other": 3},
        }
    )


def test_dashboard_changes_only_marked_numbers():
    original = README + "\nBir kullanıcı düzenlemesi.\n"
    first = render(original, sample())
    assert first.endswith("Bir kullanıcı düzenlemesi.\n")
    assert "<!-- tfh:total -->1.204" in first
    assert "<!-- tfh:phishing -->30" in first
    assert render(first, sample()) == first
    second = render(first, sample() | {"phishing": 31})
    assert first.replace("<!-- tfh:phishing -->30", "<!-- tfh:phishing -->31") == second


@pytest.mark.parametrize(
    "invalid",
    [
        {"total": 0},
        {"ipv4": -1},
        {"phishing": "<script>"},
        {"phishing": True},
        {"phishing": 1205},
        {"url": 0},
        {"extra": 10},
    ],
)
def test_dashboard_rejects_untrusted_values(invalid):
    with pytest.raises(ValueError):
        render(README, sample() | invalid)


def test_dashboard_refuses_missing_or_duplicate_markers():
    for text in [README.replace("<!-- tfh:url -->", ""), README + "<!-- tfh:url -->15"]:
        with pytest.raises(ValueError):
            render(text, sample())
