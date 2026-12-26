<div align="center">

# Smart Learning Analytics

### Dari log aktivitas LMS menjadi insight pembelajaran yang dapat ditindaklanjuti.

Platform analitik pembelajaran dengan portal Laravel dan layanan komputasi Python
untuk membantu dosen dan kepala program studi memahami aktivitas, keterlibatan,
serta risiko mahasiswa.

<p>
  <img alt="PHP 8.3+" src="https://img.shields.io/badge/PHP-8.3%2B-777BB4?logo=php&logoColor=white">
  <img alt="Laravel 13" src="https://img.shields.io/badge/Laravel-13-FF2D20?logo=laravel&logoColor=white">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white">
</p>

</div>

## Daftar isi

- [Tentang proyek](#tentang-proyek)
- [Fitur utama](#fitur-utama)
- [Arsitektur](#arsitektur)
- [Teknologi](#teknologi)
- [Menjalankan secara lokal](#menjalankan-secara-lokal)
- [API analytics](#api-analytics)
- [Pengujian](#pengujian)
- [Struktur repository](#struktur-repository)
- [Dokumentasi](#dokumentasi)
- [Pemecahan masalah](#pemecahan-masalah)

## Tentang proyek

**Smart Learning Analytics** mengolah log aktivitas LMS yang diimpor menjadi
ringkasan analitik untuk mendukung pemantauan pembelajaran. Sistem ini
menggabungkan portal web untuk pengelolaan data dan dashboard dengan layanan
analitik khusus untuk perhitungan engagement, pengelompokan, dan skor risiko.

Mahasiswa tidak perlu memiliki akun aplikasi. Identitas analitik menggunakan NIM
dan relasi kelas yang tersedia di data akademik.

## Fitur utama

| Pengguna | Fitur |
|---|---|
| **Admin** | Mengelola akun dan data master, mengimpor log LMS, serta mengatur ambang EWS. |
| **Dosen** | Memantau aktivitas dan engagement mahasiswa pada kelas yang diampu, melihat ringkasan risiko, dan menindaklanjuti mahasiswa. |
| **Kaprodi** | Melihat ringkasan prodi, aktivitas dosen, performa kelas, dan pemantauan unggahan. |

### Pemantauan unggahan

Tab **Pemantauan Unggahan** membantu Kaprodi meninjau aktivitas pembuatan tugas
dan materi dari log yang diimpor. Pilih mata kuliah untuk menampilkan data terkait,
kemudian atur tanggal pertemuan pertama tiap kelas untuk membentuk ringkasan
mingguan. Jendela target unggah dihitung dari sehari sebelum pertemuan sampai
hari pertemuan.

> **Catatan atribusi:** hubungan dosen-kelas pada pemantauan ini diinferensikan
> dari konteks log yang dikenali. Hasilnya merupakan alat bantu pemantauan,
> bukan perubahan atau pengganti data pengampu resmi.

## Arsitektur

```mermaid
flowchart LR
    LMS["Log aktivitas LMS"] -->|"Impor"| WEB["Portal Laravel"]
    WEB <--> DB[("Database aplikasi")]
    WEB -->|"Agregat mahasiswa / kelas / periode"| API["Layanan Analytics · FastAPI"]
    API -->|"Engagement · klaster · skor risiko"| WEB
    WEB --> DASH["Dashboard Admin, Dosen, Kaprodi"]
```

Laravel menjadi pemilik data, aturan bisnis, dan jejak audit. Layanan analytics
menerima agregat melalui HTTP dan mengembalikan hasil perhitungan; layanan
tersebut tidak terhubung langsung ke database aplikasi.

## Teknologi

| Bagian | Teknologi |
|---|---|
| Portal web | PHP 8.3+, Laravel 13, Blade, Vite, Tailwind CSS |
| Layanan analitik | Python 3.11+, FastAPI, Pydantic |
| Komputasi | pandas, NumPy, scikit-learn |
| Database lokal bawaan | SQLite |
| Pengujian | PHPUnit, pytest |

## Menjalankan secara lokal

### Prasyarat

- PHP **8.3 atau lebih baru** dan Composer
- Node.js dan npm
- Python **3.11 atau lebih baru**
- Git

Contoh berikut menggunakan PowerShell di Windows. Siapkan kedua aplikasi dari
root repository.

### 1. Siapkan portal Laravel

Skrip setup Composer memasang dependensi, menyiapkan `.env`, membuat application
key, menjalankan migrasi, memasang dependensi frontend, dan membangun aset:

```powershell
Set-Location laravel
composer setup
```

Konfigurasi lokal bawaan memakai SQLite. Untuk menjalankan portal, buka terminal
pertama:

```powershell
Set-Location laravel
php artisan serve --host=127.0.0.1 --port=8000
```

Portal tersedia di <http://127.0.0.1:8000>.

### 2. Siapkan layanan analytics

Buka terminal kedua dari root repository:

```powershell
Set-Location analytics
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host=127.0.0.1 --port=8001
```

Di Linux atau macOS, gunakan executable di `.venv/bin`:

```sh
cd analytics
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Dokumentasi interaktif API tersedia di <http://127.0.0.1:8001/docs>.

### 3. Verifikasi koneksi

Dengan kedua layanan berjalan, buka terminal ketiga:

```powershell
Set-Location laravel
php artisan analytics:ping
```

Perintah akan melaporkan layanan hidup jika portal berhasil menghubungi
analytics. URL dan timeout dapat diubah melalui `ANALYTICS_SERVICE_URL` dan
`ANALYTICS_SERVICE_TIMEOUT` di `laravel/.env`.

## API analytics

| Metode | Endpoint | Kegunaan |
|---|---|---|
| `GET` | `/health` | Memeriksa kesiapan layanan dan versi API. |
| `POST` | `/analyze` | Menghitung analitik untuk satu batch data mahasiswa. |

`POST /analyze` menerima agregat satu baris per mahasiswa-kelas-periode. Kontrak
request dan response lengkap dapat dilihat pada dokumentasi OpenAPI di
`/docs`. Secara default, satu request dibatasi hingga **20.000 mahasiswa**;
ubah batas tersebut melalui `ANALYTICS_MAX_STUDENTS`.

Layanan memvalidasi bentuk payload dan menolak field yang tidak dikenal. Jika
jumlah data melampaui batas, layanan mengembalikan HTTP `413`; kesalahan validasi
request menghasilkan HTTP `422`.

## Pengujian

Jalankan pengujian tiap aplikasi dari direktori masing-masing:

```powershell
# Portal Laravel
Set-Location laravel
php artisan test

# Layanan analytics (gunakan terminal baru dari root repository)
Set-Location analytics
.\.venv\Scripts\python.exe -m pytest tests -q
```

## Struktur repository

```text
smart-learning-analytic/
├── analytics/              Layanan komputasi FastAPI
│   ├── app/services/       Engagement, clustering, dan risk
│   └── tests/              Pengujian layanan analytics
├── docs/                   Dokumen kebutuhan dan rancangan
├── laravel/                Portal, dashboard, impor, serta EWS
│   ├── app/                Controller, model, dan service aplikasi
│   ├── database/           Migration, factory, dan seeder
│   ├── resources/views/    Antarmuka Blade
│   └── tests/              Pengujian PHPUnit
└── README.md
```

## Dokumentasi

- [Kebutuhan fungsional](docs/kebutuhan-fungsional.md)
- [Desain basis data](docs/desain-basis-data.md)
- [Laporan Sprint 2](docs/laporan-sprint2-edutrack.md)

## Pemecahan masalah

<details>
<summary><strong>Laravel tidak dapat terhubung ke analytics</strong></summary>

Pastikan layanan FastAPI berjalan pada port `8001`, lalu periksa nilai
`ANALYTICS_SERVICE_URL` di `laravel/.env`. Uji layanan langsung melalui
<http://127.0.0.1:8001/health>, kemudian jalankan ulang `php artisan analytics:ping`.

</details>

<details>
<summary><strong>Migrasi gagal saat memakai SQLite</strong></summary>

Pastikan ekstensi SQLite PHP aktif dan direktori database Laravel dapat ditulis.
Jika menggunakan database lain, sesuaikan variabel `DB_CONNECTION`, `DB_HOST`,
`DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, dan `DB_PASSWORD` di `laravel/.env`,
lalu jalankan `php artisan migrate`.

</details>

---

<div align="center">
  <sub>Smart Learning Analytics · Analitik pembelajaran untuk keputusan yang lebih terarah.</sub>
</div>
