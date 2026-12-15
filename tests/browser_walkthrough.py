"""Optional: clicks through the whole app in a headless browser and saves the CSV and screenshots.

Needs: pip install playwright, and Chrome (adjust executable_path below).
Example (opened as a file): python3 tests/browser_walkthrough.py /tmp/walk "group=2&pid=TEST1" shots
Example (through server.py): python3 tests/browser_walkthrough.py /tmp/walk "pid=TEST1" --url http://localhost:8000/
Answers are random; the output is only for checking the app, never for analysis.
"""
import sys, random, pathlib
from playwright.sync_api import sync_playwright
args = sys.argv[1:]
url = None
if "--url" in args:
    i = args.index("--url"); url = args[i + 1]; del args[i:i + 2]
app = url or (pathlib.Path(__file__).resolve().parent.parent / "app" / "index.html").as_uri()
out = pathlib.Path(args[0]); out.mkdir(parents=True, exist_ok=True)
query = args[1]; shots = len(args) > 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1400, "height": 1000}, accept_downloads=True)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(app + "?" + query)
    if shots: pg.screenshot(path=str(out/"01-welcome.png"), full_page=True)
    pg.check("#consent"); pg.click("#start")
    for name, val in [("can_read_code", "yes" if "track=text" not in query else "no"), ("programming_years", "3-5"), ("diff_familiarity", "4"), ("role", "master"), ("age_group", "20-24"), ("gender", "prefer_not"), ("device", "laptop")]:
        pg.check(f'input[name="{name}"][value="{val}"]')
    pg.click("#next")
    if shots: pg.screenshot(path=str(out/"02-intro.png"), full_page=True)
    pg.click("#next")
    n = 0
    while True:
        if pg.locator("#yes").count():
            pg.wait_for_timeout(60)
            if shots and n in (2, 12): pg.screenshot(path=str(out/f"task-{n}.png"), full_page=True)
            pg.click("#yes" if random.random() < .5 else "#no"); n += 1
            if pg.locator("#cont").count(): pg.click("#cont")
        elif pg.locator('input[name="preferred_layout"]').count():
            pg.check('input[name="preferred_layout"][value="none"]'); pg.fill("#comments", 'fine, "ok"')
            if url:  # the server saves the file; wait for the thank-you page
                pg.click("#next"); pg.wait_for_selector("text=You can close this page", timeout=10000); break
            with pg.expect_download() as d: pg.click("#next")
            d.value.save_as(str(out/d.value.suggested_filename)); break
        elif pg.locator("#next").count():
            btn = pg.locator("#next")
            if btn.is_disabled(): pg.wait_for_timeout(500); continue
            if shots and "break" in pg.content().lower(): pg.screenshot(path=str(out/"pause.png"))
            btn.click()
        else:
            print("stuck", pg.content()[:500]); break
    print("tasks answered", n, "errors", errors)
    b.close()
