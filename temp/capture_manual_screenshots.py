# -*- coding: utf-8 -*-
"""Menyiapkan DB SQLite sementara berisi data log nyata, menyalakan
layanan Analytics + Laravel sementara, lalu mengambil screenshot setiap
halaman dan isi sidebar Admin, Dosen, serta Kaprodi dengan Playwright.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LARAVEL = ROOT / "laravel"
ANALYTICS = ROOT / "analytics"
SQLITE_DB = ROOT / "temp" / "manual-book.sqlite"
OUT = ROOT / "docs" / "manual-book-screenshots"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "temp" / "playwright"))
from playwright.sync_api import sync_playwright  # noqa: E402

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ANALYTICS_PY = str(ANALYTICS / ".venv" / "Scripts" / "python.exe")
PORT_LARAVEL = 8099
PORT_ANALYTICS = 8001
BASE_URL = f"http://127.0.0.1:{PORT_LARAVEL}"


def laravel_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "APP_ENV": "local",
        "APP_DEBUG": "false",
        "DB_CONNECTION": "sqlite",
        "DB_DATABASE": str(SQLITE_DB),
        "ANALYTICS_SERVICE_URL": f"http://127.0.0.1:{PORT_ANALYTICS}",
        "SESSION_DRIVER": "file",
        "CACHE_STORE": "file",
    })
    return env


def setup_database(env: dict[str, str]) -> None:
    if SQLITE_DB.exists():
        SQLITE_DB.unlink()
    SQLITE_DB.touch()

    print("1/4 Migrasi SQLite sementara...")
    subprocess.run(
        ["php", "artisan", "migrate", "--force"],
        cwd=LARAVEL,
        env=env,
        check=True,
    )

    print("2/4 Mengisi akun, threshold, dan mengimpor log nyata...")
    php_seed = r"""
<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

use App\Models\EwsThreshold;
use App\Models\EwsTindakLanjut;
use App\Models\Fakultas;
use App\Models\Prodi;
use App\Models\User;
use App\Services\LogCsvImporter;
use App\Services\SinkronisasiLogImport;
use Illuminate\Support\Facades\Hash;

$fak = Fakultas::firstOrCreate(['kode' => 'FIK'], ['nama' => 'Fakultas Ilmu Komputer']);
$prodi = Prodi::firstOrCreate(['kode' => 'TI'], ['nama' => 'Teknik Informatika', 'fakultas_id' => $fak->id]);

$admin = User::create([
    'nama' => 'Administrator',
    'email' => 'admin@gmail.com',
    'password' => Hash::make('password123'),
    'role' => 'admin',
    'is_active' => true,
]);

$dosen = User::create([
    'nama' => 'Agus Fatulloh, M.T',
    'email' => 'dosen@gmail.com',
    'nomor_induk' => '197901132021211003',
    'password' => Hash::make('password123'),
    'role' => 'dosen',
    'prodi_id' => $prodi->id,
    'is_active' => true,
]);

$kaprodi = User::create([
    'nama' => 'Yeni Rokhayati',
    'email' => 'kaprodi@gmail.com',
    'nomor_induk' => '198602192014042001',
    'password' => Hash::make('password123'),
    'role' => 'kaprodi',
    'prodi_id' => $prodi->id,
    'is_active' => true,
]);

EwsThreshold::updateOrCreate(['role' => 'dosen'], ['perhatian' => 0.400, 'at_risk' => 0.650, 'updated_by' => $admin->id]);
EwsThreshold::updateOrCreate(['role' => 'kaprodi'], ['perhatian' => 0.400, 'at_risk' => 0.650, 'updated_by' => $admin->id]);

$importer = app(LogCsvImporter::class);
$sinkron = app(SinkronisasiLogImport::class);

$files = [
    ['sample-data/datalog-matakuliah-jaringankomputer.csv', 'datalog-matakuliah-jaringankomputer.csv', '2025/2026', '4'],
    ['sample-data/logdata-matakuliah-Prototipe.csv', 'logdata-matakuliah-Prototipe.csv', '2025/2026', '4'],
];

foreach ($files as [$rel, $nama, $ta, $sem]) {
    $full = base_path($rel);
    if (! is_file($full)) {
        continue;
    }
    $batch = $importer->import($full, $admin, 'csv', $nama, $ta, $sem);
    $res = $sinkron->sinkronkanBatch($batch);
    echo "Imported {$nama}: status={$batch->status}, rows={$batch->jumlah_berhasil}, sync=" . json_encode($res) . "\n";
}

// Tambah contoh tindak lanjut agar tab Tindak Lanjut Dosen berisi data realistis
$sampleNims = App\Models\Enrollment::query()->limit(3)->pluck('nim')->all();
foreach ($sampleNims as $i => $nim) {
    EwsTindakLanjut::updateOrCreate(
        ['dosen_id' => $dosen->id, 'nim' => $nim],
        [
            'kode_mata_kuliah' => 'IF209',
            'status' => $i < 2 ? 'dihubungi' : 'belum',
            'catatan' => $i < 2 ? 'Sudah dihubungi melalui grup kelas dan dijadwalkan pendampingan.' : null,
            'ditindaklanjuti_at' => $i < 2 ? now()->subHours($i + 1) : null,
        ]
    );
}
echo "Seed & import selesai.\n";
"""
    subprocess.run(
        ["php", "-r", php_seed.strip().removeprefix("<?php").strip()],
        cwd=LARAVEL,
        env=env,
        check=True,
    )


def wait_http(url: str, timeout_s: int = 30) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status < 500:
                    return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError(f"Server tidak merespons: {url}")


def login(page, email: str, password: str = "password123") -> None:
    page.goto(f"{BASE_URL}/login", wait_until="networkidle")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle", timeout=60000)
    page.wait_for_timeout(1200)


def click_sidebar(page, target_id: str, wait_ms: int = 900) -> None:
    page.click(f'#sidebar button[data-target="{target_id}"]')
    page.wait_for_timeout(wait_ms)


def shot(page, filename: str, wait_ms: int = 700, clip: dict | None = None) -> None:
    page.wait_for_timeout(wait_ms)
    page.screenshot(path=str(OUT / filename), full_page=False, clip=clip)
    print(f"OK screenshot: {filename} ({page.url})")


def capture_all() -> None:
    print("3/4 Menyalakan server Analytics dan Laravel sementara...")
    env = laravel_env()
    p_ana = subprocess.Popen(
        [ANALYTICS_PY, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT_ANALYTICS)],
        cwd=ANALYTICS,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    p_lar = subprocess.Popen(
        ["php", "artisan", "serve", "--host=127.0.0.1", f"--port={PORT_LARAVEL}"],
        cwd=LARAVEL,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        wait_http(f"http://127.0.0.1:{PORT_ANALYTICS}/health", 30)
        wait_http(f"{BASE_URL}/login", 30)
        print("4/4 Mengambil screenshot Playwright untuk semua role & menu sidebar...")

        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROME, headless=True)

            # --- 1. LOGIN & LOGOUT ---
            ctx_admin = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
            page = ctx_admin.new_page()
            page.goto(f"{BASE_URL}/login", wait_until="networkidle")
            shot(page, "01-login.png", 900)

            # --- 2. ADMIN (5 menu sidebar + Riwayat Import + header Logout) ---
            login(page, "admin@gmail.com")
            shot(page, "03-admin-dashboard.png", 1400)

            # Logout highlight view: sorot area tombol Keluar di pojok kanan atas
            page.evaluate("""() => {
                const btn = document.querySelector('form[action*="logout"] button') ||
                    Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Keluar'));
                if (btn) {
                    btn.style.outline = '3px solid #EBA83A';
                    btn.style.outlineOffset = '3px';
                    btn.style.borderRadius = '8px';
                }
            }""")
            shot(page, "02-logout.png", 400, clip={"x": 0, "y": 0, "width": 1440, "height": 340})
            page.evaluate("""() => {
                const btn = document.querySelector('form[action*="logout"] button') ||
                    Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Keluar'));
                if (btn) { btn.style.outline = ''; btn.style.outlineOffset = ''; }
            }""")

            click_sidebar(page, "uploadlog", 900)
            shot(page, "04-admin-uploadlog.png", 600)

            page.goto(f"{BASE_URL}/admin/log-import", wait_until="networkidle")
            shot(page, "05-admin-riwayat-import.png", 800)

            page.goto(f"{BASE_URL}/admin/akun", wait_until="networkidle")
            shot(page, "06-admin-kelola-akun.png", 900)

            page.goto(f"{BASE_URL}/admin/penugasan", wait_until="networkidle")
            shot(page, "07-admin-penugasan.png", 900)

            page.goto(f"{BASE_URL}/admin/ambang-ews", wait_until="networkidle")
            shot(page, "08-admin-ambang-ews.png", 800)

            # --- 3. DOSEN (6 menu sidebar) ---
            ctx_dosen = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
            p_dosen = ctx_dosen.new_page()
            login(p_dosen, "dosen@gmail.com")
            p_dosen.goto(f"{BASE_URL}/dosen/dashboard?tab=dashboard", wait_until="networkidle")
            shot(p_dosen, "09-dosen-dashboard.png", 2000)

            click_sidebar(p_dosen, "pengumpulan-tugas", 1000)
            shot(p_dosen, "10-dosen-pengumpulan-tugas.png", 800)

            click_sidebar(p_dosen, "keaktifan", 1000)
            shot(p_dosen, "11-dosen-keaktifan.png", 800)

            click_sidebar(p_dosen, "ews", 1000)
            shot(p_dosen, "12-dosen-ews.png", 800)

            click_sidebar(p_dosen, "tindak-lanjut", 1000)
            shot(p_dosen, "13-dosen-tindak-lanjut.png", 800)

            click_sidebar(p_dosen, "settings", 900)
            shot(p_dosen, "14-dosen-pengaturan.png", 700)

            # --- 4. KAPRODI (7 menu sidebar) ---
            ctx_kap = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
            p_kap = ctx_kap.new_page()
            login(p_kap, "kaprodi@gmail.com")
            p_kap.goto(f"{BASE_URL}/kaprodi/dashboard?tab=dashboard", wait_until="networkidle")
            shot(p_kap, "15-kaprodi-dashboard.png", 2000)

            click_sidebar(p_kap, "mahasiswa", 1000)
            shot(p_kap, "16-kaprodi-mahasiswa.png", 800)

            click_sidebar(p_kap, "dosen", 1000)
            shot(p_kap, "17-kaprodi-dosen.png", 800)

            click_sidebar(p_kap, "mata-kuliah", 1000)
            shot(p_kap, "18-kaprodi-mata-kuliah.png", 800)

            click_sidebar(p_kap, "pemantauan-unggahan", 1000)
            # Jika ada dropdown mata kuliah pada Pemantauan Unggahan, pilih MK pertama dan tampilkan data
            has_mk_select = p_kap.locator('#content-pemantauan-unggahan select').count()
            if has_mk_select > 0:
                opts = p_kap.locator('#content-pemantauan-unggahan select option').all()
                for opt in opts:
                    val = opt.get_attribute("value") or ""
                    if val.strip():
                        p_kap.locator('#content-pemantauan-unggahan select').first.select_option(val)
                        btn = p_kap.locator('#content-pemantauan-unggahan button[type="submit"]')
                        if btn.count() > 0:
                            btn.first.click()
                            p_kap.wait_for_load_state("networkidle")
                            click_sidebar(p_kap, "pemantauan-unggahan", 900)
                        break
            shot(p_kap, "19-kaprodi-pemantauan-unggahan.png", 800)

            click_sidebar(p_kap, "laporan", 900)
            shot(p_kap, "20-kaprodi-laporan.png", 700)

            click_sidebar(p_kap, "settings", 900)
            shot(p_kap, "21-kaprodi-pengaturan.png", 700)

            browser.close()
    finally:
        p_lar.terminate()
        p_ana.terminate()
        for proc in (p_lar, p_ana):
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        if SQLITE_DB.exists():
            try:
                SQLITE_DB.unlink()
            except Exception:
                pass


if __name__ == "__main__":
    setup_database(laravel_env())
    capture_all()
    print("Semua screenshot selesai diambil di:", OUT)
