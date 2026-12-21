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


def test_shifted_columns(cfg, tmp_path, capsys):
    import json
    from subprocess import CompletedProcess, TimeoutExpired

    cfg.sources["sgb"].redistribution = True
    value = b"example.org/p?xtoken=sample"
    row = IOC(value.decode(), "url", "sgb", "123", "PH", "now", metadata={"type": "url"})
    inv = tmp_path / "inventory/part-000001.jsonl"
    inv.parent.mkdir()
    inv.write_text(encode(row) + "\n")
    path = tmp_path / "feeds/urls.txt"
    path.parent.mkdir()
    path.write_bytes(b"prefix\n" + value + b"\n")
    exact = finding(path, value)
    shifted = exact | {"StartLine": 2, "EndLine": 2}
    for key in ("StartColumn", "EndColumn"):
        shifted[key] -= 8

    def result(items):
        return CompletedProcess([], 42, json.dumps(items).encode())

    with patch("subprocess.run", side_effect=[result([shifted]), result([exact])]) as run:
        scan(cfg, tmp_path)
        assert run.call_args.args[0][:2] == ["gitleaks", "stdin"]
        assert run.call_args.kwargs["input"] == value + b"\n"
    for response in [
        result([]),
        result([exact, exact]),
        result([exact | {"RuleID": "other"}]),
        result([exact | {"StartLine": 2, "EndLine": 2}]),
        result([exact | {"StartColumn": 1}]),
        CompletedProcess([], 0, b"[]"),
        CompletedProcess([], 42, b"invalid"),
        TimeoutExpired("gitleaks", 10),
    ]:
        with (
            patch("subprocess.run", side_effect=[result([shifted]), response]),
            pytest.raises(Failure),
        ):
            scan(cfg, tmp_path)
    logs = capsys.readouterr()
    assert "sample" not in logs.out + logs.err
    assert "REDACTED" not in logs.out + logs.err


def test_chunk_boundary(cfg, tmp_path):
    import base64
    import hashlib
    import shutil

    if not shutil.which("gitleaks"):
        pytest.skip("Gitleaks kurulu değil")
    cfg.sources["sgb"].redistribution = True
    sample = base64.urlsafe_b64encode(hashlib.sha512(b"fixture").digest())[:52]
    value = b"https://example.invalid/" + b"x" * 439 + b"?idtoken=" + sample
    row = IOC(value.decode(), "url", "sgb", "123", "PH", "now", metadata={"type": "url"})
    inv = tmp_path / "inventory/part-000001.jsonl"
    inv.parent.mkdir()
    inv.write_text(encode(row) + "\n")
    path = tmp_path / "feeds/categories/phishing/all.txt"
    path.parent.mkdir(parents=True)
    # Place the parameter at byte 2418852 across the 8.30.1 scanner chunk boundary.
    path.write_bytes(b"a" * 8 + (b"x" * 19 + b"\n") * 120919 + value + b"\n")
    scan(cfg, tmp_path)
    inv.unlink()
    with pytest.raises(Failure):
        scan(cfg, tmp_path)
