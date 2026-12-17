import json
import logging
import os
from urllib.parse import urlsplit

from .config import Settings
from .models import require
from .network import PublicHTTPS


def notify(cfg: Settings, event: str) -> None:
    if not cfg.webhook_host:
        return
    try:
        url = urlsplit(os.environ["THREATFEED_WEBHOOK"])
        require(
            url.scheme == "https" and url.netloc == cfg.webhook_host and not url.fragment,
            "Webhook origin mismatch",
        )
        conn = PublicHTTPS(cfg.webhook_host, timeout=8)
        try:
            conn.request(
                "POST",
                url.path + ("?" + url.query if url.query else ""),
                json.dumps({"event": event, "application": "threatfeed"}),
                {"Content-Type": "application/json"},
            )
            require(200 <= conn.getresponse().status < 300, "Delivery rejected")
        finally:
            conn.close()
    except Exception:
        logging.warning("Bildirim gönderilemedi")
