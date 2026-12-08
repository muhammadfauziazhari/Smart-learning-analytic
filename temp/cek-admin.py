import sys
from pathlib import Path
sys.path.insert(0, str(Path(r"C:\laragon\www\smart-learning-analytic\temp\playwright")))
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8000"; CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME, headless=True)
    for email in ["admin@gmail.com","admin@edutrack.com"]:
        for pw in ["password123","admin123","admin","password","12345678","Admin123!"]:
            pg=b.new_page()
            pg.goto(f"{BASE}/login", wait_until="networkidle")
            pg.fill("#email", email); pg.fill("#password", pw)
            pg.click("button[type=submit]"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
            ok = "/admin" in pg.url
            err = pg.locator(".text-red-600, .text-red-700, [role=alert]").all_inner_texts()
            print(email, pw, "->", pg.url, "ERR", err[:1])
            pg.close()
            if ok: raise SystemExit
    b.close()
