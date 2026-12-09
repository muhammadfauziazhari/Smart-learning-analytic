import sys
from pathlib import Path
sys.path.insert(0, str(Path(r"C:\laragon\www\smart-learning-analytic\temp\playwright")))
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8000"; OUT=Path(r"C:\laragon\www\smart-learning-analytic\temp"); CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME, headless=True)
    c=b.new_context(viewport={"width":1440,"height":950})
    pg=c.new_page()
    pg.goto(f"{BASE}/login", wait_until="networkidle")
    pg.fill("#email","admin@edutrack.com"); pg.fill("#password","password123")
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800)
    pg.goto(f"{BASE}/admin/log-import", wait_until="networkidle"); pg.wait_for_timeout(1000)
    print(pg.title(), pg.url)
    pg.screenshot(path=str(OUT/"skppl-admin-riwayat.png"), full_page=False)
    b.close()
