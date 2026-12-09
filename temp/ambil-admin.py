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
    pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(1200)
    print("url", pg.url)
    for name,url in [("skppl-admin-dashboard.png",f"{BASE}/admin/dashboard?tab=dashboard"),("skppl-admin-upload.png",f"{BASE}/admin/dashboard?tab=upload"),("skppl-admin-akun.png",f"{BASE}/admin/akun"),("skppl-admin-penugasan.png",f"{BASE}/admin/penugasan")]:
        pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(1800)
        pg.screenshot(path=str(OUT/name), full_page=False); print("saved", name, pg.title())
    b.close()
