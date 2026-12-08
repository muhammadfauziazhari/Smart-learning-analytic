import sys
from pathlib import Path
sys.path.insert(0, str(Path(r"C:\laragon\www\smart-learning-analytic\temp\playwright")))
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8000"; OUT=Path(r"C:\laragon\www\smart-learning-analytic\temp"); CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME, headless=True)
    c=b.new_context(viewport={"width":1440,"height":900})
    pg=c.new_page()
    pg.goto(f"{BASE}/login", wait_until="networkidle")
    pg.fill("#email","admin@edutrack.com"); pg.fill("#password","password123")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(1000)
    pg.get_by_text("Upload Log", exact=True).first.click(); pg.wait_for_timeout(1200)
    print("url", pg.url)
    pg.screenshot(path=str(OUT/"skppl-admin-upload.png"), full_page=False)
    b.close()
