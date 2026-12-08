import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(r"C:\laragon\www\smart-learning-analytic\temp\playwright")))
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = Path(r"C:\laragon\www\smart-learning-analytic\temp")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def login(page, email, url_expected):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill("#email", email)
    page.fill("#password", "password123")
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    print(email, "->", page.url)

def shot(page, name, wait=1800):
    page.wait_for_timeout(wait)
    page.screenshot(path=str(OUT / name), full_page=False)
    print("saved", name, page.title())

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(f"{BASE}/login", wait_until="networkidle")
    shot(page, "skppl-login.png", 800)

    login(page, "admin@gmail.com", "admin")
    shot(page, "skppl-admin-dashboard.png")
    page.goto(f"{BASE}/admin/dashboard?tab=upload", wait_until="networkidle")
    shot(page, "skppl-admin-upload.png")
    page.goto(f"{BASE}/admin/akun", wait_until="networkidle")
    shot(page, "skppl-admin-akun.png")

    ctx2 = browser.new_context(viewport={"width": 1440, "height": 900})
    page2 = ctx2.new_page()
    login(page2, "dosen@gmail.com", "dosen")
    page2.goto(f"{BASE}/dosen/dashboard?tab=dashboard", wait_until="networkidle")
    shot(page2, "skppl-dosen-dashboard.png", 2500)
    page2.goto(f"{BASE}/dosen/dashboard?tab=ews&status_ews=prioritas", wait_until="networkidle")
    shot(page2, "skppl-dosen-ews.png", 2000)

    ctx3 = browser.new_context(viewport={"width": 1440, "height": 900})
    page3 = ctx3.new_page()
    login(page3, "kaprodi@gmail.com", "kaprodi")
    page3.goto(f"{BASE}/kaprodi/dashboard", wait_until="networkidle")
    shot(page3, "skppl-kaprodi-dashboard.png", 2500)

    browser.close()
