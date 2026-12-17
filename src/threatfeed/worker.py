"""İsteğe bağlı yerel zamanlayıcı. Devam eden yayını kesmeden durur."""

import logging
import signal
import threading
from pathlib import Path

from .cli import LogFormat
from .config import load
from .models import Failure
from .notifications import notify
from .sync import sync


def main() -> None:
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    handler = logging.StreamHandler()
    handler.setFormatter(LogFormat(True, "worker"))
    logging.basicConfig(handlers=[handler], level="INFO")
    while not stop.is_set():
        cfg = load(Path("config/settings.toml"))
        try:
            result = sync(cfg)
            logging.info("Yayın tamamlandı", extra={"duration": result["elapsed"]})
            if result["mode"] == "full":
                notify(cfg, "full_success")
            if any("güncel değil" in w for w in result["warnings"]):
                notify(cfg, "stale")
            if result["warnings"]:
                notify(cfg, "warnings")
        except (Failure, OSError, ValueError) as exc:
            kind = exc.kind if isinstance(exc, Failure) else "publishing"
            logging.error("Yayın başarısız", extra={"error_category": kind})
            notify(cfg, kind + "_failure")
        stop.wait(3600)


if __name__ == "__main__":
    main()
