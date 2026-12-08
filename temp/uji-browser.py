"""Uji browser nyata (Chrome headless) untuk klaim kompatibilitas laporan Sprint 2."""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = Path(__file__).parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main() -> None:
    hasil = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)

        context = browser.new_context(viewport={"width": 1366, "height": 768})
        page = context.new_page()
        errors = []
        page.on("console", lambda msg: errors.append(f"console:{msg.type}:{msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda exc: errors.append(f"pageerror:{exc}"))

        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.fill("#email", "dosen@gmail.com")
        page.fill("#password", "password123")
        page.click("button[type=submit]")
        page.wait_for_url("**/dosen/dashboard**", timeout=60000)
        page.wait_for_load_state("networkidle")
        hasil.append(("desktop login", page.url, page.title()))

        page.goto(f"{BASE}/dosen/dashboard?tab=ews&status_ews=semua", wait_until="networkidle")
        baris = page.locator("tr").count()
        export_pdf = page.get_by_text("Export PDF").count()
        export_csv = page.get_by_text("Export CSV").count()
        hasil.append(("desktop ews", f"tr={baris}", f"pdf={export_pdf}", f"csv={export_csv}"))
        page.screenshot(path=str(OUT / "browser-desktop-ews.png"), full_page=False)

        overflow = page.evaluate(
            "() => ({scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth})"
        )
        hasil.append(("desktop overflow", overflow))

        state = context.storage_state()

        # Konteks mobile memakai sesi login yang sama.
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            storage_state=state,
        )
        mpage = mobile.new_page()
        merrors = []
        mpage.on("console", lambda msg: merrors.append(f"console:{msg.type}:{msg.text}") if msg.type == "error" else None)
        mpage.on("pageerror", lambda exc: merrors.append(f"pageerror:{exc}"))
        mpage.goto(f"{BASE}/dosen/dashboard?tab=ews&status_ews=semua", wait_until="networkidle")
        m_overflow = mpage.evaluate(
            "() => ({scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth})"
        )
        toggle = mpage.locator("button[aria-label='Buka atau tutup menu']").count()
        hasil.append(("mobile ews", mpage.title(), f"toggle={toggle}", m_overflow))
        mpage.screenshot(path=str(OUT / "browser-mobile-ews.png"), full_page=False)

        # Sidebar mobile harus bisa dibuka dan menutup kembali.
        mpage.locator("button[aria-label='Buka atau tutup menu']").first.click()
        mpage.wait_for_timeout(400)
        sidebar_visible = mpage.locator("#sidebar").is_visible()
        hasil.append(("mobile sidebar", sidebar_visible))
        mpage.screenshot(path=str(OUT / "browser-mobile-sidebar.png"), full_page=False)

        hasil.append(("console errors desktop", errors))
        hasil.append(("console errors mobile", merrors))

        browser.close()

    for item in hasil:
        print(item)


if __name__ == "__main__":
    main()
