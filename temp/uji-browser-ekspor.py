"""Verifikasi unduhan CSV/PDF dan form tindak lanjut di browser nyata."""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        context = browser.new_context(viewport={"width": 1366, "height": 768}, accept_downloads=True)
        page = context.new_page()

        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.fill("#email", "dosen@gmail.com")
        page.fill("#password", "password123")
        page.click("button[type=submit]")
        page.wait_for_url("**/dosen/dashboard**", timeout=60000)
        page.goto(f"{BASE}/dosen/dashboard?tab=ews&status_ews=semua", wait_until="networkidle")

        for label in ("Export CSV", "Export PDF"):
            with page.expect_download(timeout=120000) as info:
                page.get_by_text(label, exact=True).first.click()
            download = info.value
            path = download.path()
            size = Path(path).stat().st_size if path else 0
            print(label, "->", download.suggested_filename, size, "byte")

        # Form tindak lanjut harus dapat dibuka dari baris EWS.
        tombol = page.get_by_text("Tindak lanjut", exact=False)
        print("tombol tindak lanjut:", tombol.count())
        if tombol.count():
            tombol.first.click()
            page.wait_for_timeout(400)
            print("field catatan:", page.locator("textarea[name=catatan]").count())
            print("pilihan status:", page.locator("select[name=status]").count())

        browser.close()


if __name__ == "__main__":
    main()
