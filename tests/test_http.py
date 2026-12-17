import gzip
from unittest.mock import MagicMock, patch

import pytest

from threatfeed.models import Failure
from threatfeed.network import Client, PublicHTTPS
from threatfeed.notifications import notify


@pytest.mark.parametrize("code", [429, 500, 502, 503, 504, 0])
def test_retry(cfg, code):
    client = Client(cfg.sources["sgb"])
    bad = MagicMock(status=code)
    bad.getheader.return_value = "1"
    good = MagicMock(status=200)
    good.getheader.side_effect = ["application/json", "gzip"]
    good.read.return_value = gzip.compress(b'{"ok":true}')
    with patch("threatfeed.network.PublicHTTPS") as conn, patch("time.sleep"):
        conn.return_value.getresponse.side_effect = [bad if code else TimeoutError(), good]
        assert client.get("/") == {"ok": True}
        assert client.requests == 2


@pytest.mark.parametrize(
    ("status", "body"),
    [(200, b"<html>"), (200, b"[" * 100), (400, b"{}"), (301, b"{}"), (403, b"{}"), (503, b"")],
)
def test_failure(cfg, status, body):
    cfg.sources["sgb"].max_response = 50
    with patch("threatfeed.network.PublicHTTPS") as conn, patch("time.sleep"):
        response = conn.return_value.getresponse.return_value
        response.status = status
        response.getheader.return_value = "application/json"
        response.read.return_value = body
        with pytest.raises(Failure):
            Client(cfg.sources["sgb"]).get("/")


def test_ssrf_and_notification(cfg, monkeypatch):
    with (
        patch("socket.getaddrinfo", return_value=[(1, 2, 3, 4, ("127.0.0.1", 443))]),
        pytest.raises(Failure),
    ):
        PublicHTTPS("example.org").connect()
    cfg.webhook_host = "example.org"
    monkeypatch.setenv("THREATFEED_WEBHOOK", "https://example.org/message")
    with patch("threatfeed.notifications.PublicHTTPS") as conn:
        conn.return_value.request.side_effect = TimeoutError()
        notify(cfg, "failure")
        assert conn.return_value.close.called
