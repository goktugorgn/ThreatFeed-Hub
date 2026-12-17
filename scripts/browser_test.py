import functools
import http.server
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import sync_playwright

from threatfeed.config import load
from threatfeed.models import IOC
from threatfeed.sources.sgb import SGBSource
from threatfeed.sync import sync


def rows(self, since):
    kinds = [
        ("domain", "host{}.example.org"),
        ("ipv4", "192.0.2.{}"),
        ("ipv6", "2001:db8::{}"),
        ("url", "site.example.org/A{}"),
        ("ipv4-cidr", "198.51.100.0/24"),
        ("ipv6-cidr", "2001:db8:1::/64"),
    ]
    for i in range(1, n):
        k, v = kinds[
            0
            if i > 90
            else 1
            if i <= 44
            else 2
            if i <= 58
            else 3
            if i <= 88
            else 4
            if i == 89
            else 5
        ]
        yield IOC(
            v.format(i),
            k,
            "sgb",
            str(i),
            ["PH", "PH", "PH", "PH", "MD", "MD", "MD", "BP", "MC", "CA"][i % 10],
            self.now,
        )


Path("var").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp, patch.object(SGBSource, "fetch", rows):
    cfg = load(Path("config/settings.toml"))
    cfg.output = tmp
    cfg.folder = Path(tmp)
    cfg.sources["sgb"].enabled = True
    cfg.sources["sgb"].min_records = 1
    cfg.special_ips = True
    for n in (450, 500):  # noqa: B007 - used in the patched fetch iterator
        sync(cfg, "full")
    root = Path(tmp) / "current"
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(
            viewport={"width": 1360, "height": 980},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page.on("pageerror", lambda e: print("ERROR", e))
        page.set_default_timeout(4000)
        page.clock.install()
        page.goto("http://127.0.0.1:" + str(server.server_port))
        page.wait_for_selector(".ring")
        assert page.locator(".brand img").evaluate("img => img.complete && img.naturalWidth > 0")
        assert page.locator('link[rel="icon"]').get_attribute("href") == "icon.png"
        page.screenshot(path="var/desktop.png")
        page.click("#theme")
        page.set_viewport_size({"width": 390, "height": 850})
        page.screenshot(path="var/mobile.png", full_page=False)
        page.click("text=Liste gezgini")
        page.select_option("#vendor", "sophos")
        page.fill("#query", "domains")
        assert page.locator(".feed").count() == 1
        page.click(".feed button")
        assert (page.evaluate("navigator.clipboard.readText()")).endswith("domains-001.txt")
        with page.expect_download() as d:
            page.click(".download")
        assert len(d.value.path().read_text().splitlines()) == 409
        # A new publication must appear without a manual refresh or losing filters.
        n = 501
        updated = sync(cfg, "full")
        page.clock.fast_forward(61000)
        page.wait_for_function(
            "id => document.querySelector('#release').textContent.includes(id)",
            arg=updated["revision"][:12],
        )
        assert page.input_value("#vendor") == "sophos"
        assert page.input_value("#query") == "domains"
        page.route("**/metadata/status.json", lambda route: route.abort())
        page.clock.fast_forward(61000)
        page.wait_for_selector("#notice")
        assert page.locator(".feed").count() == 1
        page.unroute("**/metadata/status.json")
        page.clock.fast_forward(61000)
        page.wait_for_selector("#notice", state="hidden")
        page.click("text=Sistem sağlığı")
        page.wait_for_selector("#details")
        page.click("nav a[href*=overview]")
        page.click("text=Eklenen / silinen")
        assert page.locator("#trend polyline").count() == 2
        assert page.evaluate("document.body.scrollWidth") == 390
        page.route("**/metadata/status.json", lambda route: route.abort())
        page.click("#refresh")
        page.wait_for_selector("#notice")
        assert page.inner_text("#healthBadge") == "Başarısız"
        browser.close()
