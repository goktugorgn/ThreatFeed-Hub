"""Pin the connection to a vetted public address. Keep SNI and TLS verification."""

import gzip
import http.client as http
import io
import ipaddress
import json
import socket
import ssl
import time
from typing import Any

from .config import Source
from .models import Failure, require


class PublicHTTPS(http.HTTPSConnection):
    def connect(self) -> None:
        infos = socket.getaddrinfo(self.host, 443, type=socket.SOCK_STREAM)
        for _, _, _, _, addr in infos:
            ip = ipaddress.ip_address(str(addr[0]))
            require(
                ip.is_global
                and not ip.is_multicast
                and not ip.is_reserved
                and not ip.is_link_local,
                "Hedef genel bir IP adresi değil",
                "network",
            )
        with socket.create_connection((str(infos[0][4][0]), 443), timeout=self.timeout) as sock:
            self.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=self.host)


class Client:
    def __init__(self, settings: Source):
        self.settings = settings
        self.requests = 0

    def get(self, path: str) -> Any:
        cfg = self.settings
        for attempt in range(cfg.retries + 1):
            if self.requests:
                time.sleep(cfg.delay)
            self.requests += 1
            conn = PublicHTTPS("siberguvenlik.gov.tr", timeout=cfg.timeout)
            wait = cfg.backoff * 2**attempt
            try:
                conn.request(
                    "GET",
                    path,
                    headers={
                        "Accept": "application/json",
                        "Accept-Encoding": "gzip",
                        "User-Agent": "ThreatFeedHub/0.1",
                    },
                )
                resp = conn.getresponse()
                if resp.status in (429, 500, 502, 503, 504):
                    retry = resp.getheader("Retry-After", "")
                    if retry.isdecimal():
                        wait = max(wait, float(retry))
                    error = Failure("http", f"HTTP {resp.status}")
                else:
                    require(resp.status == 200, f"HTTP {resp.status}", "http")
                    require(
                        resp.getheader("Content-Type", "").split(";")[0].lower()
                        == "application/json",
                        "JSON bekleniyordu",
                        "schema",
                    )
                    limit = cfg.max_response
                    raw = resp.read(limit + 1)
                    require(len(raw) <= limit, "Yanıt sınırı aşıldı", "http")
                    if resp.getheader("Content-Encoding") == "gzip":
                        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
                            raw = stream.read(limit + 1)
                    require(len(raw) <= limit, "Açılan yanıt sınırı aşıldı", "http")
                    return json.loads(raw.decode("utf8"))
            except (ValueError, RecursionError, EOFError) as exc:
                raise Failure("schema", "Bozuk API yanıtı") from exc
            except (OSError, http.HTTPException) as exc:
                error = Failure("network", type(exc).__name__)
            finally:
                conn.close()
            if attempt >= cfg.retries or wait > 120:
                raise error
            time.sleep(wait)
        raise Failure("network", "Yeniden deneme sınırı aşıldı")
