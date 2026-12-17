import functools
import http.server
import os
import tempfile
import threading
from datetime import datetime, timedelta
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
            published_at=(datetime.fromisoformat(self.now) - timedelta(days=i % 400)).isoformat(),
        )


Path("var").mkdir(exist_ok=True)
with (
    tempfile.TemporaryDirectory() as tmp,
    patch.object(SGBSource, "fetch", rows),
    patch.dict(os.environ, GITHUB_REPOSITORY="test/fixture"),
):
    cfg = load(Path("config/settings.toml"))
    cfg.output = tmp
    cfg.folder = Path(tmp)
    cfg.sources["sgb"].enabled = True
    cfg.sources["sgb"].min_records = 1
    cfg.special_ips = True
    cfg.vendors["fortigate"].records = 150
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
        errors = []
        page.on("pageerror", errors.append)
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
        page.set_viewport_size({"width": 1360, "height": 980})
        assert "tarih sınırı yoktur" in page.inner_text("#scopeText")
        page.click("#scopeHelp summary")
        assert "120 gün" in page.inner_text("#scopeHelp details")
        page.click("#scopeHelp summary")
        page.screenshot(path="var/explorer.png")
        page.fill("#query", "liste-yok")
        assert "bulunamadı" in page.inner_text("#list")
        page.click("#clear")
        page.click('[data-group="categories"]')
        page.wait_for_selector('[data-group="categories"][aria-pressed="true"]')
        page.click("#next")
        assert page.inner_text("#page").startswith("2 /")
        page.select_option("#category", "phishing")
        page.select_option("#indicator", "ipv4-cidr")
        assert page.locator(".feed").count() == 0
        page.check("#empty")
        assert page.locator(".feed").count() == 1
        page.click("#clear")
        page.select_option("#category", "phishing")
        page.fill("#query", "ALAN ADI")
        assert page.locator(".feed").count() == 1
        page.click("#clear")
        page.click('[data-group="devices"]')
        page.wait_for_selector('[data-group="devices"][aria-pressed="true"]')
        page.select_option("#vendor", "fortigate")
        assert "365 günle sınırlı değildir" in page.inner_text("#scopeText")
        page.fill("#query", "domains-002")
        assert page.locator(".parts .feed").count() == 3
        page.click(".parts > .row .copy")
        urls = page.evaluate("navigator.clipboard.readText()").splitlines()
        assert [url.split("/")[-1] for url in urls] == [f"domains-{i:03d}.txt" for i in range(1, 4)]
        page.click("#clear")
        page.select_option("#vendor", "fortigate")
        page.evaluate("window.scrollTo(0,0)")
        page.screenshot(path="var/devices.png")
        page.click('[data-group="lite"]')
        page.wait_for_selector('[data-group="lite"][aria-pressed="true"]')
        assert page.input_value("#vendor") == "fortigate"
        assert page.locator(".feed").count() == 2
        assert "kaynakta yayımlanan" in page.inner_text("#scopeText")
        first_range = page.inner_text("#liteRange")
        assert first_range.endswith("(TSİ)")
        page.click("#windows button[value='180']")
        second_range = page.inner_text("#liteRange")
        assert second_range != first_range
        assert first_range.split(" – ")[1] == second_range.split(" – ")[1]
        page.locator(".feed summary").first.click()
        assert "SHA-256" in page.locator(".feed details").first.inner_text()
        assert "/lite-180d/" in page.locator(".feed details").first.inner_text()
        page.locator(".feed summary").first.click()
        page.screenshot(path="var/lite.png")
        page.click("#theme")
        page.set_viewport_size({"width": 390, "height": 1660})
        page.screenshot(path="var/lite-mobile.png")
        page.set_viewport_size({"width": 390, "height": 850})
        assert page.evaluate("document.body.scrollWidth") == 390
        page.click("#windows button[value='365']")
        assert page.locator(".parts .feed").count() == 3
        assert page.evaluate("document.body.scrollWidth") == 390
        page.click('[data-group="devices"]')
        page.wait_for_selector('[data-group="devices"][aria-pressed="true"]')
        page.select_option("#vendor", "sophos")
        page.fill("#query", "domains")
        assert page.locator(".feed").count() == 1
        page.click(".feed button")
        assert page.evaluate("navigator.clipboard.readText()") == (
            "https://raw.githubusercontent.com/test/fixture/feeds/feeds/vendors/sophos/full/domains-001.txt"
        )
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
        page.unroute("**/metadata/status.json")
        for group in ("devices", "lite", "categories"):
            page.goto(f"http://127.0.0.1:{server.server_port}/#explorer/{group}")
            page.reload()
            page.wait_for_selector(f'[data-group="{group}"][aria-pressed="true"]')
            assert page.evaluate("document.body.scrollWidth") == 390
        assert not errors, errors
        browser.close()
