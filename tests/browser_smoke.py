"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=__import__("os").environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                assert page.get_by_role("link", name="compare BC road deaths and injuries").get_attribute("href") == "https://coolcode.ca/collisionledger/places/british-columbia/"
                page.locator("#explore").wait_for()
                page.locator("#tile-notice").wait_for()
                page.unroute("https://tile.openstreetmap.org/**")
                tile = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#cadfc9"/></svg>'
                page.route("https://tile.openstreetmap.org/**", lambda route: route.fulfill(content_type="image/svg+xml", body=tile))
                page.locator("#retry-tiles").click()
                page.wait_for_selector("img.leaflet-tile-loaded")
                assert page.locator("#tile-notice").is_hidden()
                assert page.locator("#projectlink").is_visible()
                assert page.locator("#junction-map path.leaflet-interactive").count() >= 100
                assert page.locator("#first").input_value() in page.locator("#junction-location").inner_text()
                page.locator("#fit-junctions").click()
                page.locator("#second").select_option("Casualty crashes")
                assert page.locator("#history tbody tr").count() >= 5
                page.locator("#turnexample").click()
                assert "203 pedestrians" in page.locator("#turns").inner_text()
                page.locator("#search").fill("xyz-nothing")
                assert "No matching" in page.locator("#finding").inner_text()
                assert page.locator(".metrics").is_hidden()
                assert page.locator("#annual-bars").is_hidden()
                page.locator("#clear-search").click()
                assert page.locator("#search").input_value() == ""
                assert page.locator("#first").input_value() == "208 ST & 88 AVE & TURNING LANE"
                page.locator("#search").fill("88 Avenue at 208 Street")
                assert page.locator("#first").input_value() == "208 ST & 88 AVE & TURNING LANE"
                assert "88+Avenue" not in page.url
                bars = page.locator("#annual-bars button")
                assert bars.count() == page.locator("#history tbody tr").count()
                assert bars.locator("span").all_text_contents() == page.locator("#history tbody td:last-child").all_text_contents()
                pivot = bars.nth(1).get_attribute("data-year")
                bars.nth(1).click()
                assert page.locator("#year").input_value() == pivot
                assert bars.nth(1).get_attribute("aria-pressed") == "true"
                assert "year=" + pivot in page.url
                page.locator("#clear-search").click()
                assert page.locator("#year").input_value() == pivot
                page.locator("#search").fill("201A ST")
                assert page.locator("#first option").count() >= 1
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                page.reload()
                page.wait_for_function("document.querySelector('#value1').textContent.includes('/ year')")
                assert page.locator("#current-junction").inner_text() == page.locator("#first").input_value()
                result_top = page.locator("#value1").bounding_box()["y"]
                assert 0 <= result_top < 844
                assert result_top < page.locator("#search").bounding_box()["y"]
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                data = json.loads((ROOT / "dist/data/edition.json").read_text())
                for label, profile in data["projectProfiles"].items():
                    page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                    page.get_by_role("link", name="Browse crash histories at completed road projects").click()
                    page.get_by_role("link", name=profile["name"], exact=True).click()
                    assert page.locator("h1").inner_text() == profile["name"]
                    page.get_by_role("link", name="Open this junction and matched comparison on the map").click()
                    page.wait_for_function("document.querySelector('#window').value === 'matched'")
                    assert page.locator("#first").input_value() == label
                    assert page.locator("#year").input_value() == str(profile["year"])
                    annual = {int(y): entry["counts"] for y, entry in data.get("projectArchive", {}).get(label, {}).items()}
                    annual.update(zip(data["years"], data["sites"][label]))
                    for i, period in enumerate(([y for y in profile["pairedYears"] if y < profile["year"]],
                                                [y for y in profile["pairedYears"] if y > profile["year"]]), 1):
                        mean = sum(annual[y][0] for y in period) / len(period)
                        assert page.locator(f"#value{i}").inner_text() == f"{mean:.1f} / year"
                    assert page.locator('#annual-bars [data-period="excluded"]').get_attribute('data-year') == str(profile["year"])
                    assert page.locator('#annual-bars [data-period="before"], #annual-bars [data-period="after"]').count() == len(profile['pairedYears'])
                    page.locator("#window").select_option("all")
                    assert "window=matched" not in page.url
                    assert "excludes the city’s project year" in page.locator("#finding").inner_text()
                    page.locator("#profilelink").click()
                    assert page.locator("h1").inner_text() == profile["name"]
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.get_by_role('link', name='New Westminster junction records').click()
                page.get_by_role('link', name='Explore this junction and other New Westminster intersections').click()
                page.wait_for_function("document.querySelector('#first').value === 'BRAID ST & BRUNETTE AVE'")
                assert page.locator('#municipality').input_value() == 'new-westminster'
                assert page.locator('#turnexample').is_hidden()
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?municipality=new-westminster")
                page.wait_for_function("document.querySelector('#value2').textContent.includes('/ year')")
                assert '/ year' in page.locator('#value1').inner_text()
                assert '535' in page.locator('#edition').inner_text() or 'named junctions' in page.locator('#edition').inner_text()
                page.locator('#search').fill('ROYAL AVE')
                page.locator('#first').select_option('ROYAL AVE & SIXTH ST')
                page.reload(); page.wait_for_function("document.querySelector('#first').value === 'ROYAL AVE & SIXTH ST'")
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, data, filters and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
