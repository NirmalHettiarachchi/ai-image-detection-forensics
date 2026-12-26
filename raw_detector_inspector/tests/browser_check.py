"""Drive the running UI in Chrome. Needs playwright (developer check only, not an app dependency).
  python tests/browser_check.py RAW_FILE IMAGE_FILE SCREENSHOT_DIR"""
import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

raw, image, shots = map(Path, sys.argv[1:4])
URL = "http://127.0.0.1:8765/"
hosts, console, done = set(), [], []
with sync_playwright() as p, tempfile.TemporaryDirectory() as temp:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport=dict(width=1000, height=1300), accept_downloads=True)
    page.on("request", lambda r: hosts.add(r.url.split("/")[2] if r.url.startswith("http") else r.url[:5]))
    page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: console.append(str(e)))
    page.goto(URL)
    expect(page.locator("#go")).to_be_enabled(timeout=60000)

    def run(path):
        page.set_input_files("#file", path)
        page.click("#go")
        expect(page.locator("#go")).to_have_text("Analyse", timeout=90000)

    def export(kind):
        with page.expect_download() as d:
            page.click(f"[data-export={kind}]")
        target = Path(temp, "x." + kind)
        d.value.save_as(target)
        return target.read_text(encoding="utf-8")

    run(image)
    assert page.is_visible("#result") and page.locator("#scores tbody tr").count() == 2
    assert "cutoff_view" not in json.loads(export("json"))
    page.screenshot(path=shots / "standard.png", full_page=True)
    done.append("standard image, scores and JSON export")
    page.check("[value=raw]")
    page.check("#shift")
    run(raw)
    assert page.locator("#scores tbody tr").count() == 6 and page.locator("#crops figure").count() == 5
    page.click("#cutoffbox summary")
    page.fill("#cutoff", "0.3")
    page.click("#apply")
    expect(page.locator("#cutoffsource")).to_contain_text("User-selected")
    assert json.loads(export("json"))["cutoff_view"]["user_selected"] and export("csv").count("\n") == 7
    page.fill("#cutoff", "0.5")
    page.click("#apply")
    expect(page.locator("#cutoffsource")).to_contain_text("upstream repositories")
    page.screenshot(path=shots / "raw.png", full_page=True)
    done.append("RAW comparison, shift, cutoff view, JSON and CSV export")
    page.check("[value=raw]")
    run(image)
    assert not page.is_visible("#result") and "LibRaw" in page.inner_text("#message")
    done.append("wrong file type shows an error and hides the old result")
    page.set_viewport_size(dict(width=390, height=800))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    done.append("no sideways scrolling at 390 px")
    browser.close()
unexpected = [c for c in console if "422" not in c]  # the browser logs the intended error response
print(json.dumps(dict(passed=done, hosts_contacted=sorted(hosts), console_errors=unexpected), indent=1))
assert hosts <= {"127.0.0.1:8765", "data:", "blob:"} and not unexpected
