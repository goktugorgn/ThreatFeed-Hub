from unittest.mock import patch

import pytest

from threatfeed.models import IOC, Failure
from threatfeed.scanning import reviewed, scan
from threatfeed.storage import encode


def finding(path, line, inv=False):
    return {
        "RuleID": "generic-api-key",
        "File": str(path),
        "StartLine": 1,
        "EndLine": 1,
        "Match": "xtoken=REDACTED" + ('"' if inv else ""),
        "StartColumn": line.index(b"xtoken=") + 2,
        "EndColumn": line.index(b"sample") + len(b"sample") + 1 + int(inv),
    }


def test_scope(cfg, tmp_path):
    cfg.sources["sgb"].redistribution = True
    value = b"example.org/p?xtoken=sample"
    row = IOC(value.decode(), "url", "sgb", "123", "PH", "now", metadata={"type": "url"})
    inv = tmp_path / "inventory/part-000001.jsonl"
    inv.parent.mkdir()
    encoded = encode(row).encode()
    inv.write_bytes(encoded + b"\n")
    path = tmp_path / "feeds/urls.txt"
    path.parent.mkdir()
    path.write_bytes(value + b"\n")
    txt = finding(path, value)
    assert reviewed([txt, finding(inv, encoded, True)], cfg, tmp_path, False)
    for change in [
        {"StartColumn": 1},
        {"EndLine": 2},
        {"Match": "secret=REDACTED"},
        {"RuleID": "github-pat"},
        {"File": str(tmp_path / "src/settings.py")},
    ]:
        assert not reviewed([txt, txt | change], cfg, tmp_path, False)
    path.write_bytes(value + b"&other=1\n")
    assert not reviewed([txt], cfg, tmp_path, False)
    path.write_bytes(value + b"\n")
    row.source = "local"
    inv.write_text(encode(row) + "\n")
    assert not reviewed([txt], cfg, tmp_path, False)


@pytest.mark.parametrize("report", [b"[]", b"invalid", b"[{}]"])
def test_reject_invalid_reports(cfg, tmp_path, report):
    with patch("subprocess.run") as call:
        call.return_value.returncode = 42
        call.return_value.stdout = report
        with pytest.raises(Failure):
            scan(cfg, tmp_path)
