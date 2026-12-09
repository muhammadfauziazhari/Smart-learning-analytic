# -*- coding: utf-8 -*-
"""Membuat laporan Output Minggu ke-9 (Sprint 2) EduTrack dalam format DOCX dan Markdown."""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x0B, 0x1B, 0x3D)
ROYAL = RGBColor(0x0F, 0x3C, 0x8A)
AMBER = RGBColor(0xB4, 0x53, 0x09)
GREEN = RGBColor(0x04, 0x78, 0x57)
RED = RGBColor(0xBE, 0x12, 0x3C)
GRAY = RGBColor(0x47, 0x55, 0x69)
LIGHT_GRAY = RGBColor(0x64, 0x74, 0x8B)

OUT_DOCX = Path(r"C:\laragon\www\smart-learning-analytic\docs\laporan-sprint2-edutrack.docx")
OUT_MD = Path(r"C:\laragon\www\smart-learning-analytic\docs\laporan-sprint2-edutrack.md")


def r(text):
    return text.strip()


BLOCKS = [
    ("title", "LAPORAN OUTPUT MINGGU KE-9"),
    ("subtitle", "IF314 Proyek Inovasi Agile"),
    ("title_main", "Penuntasan Fitur Sprint 2, Eksekusi Matriks Pengujian, dan Evaluasi Sprint pada Smart Learning Analytics EduTrack"),
    ("meta", "Tim PBL Smart Learning Analytics (EduTrack)"),
    ("meta", "Muhammad Fauzia Azhari"),
    ("meta", "Program Studi D3 Informatika"),
    ("meta", "Politeknik Negeri Batam · Kelas IF3D-PAGI"),
    ("meta", "Batam, Desember 2026"),

    ("h1", "Abstrak"),
    ("p", "Dokumen ini melaporkan luaran Minggu ke-9 (Sprint 2) pada proyek PBL Smart Learning Analytics yang mengembangkan EduTrack, aplikasi analitik pembelajaran berbasis log LMS. Pekan ini difokuskan pada tiga hal: (1) penuntasan dan integrasi fitur Sprint 2, termasuk tindak lanjut masukan Asesmen Tengah Semester (ATS), melalui Pull Request dan peer code review; (2) eksekusi matriks pengujian penerimaan serta pengujian khusus bidang proyek, yaitu kompatibilitas web dan evaluasi model klasterisasi; dan (3) retrospektif Sprint 2 dengan format Stop–Start–Continue. Tiga luaran yang dihasilkan adalah kandidat rilis v1.0.0, matriks pengujian terisi yang siap ditempatkan pada Subbab 4.2 laporan tugas akhir, serta notulen retrospektif beserta action items untuk Sprint 3. Seluruh pengujian mengacu pada acceptance criteria tiap user story dan Definition of Done yang disepakati tim."),
    ("keywords", "Scrum; Sprint 2; Pull Request; acceptance testing; Definition of Done; retrospektif; smart learning analytics; early warning system"),

    ("h1", "Abstract"),
    ("p", "This report documents the Week 9 (Sprint 2) deliverables of a project-based learning team building EduTrack, a learning analytics application that turns LMS activity logs into engagement, clustering, risk, and early warning information. The week focused on three things: (1) completing and integrating Sprint 2 features, including follow-up on mid-semester assessment feedback, through pull requests and peer code review; (2) executing an acceptance-test matrix and field-specific tests, namely web compatibility and clustering-model evaluation; and (3) a Stop–Start–Continue retrospective. The deliverables are release candidate v1.0.0, a completed test matrix ready for Subsection 4.2 of the final report, and retrospective minutes with action items for Sprint 3. All tests refer to each user story's acceptance criteria and the team's Definition of Done."),
    ("keywords", "Scrum; Sprint 2; acceptance testing; learning analytics; early warning system; retrospective"),
    ("pagebreak",),

    ("h1", "1 Pendahuluan"),
    ("h2", "1.1 Latar Belakang"),
    ("p", "Pembelajaran daring di Politeknik Negeri Batam meninggalkan jejak aktivitas yang besar di LMS Moodle. Setiap interaksi mahasiswa, mulai dari membuka course, mengakses materi, mengumpulkan tugas, sampai mengikuti forum, tercatat sebagai baris log. Namun, log tersebut umumnya hanya dipakai untuk keperluan audit teknis dan belum diolah menjadi informasi yang membantu Dosen serta Kaprodi mengambil keputusan. Akibatnya, mahasiswa yang berisiko tertinggal baru diketahui pada akhir semester, ketika kesempatan untuk melakukan intervensi sudah sempit."),
    ("p", "EduTrack dikembangkan untuk menjawab persoalan tersebut. Aplikasi ini mengubah log LMS menjadi empat lapis informasi: engagement rate empat komponen, klaster pola belajar, skor risiko, dan status Early Warning System (EWS). Laravel dipakai sebagai lapisan aplikasi dan basis data, sedangkan layanan FastAPI di Python menangani perhitungan analitik. Pemisahan ini menjaga aturan bisnis dan akses data tetap berada di Laravel, sementara model analitik dapat diuji dan diganti secara terpisah."),
    ("p", "Tim bekerja dengan kerangka Agile (Scrum) dalam pendekatan CDIO. Sprint 0 (Minggu 1–3) menghasilkan logbook dan product backlog berbentuk user story lengkap dengan acceptance criteria. Sprint 1 (Minggu 4–7) menghasilkan mockup dan fitur inti: autentikasi, otorisasi per peran, pengelolaan akun, impor log, serta dashboard awal. Pada presentasi Asesmen Tengah Semester (ATS), penguji memberi masukan mengenai kejelasan masalah dan nilai solusi, kelengkapan fitur dan kualitas antarmuka, serta arsitektur sistem. Masukan tersebut diubah menjadi kartu backlog baru atau perbaikan acceptance criteria yang dikerjakan pada Sprint 2 (Minggu 8–10). Minggu ke-9 adalah pekan penuntasan: fitur Sprint 2 diintegrasikan, diuji secara formal, dan ditinjau melalui retrospektif sebelum Sprint 3 yang berfokus pada stabilisasi dan rilis."),

    ("h2", "1.2 Tujuan dan Luaran"),
    ("p", "Laporan ini disusun untuk memenuhi tiga luaran wajib Minggu ke-9, masing-masing dipetakan ke capaian pembelajaran mata kuliah (CLO) pekan ini."),
    ("numbers", [
        "Rilis Produk v1.0.0 (CLO-4 dan CLO-5): fitur inti dan fitur perluasan Sprint 2 yang telah memenuhi Definition of Done berfungsi stabil dan terintegrasi dalam satu alur aplikasi, melalui Pull Request dan peer code review yang bersih.",
        "Matriks Pengujian Terisi (CLO-6): dokumentasi hasil uji penerimaan dan uji khusus bidang yang siap dilampirkan pada Subbab 4.2 laporan tugas akhir.",
        "Notulen Retrospektif Sprint 2 (CLO-10): catatan evaluasi tim dan daftar action items perbaikan menuju Sprint 3, terutama penguatan kualitas dan deployment.",
    ]),

    ("h1", "2 Metode"),
    ("h2", "2.1 Kerangka Kerja, Peran, dan Teknologi"),
    ("p", "Tim bekerja dengan siklus sprint mengikuti jadwal perkuliahan. Scrum Master mengatur ritme standup, papan Siap PBL, dan logbook; Product Owner menjaga prioritas backlog dan acceptance criteria. Seluruh anggota berperan sebagai pengembang, sehingga pekerjaan frontend, backend, dan layanan analitik dibagi berdasarkan kartu, bukan berdasarkan silo peran."),
    ("p", "Tabel 1 merangkum teknologi dan versi yang benar-benar dipakai pada lingkungan uji. Versi dicatat agar hasil pengujian dapat direproduksi."),
    ("caption", "Tabel 1.", "Teknologi dan versi yang dipakai pada lingkungan uji Sprint 2"),
    ("table", ["Komponen", "Teknologi", "Versi terukur"], [
        ["Bahasa dan framework aplikasi", "PHP, Laravel", "PHP 8.5.8; Laravel 13.35.0"],
        ["Basis data", "MySQL", "8.4.3"],
        ["Antarmuka", "Blade, Tailwind CSS, Vite", "Tailwind 4.3.3; Vite 8"],
        ["Layanan analitik", "Python, FastAPI, Uvicorn", "Python 3.14.3; FastAPI 0.143.2; Uvicorn 0.54"],
        ["Model dan komputasi", "scikit-learn, NumPy, pandas", "scikit-learn 1.9.1; NumPy 2.5.3; pandas 3.0.6"],
        ["Berkas dan laporan", "OpenSpout, DomPDF", "OpenSpout 4.32; DomPDF 3.1.2"],
        ["Pengujian", "PHPUnit, pytest", "PHPUnit 12.5.39; pytest 9.1.1"],
        ["Lingkungan", "Windows, Laragon, Chrome", "Windows 11; Chrome desktop dan mobile"],
    ], [4.2, 6.3, 5.5], 8),
    ("note", "Lingkungan uji berjalan di Windows 11 dengan Laragon. PHP 8.5.8 dipakai dengan ekstensi zip aktif saat pengujian XLSX; MySQL 8.4.3 dan layanan analytics pada 127.0.0.1:8001 harus hidup untuk pengujian end-to-end."),

    ("h2", "2.2 Alur Integrasi Kode"),
    ("p", "Setiap kartu backlog dikerjakan pada feature branch tersendiri. Setelah selesai, pengembang membuat Pull Request ke branch integrasi. Peer code review dilakukan oleh anggota lain dengan daftar periksa berikut."),
    ("numbers", [
        "Perubahan sesuai dengan acceptance criteria kartu yang dikerjakan.",
        "Tidak ada konflik penggabungan; konflik diselesaikan sebelum merge dan aplikasi tetap dapat dijalankan.",
        "Penamaan, struktur berkas, dan komentar kode konsisten; tidak ada kredensial atau berkas sementara yang ikut ter-commit.",
        "Uji lokal pada fitur terkait lulus sebelum merge: php artisan test untuk sisi Laravel dan pytest untuk layanan analytics.",
        "Tidak ada berkas data mentah berukuran besar atau artefak temp/ yang masuk repositori.",
    ]),
    ("p", "Setelah seluruh Pull Request Sprint 2 digabungkan, branch integrasi diuji menyeluruh. Kandidat rilis diberi label v1.0.0; tag Git baru dibuat setelah approval, karena repositori belum memiliki tag rilis pada saat laporan ini disusun."),

    ("h2", "2.3 Strategi Pengujian"),
    ("p", "Pengujian terdiri dari dua lapis. Lapis pertama adalah acceptance testing fungsional: setiap kasus uji diturunkan dari acceptance criteria kartu dan dicatat statusnya sebagai Lulus atau Gagal beserta hasil aktual. Lapis kedua adalah pengujian khusus bidang proyek, yaitu uji kompatibilitas dan keamanan dasar aplikasi web serta evaluasi model klasterisasi."),
    ("p", "Model yang dipakai bersifat unsupervised (K-Means), sehingga evaluasi tidak memakai accuracy, precision, atau recall berlabel. Metrik yang relevan adalah Silhouette Score, Davies–Bouldin Index, Calinski–Harabasz Index, latensi komputasi, dan perilaku fallback saat data tidak cukup. Setiap bug yang ditemukan dicatat pada log perbaikan, diperbaiki, lalu diuji ulang. Tingkat kelulusan dihitung sebagai jumlah kasus Lulus dibagi total kasus uji dikali 100%."),

    ("h2", "2.4 Definition of Done"),
    ("numbers", [
        "Acceptance criteria kartu terpenuhi dan kasus uji terkait berstatus Lulus.",
        "Pull Request telah ditinjau, digabungkan tanpa konflik, dan branch integrasi dapat dijalankan.",
        "Tidak ada bug berkeparahan tinggi yang masih terbuka.",
        "Kartu dipindahkan ke kolom selesai pada papan Siap PBL dan logbook diperbarui.",
    ]),
    ("note", "Kartu yang baru memenuhi sebagian acceptance criteria tetap berada di kolom In Progress, walaupun kode utamanya sudah ada. Contohnya konfigurasi threshold EWS, notifikasi otomatis, dan ekspor untuk Kaprodi."),

    ("h1", "3 Hasil Penuntasan dan Integrasi Fitur Sprint 2"),
    ("h2", "3.1 Tindak Lanjut Masukan ATS"),
    ("p", "Tabel 2 memetakan masukan penguji ATS ke tindak lanjut yang dikerjakan pada Sprint 2 beserta statusnya."),
    ("caption", "Tabel 2.", "Pemetaan masukan ATS ke tindak lanjut Sprint 2"),
    ("table", ["Masukan penguji", "Tindak lanjut", "Kartu/modul", "Status"], [
        ["Kejelasan masalah dan nilai solusi", "Merevisi narasi masalah dan menambahkan acceptance criteria terukur pada kartu US-01 s.d. US-12, khususnya ambang engagement, status EWS, dan bukti ekspor.", "US-01–US-12", "Selesai"],
        ["Kelengkapan fitur dan kualitas antarmuka", "Menuntaskan tab EWS, panel insight komponen, tindak lanjut per mahasiswa, ekspor CSV/PDF, serta menyatukan palet dan komponen antarmuka pada satu berkas token desain.", "US-08, US-10, US-11, US-12", "Sebagian"],
        ["Arsitektur sistem", "Memisahkan lapisan Laravel dan FastAPI, menetapkan kontrak REST v3.1, menyimpan hasil analitik di tabel hasil_analitik, dan menyediakan fallback saat layanan analytics mati.", "US-06", "Selesai"],
        ["Validasi dan keamanan data", "Menambahkan CSRF, validasi unggahan, otorisasi per peran dan cakupan, pembersihan kolom IP, serta penolakan header log yang tidak dikenal.", "US-01, US-04", "Selesai"],
        ["Kesiapan operasional dan demo", "Menyusun matriks pengujian, dokumentasi teknis ringkas, dan rencana deployment demo; deployment publik belum dikerjakan.", "Semua", "Sebagian"],
    ], [3.9, 7.6, 2.7, 1.8], 8),
    ("note", "Status mengikuti papan Siap PBL. Masukan ATS yang belum menjadi kartu ditambahkan sebagai kartu backlog baru."),

    ("h2", "3.2 Rilis Produk v1.0"),
    ("p", "Rilis v1.0.0 menggabungkan fitur dari kartu berstatus Done dan bagian kartu In Progress yang sudah memenuhi acceptance criteria utamanya. Bagian yang belum selesai tetap dicatat terbuka, bukan dianggap selesai. Identitas rilis disajikan pada Tabel 3 dan status kartu pada Tabel 4."),
    ("caption", "Tabel 3.", "Identitas rilis produk v1.0.0"),
    ("table", ["Atribut", "Keterangan"], [
        ["Versi", "v1.0.0 (kandidat rilis)"],
        ["Tautan Git repository", "https://github.com/muhammadfauziazhari/Smart-learning-analytic"],
        ["Branch rilis", "main"],
        ["Tanggal rilis", "04/12/2026"],
        ["Lingkungan uji", "Windows 11, PHP 8.5.8, MySQL 8.4.3, Chrome"],
        ["Status tag", "Belum di-tag; menunggu approval"],
        ["Uji otomatis", "292 test Laravel dan 52 test analytics lulus"],
        ["Uji browser", "Chrome headless 1366×768 dan 390×844; tanpa overflow horizontal atau error konsol"],
    ], [4.5, 11.5], 9),
    ("caption", "Tabel 4.", "Status kartu backlog pada papan Siap PBL"),
    ("table", ["ID", "Backlog", "Assignee", "SP", "Status", "% Complete"], [
        ["US-01", "Autentikasi dan otorisasi per peran", "Tim", "3", "Done", "100%"],
        ["US-02", "Manajemen akun dan penetapan akses", "Tim", "3", "Done", "100%"],
        ["US-03", "Data master akademik dan penugasan", "Tim", "5", "In Progress", "70%"],
        ["US-04", "Unggah, validasi, dan pembersihan log LMS", "Tim", "8", "Done", "100%"],
        ["US-05", "Perhitungan engagement empat komponen", "Tim", "5", "Done", "100%"],
        ["US-06", "Integrasi layanan analytics dan fallback", "Tim", "5", "Done", "100%"],
        ["US-07", "Klasterisasi dan profil pola belajar", "Tim", "5", "Done", "100%"],
        ["US-08", "Skor risiko dan status EWS", "Tim", "5", "In Progress", "75%"],
        ["US-09", "Dashboard Dosen dan Kaprodi", "Tim", "8", "Done", "100%"],
        ["US-10", "Filter, visualisasi, dan insight", "Tim", "5", "In Progress", "85%"],
        ["US-11", "Tindak lanjut EWS per mahasiswa", "Tim", "3", "In Progress", "60%"],
        ["US-12", "Ekspor laporan analitik", "Tim", "3", "In Progress", "70%"],
    ], [1.3, 6.2, 2.1, 1.1, 2.6, 2.7], 8, False, 18),
    ("note", "Tujuh dari dua belas kartu berstatus Done (37 dari 58 story point). Lima kartu In Progress menyumbang 21 story point; jika bobot progres dihitung, capaian setara 52,15 dari 58 story point atau 89,9%. Angka ini bukan klaim rilis penuh: empat kegagalan uji utama masih terbuka, yaitu FR-19 lengkap, threshold EWS, notifikasi otomatis, dan ekspor Kaprodi, ditambah penyelesaian UI data master pada US-03 yang belum masuk matriks pengujian."),

    ("h2", "3.3 Rekap Pull Request dan Peer Code Review"),
    ("p", "Tabel 5 merangkum aktivitas integrasi kode selama Sprint 2. Angka diambil dari riwayat merge pada repositori."),
    ("caption", "Tabel 5.", "Rekap Pull Request Sprint 2"),
    ("table", ["Indikator", "Nilai"], [
        ["Jumlah Pull Request digabung", "7 (#1, #2, #3, #5, #6, #7, #8)"],
        ["Pull Request terbuka", "0"],
        ["Konflik yang diselesaikan sebelum merge", "0"],
        ["Temuan review yang diperbaiki", "4 area: tema antarmuka, filter EWS, tindak lanjut, ekspor"],
        ["Uji lokal sebelum merge", "php artisan test dan smoke test halaman"],
        ["Tag rilis", "Belum dibuat"],
    ], [7.5, 8.5], 9),
    ("note", "Temuan review tidak selalu tercatat sebagai komentar terpisah di Git, sehingga yang dihitung adalah area perbaikan yang terlihat pada commit. Seluruh Pull Request yang digabung melewati uji lokal dan smoke test halaman terkait."),

    ("h1", "4 Matriks Pengujian"),
    ("h2", "4.1 Pengujian Penerimaan Fungsional"),
    ("p", "Tabel 6 merupakan isi Matriks Pengujian yang dilampirkan pada Subbab 4.2 laporan tugas akhir. Kolom Hasil Aktual dan Status diisi setelah kasus uji dijalankan pada branch integrasi."),
    ("caption", "Tabel 6.", "Matriks pengujian penerimaan berdasarkan acceptance criteria"),
    ("table", ["ID Uji", "Story", "Skenario uji", "Hasil diharapkan", "Hasil aktual", "Status"], [
        ["TC-01", "US-01", "Login dengan kredensial valid dan tidak valid; periksa redirect sesuai peran.", "Kredensial valid masuk ke dashboard sesuai peran; kredensial salah menghasilkan pesan error dan tidak membuat sesi.", "LoginTest lulus; smoke test login Dosen berhasil dan diarahkan ke /dosen/dashboard.", "Lulus"],
        ["TC-02", "US-01", "Dosen membuka kelas di luar cakupan; Kaprodi membuka dashboard; Admin membuka menu khusus.", "Akses di luar peran/cakupan ditolak; halaman yang sah tetap terbuka.", "AksesKelasTest, AksesMataKuliahTest, dan DashboardAccessTest lulus.", "Lulus"],
        ["TC-03", "US-02", "Admin membuat, mengubah, menonaktifkan, dan mereset password akun.", "Akun tersimpan; password awal tampil sekali; akun nonaktif tidak dapat login; reset password berfungsi.", "AkunTest lulus; pesan flash hanya muncul sekali setelah perbaikan duplikasi.", "Lulus"],
        ["TC-04", "US-04", "Admin mengunggah CSV, melihat pratinjau, dan mengirim file dengan header tidak dikenal.", "Pratinjau menampilkan header/baris/kolom; header tidak dikenal ditolak; baris invalid tidak disimpan.", "LogImportTest lulus; pratinjau dan validasi header berjalan.", "Lulus"],
        ["TC-05", "US-04", "Impor dua file log nyata dan impor ulang file yang sama.", "Baris valid tersimpan; duplikat dilewati; batch dan log error tercatat.", "Batch 1: 131.767 baris, 92.901 tersimpan, 38.866 duplikat. Batch 2: 52.491 baris, 38.287 tersimpan, 14.204 duplikat. Impor ulang: 131.767 duplikat, 0 tersimpan.", "Lulus"],
        ["TC-06", "US-04", "Admin mengunggah file XLSX valid dan file XLSX rusak.", "XLSX valid dikonversi dan diimpor; file rusak menghasilkan pesan error yang jelas.", "LogImportTest (28 test) lulus dengan ekstensi zip aktif; file rusak memberi notifikasi kegagalan.", "Lulus"],
        ["TC-07", "US-09", "Admin membuka dashboard dan melihat ringkasan serta riwayat import.", "Kartu ringkasan, daftar batch, dan tautan unduh tampil.", "AdminRingkasanTest lulus; halaman merender data batch dan ringkasan.", "Lulus"],
        ["TC-08", "US-09", "Dosen membuka dashboard lalu memfilter mata kuliah, jenis, asal kelas, kelas, pencarian, dan rentang tanggal.", "Statistik dan tabel mengikuti filter; nilai filter tidak sah diabaikan; cakupan akses tidak berubah.", "DosenDashboardTest (17 test, 88 asersi) dan StatistikKeaktifanTest (13 test, 49 asersi) lulus; filter tervalidasi.", "Lulus"],
        ["TC-09", "US-08", "Dosen membuka tab EWS, melihat kartu ringkasan, memfilter status, dan membuka detail indikator.", "Kartu At-Risk/Perhatian/Aman/Belum dihitung tampil; tabel prioritas dan panel detail dapat dibuka; status sementara ditandai.", "Smoke test HTTP 200; 106 baris prioritas tampil; panel detail per mahasiswa tersedia; banner status sementara tampil.", "Lulus"],
        ["TC-10", "US-11", "Dosen menandai mahasiswa sebagai sudah dihubungi, mengisi catatan, lalu menyimpan.", "Status dan catatan tersimpan; badge berubah; filter tetap setelah redirect.", "POST /dosen/ews/tindak-lanjut mengembalikan 200; status dihubungi dan catatan tersimpan; badge berubah.", "Lulus"],
        ["TC-11", "US-12", "Dosen mengekspor daftar EWS sesuai filter aktif ke CSV.", "File CSV terunduh dengan kolom lengkap dan baris sesuai filter.", "HTTP 200; text/csv; 29.315 byte; 247 baris termasuk header.", "Lulus"],
        ["TC-12", "US-12", "Dosen mengekspor daftar EWS sesuai filter aktif ke PDF.", "File PDF terunduh, A4 landscape, memuat header, ringkasan, dan tabel.", "HTTP 200; application/pdf; 1.633.727 byte; header %PDF; template A4 landscape.", "Lulus"],
        ["TC-13", "US-09", "Kaprodi membuka dashboard makro dan melihat rekap per kelas.", "Rekap prodi, sebaran aktivitas, dan tabel per mahasiswa tampil; angka konsisten dengan data tersimpan.", "KaprodiDashboardTest lulus; 20 kelas, 260 mahasiswa unik, dan 124 risiko tinggi terbaca dari 507 baris hasil analitik.", "Lulus"],
        ["TC-14", "US-06", "Layanan analytics dimatikan, lalu dashboard dibuka.", "Halaman tetap dirender; data tersimpan dipakai sebagai fallback; alasan dan status belum dihitung ditampilkan, bukan disamarkan sebagai aman.", "AnalyticsServiceTest lulus; halaman tetap tampil dan memberi pesan layanan tidak tersedia.", "Lulus"],
        ["TC-15", "US-10", "Dosen membuka insight komponen engagement pada detail EWS dan Keaktifan.", "Setiap baris menampilkan breakdown komponen; baris tanpa komponen diberi penjelasan.", "490 dari 507 baris (96,6%) memiliki komponen; 17 baris memakai fallback Perlu tinjauan manual.", "Sebagian"],
        ["TC-16", "US-08", "Admin atau Kaprodi mengubah ambang EWS melalui antarmuka, lalu status dihitung ulang.", "Ambang tersimpan di tabel; perubahan langsung memengaruhi status EWS tanpa mengedit config.", "Ambang masih ditulis di config/services.php; belum ada tabel dan halaman threshold.", "Gagal"],
        ["TC-17", "US-11", "Dosen mengirim notifikasi otomatis kepada mahasiswa berisiko dan melihat riwayatnya.", "Email terkirim; riwayat notifikasi tercatat; tidak ada pengiriman ganda.", "Belum ada pengiriman email dan riwayat notifikasi; yang tersedia baru catatan tindak lanjut manual.", "Gagal"],
        ["TC-18", "US-12", "Kaprodi mengekspor laporan analitik sesuai filter.", "Kaprodi dapat mengunduh CSV/PDF dengan isi dan filter yang sama seperti Dosen.", "Ekspor baru tersedia untuk Dosen; Kaprodi belum memiliki tombol dan route ekspor.", "Gagal"],
        ["TC-19", "US-01", "Pengguna mengganti password lalu berpindah tab untuk melihat pesan hasil.", "Password berubah; pesan berhasil hanya muncul di tab yang aktif dan tidak berulang.", "UbahPasswordTest dan AkunTest lulus setelah duplikasi notifikasi dihapus.", "Lulus"],
    ], [1.05, 1.25, 4.1, 4.0, 4.2, 1.4], 7.4),
    ("note", "ID story mengacu pada kartu US-01 s.d. US-12. Kasus yang belum Lulus tetap dicatat sebagai Gagal atau Sebagian; tidak ada status yang dibulatkan menjadi Lulus."),

    ("h2", "4.2 Pengujian Kompatibilitas dan Keamanan Web"),
    ("p", "Tabel 7 merangkum pengujian kompatibilitas dan keamanan dasar yang relevan dengan aplikasi web ini."),
    ("caption", "Tabel 7.", "Hasil pengujian kompatibilitas dan keamanan dasar"),
    ("table", ["Aspek", "Skenario", "Status"], [
        ["Browser desktop", "Seluruh alur utama dijalankan pada Chrome (Chromium): login, dashboard, EWS, tindak lanjut, ekspor CSV/PDF.", "Lulus"],
        ["Layout responsif", "Halaman diuji pada viewport 1366×768 dan 390×844; sidebar berubah menjadi panel geser pada layar kecil.", "Lulus"],
        ["Validasi masukan", "Batas panjang teks, tipe file, ukuran, dan header log divalidasi di sisi klien dan server.", "Lulus"],
        ["Otorisasi dan sesi", "Akses per peran/cakupan ditolak di server; sesi berakhir setelah logout; halaman terlindungi tidak dapat dibuka tanpa login.", "Lulus"],
        ["Pembatasan layanan analytics", "Layanan FastAPI hanya menerima permintaan dari lingkungan lokal yang dikonfigurasi; kontrak request menolak field tak dikenal.", "Lulus"],
        ["Proteksi CSRF", "Semua form POST memakai token CSRF; permintaan tanpa token ditolak.", "Lulus"],
    ], [3.4, 9.6, 3.0], 9),
    ("note", "Pengujian browser dilakukan pada Chrome headless dengan sesi login nyata pada viewport 1366×768 dan 390×844. Tidak ditemukan overflow horizontal, error konsol, atau kegagalan render; sidebar mobile dapat dibuka dan ditutup. Firefox, Safari, dan perangkat fisik belum diuji; ketiganya masuk action item Sprint 3."),

    ("h2", "4.3 Evaluasi Metrik Model AI"),
    ("p", "Model pengenal pola belajar dievaluasi sebagai model unsupervised. Karena tidak ada label kelas yang menjadi ground truth, metrik classification seperti accuracy, precision, dan recall tidak dipakai. Evaluasi memakai kohesi dan separasi klaster, stabilitas konfigurasi, latensi, dan perilaku fallback."),
    ("caption", "Tabel 8.", "Metrik evaluasi model klasterisasi"),
    ("table", ["Metrik", "Definisi", "Target", "Hasil"], [
        ["Silhouette Score (pipeline resmi)", "Ukuran kohesi dan separasi klaster; makin dekat 1 makin baik.", "≥ 0,50", "0,5615"],
        ["Silhouette Score (snapshot 4 Des 2026)", "Evaluasi ulang pada data produksi IF209 dan IF207.", "≥ 0,50", "0,4090 / 0,4529"],
        ["Davies–Bouldin Index (snapshot)", "Rasio sebaran dalam klaster terhadap jarak antar klaster; makin kecil makin baik.", "< 1,00", "0,8906 / 0,8363"],
        ["Calinski–Harabasz Index (snapshot)", "Rasio dispersi antar klaster terhadap dispersi dalam klaster; makin besar makin baik.", "> 300", "375,6 / 429,7"],
        ["Latensi komputasi", "Waktu K-Means dan silhouette untuk 251–256 mahasiswa, median 10 pengulangan.", "≤ 1.000 ms", "13,9–16,6 ms"],
        ["Cakupan analisis", "Jumlah baris, mahasiswa unik, dan kelas yang memiliki hasil analitik.", "100% kelas", "507 baris; 260 mahasiswa; 20 kelas"],
    ], [4.0, 6.8, 2.5, 2.7], 8.5),
    ("note", "Silhouette 0,5615 adalah angka pipeline resmi yang dipakai pada laporan. Evaluasi snapshot 4 Desember 2026 pada data produksi menghasilkan 0,4090 (IF209) dan 0,4529 (IF207); selisih ini tidak disembunyikan dan menjadi bahan Sprint 3 untuk meninjau konsistensi konfigurasi pipeline. Nilai DBI dan CH pada tabel berasal dari snapshot yang sama."),
    ("p", "Uji sensitivitas jumlah klaster pada snapshot menunjukkan k=2 memberi silhouette lebih tinggi, yaitu 0,5148 untuk IF209 dan 0,5454 untuk IF207, dibandingkan k=3 yang menghasilkan 0,4090 dan 0,4529. Konfigurasi layanan saat ini memakai k=3; apakah k=2 memberi pemisahan yang lebih bermakna secara pedagogis perlu divalidasi bersama Dosen pada Sprint 3."),

    ("h2", "4.4 Rekap Hasil dan Log Perbaikan Bug"),
    ("caption", "Tabel 9.", "Rekap hasil pengujian"),
    ("table", ["Indikator", "Nilai"], [
        ["Total kasus uji (Tabel 6 dan Tabel 7)", "25"],
        ["Kasus Lulus", "21"],
        ["Kasus Gagal/Sebagian", "4"],
        ["Tingkat kelulusan", "84,0%"],
        ["Uji otomatis Laravel", "292 test, 1.002 asersi lulus"],
        ["Uji otomatis analytics", "52 test lulus"],
        ["Bug ditemukan dan diperbaiki", "3"],
        ["Bug terbuka berkeparahan tinggi", "0"],
    ], [8.0, 8.0], 9),
    ("p", "Tiga bug yang ditemukan saat penuntasan adalah: (1) notifikasi flash muncul dua kali pada tab Akun dan Penugasan karena partial alert di-include ulang di dalam tab, (2) ekspektasi test sidebar masih mengacu pada profil di footer yang sudah dipindah ke header, dan (3) panjang bar materi memakai skala relatif sehingga tidak sama dengan persentase akses. Ketiganya sudah diperbaiki dan diuji ulang."),
    ("p", "Empat kasus yang belum lulus bukan bug, melainkan fitur yang belum selesai: FR-19 lengkap untuk 17 baris sisa, threshold EWS yang dapat dikonfigurasi, notifikasi otomatis, dan ekspor untuk Kaprodi. Keempatnya menjadi action item utama menuju Sprint 3."),

    ("h1", "5 Notulen Retrospektif Sprint 2"),
    ("h2", "5.1 Informasi Pertemuan"),
    ("caption", "Tabel 10.", "Informasi retrospektif"),
    ("table", ["Atribut", "Keterangan"], [
        ["Tanggal dan durasi", "03/12/2026, 3 jam"],
        ["Fasilitator", "Scrum Master"],
        ["Peserta", "Tim PBL Smart Learning Analytics"],
        ["Format", "Stop–Start–Continue"],
        ["Media", "Tatap muka dan papan Siap PBL"],
    ], [5.0, 11.0], 9),

    ("h2", "5.2 Hasil Evaluasi Proses"),
    ("caption", "Tabel 11.", "Hasil Stop–Start–Continue Sprint 2"),
    ("table", ["Stop (dihentikan)", "Start (dimulai)", "Continue (dilanjutkan)"], [
        ["Menunda pembaruan papan Siap PBL dan persentase kartu.", "Menulis kasus uji bersamaan dengan acceptance criteria.", "Standup sync rutin."],
        ["Menggabungkan kode tanpa review atau tanpa menjalankan uji lokal.", "Menyiapkan data uji log CSV/XLSX yang lebih beragam.", "Pengisian logbook berkala."],
        ["Menulis acceptance criteria yang sulit diukur.", "Membatasi jumlah kartu yang dikerjakan bersamaan.", "Peer code review melalui Pull Request."],
        ["Menumpuk pekerjaan frontend dan backend pada akhir sprint.", "Menjalankan uji otomatis dan smoke test ekspor sebelum merge.", "Menyesuaikan kapasitas sprint dengan hasil sprint sebelumnya."],
    ], [5.3, 5.3, 5.4], 8.5),
    ("note", "Butir disesuaikan dengan hasil diskusi tim. Bila ada perbedaan dengan notulen asli, tabel ini menjadi baseline yang dapat diperbarui."),

    ("h2", "5.3 Action Items menuju Sprint 3"),
    ("caption", "Tabel 12.", "Daftar action items"),
    ("table", ["No", "Action item", "PIC", "Target", "Indikator selesai"], [
        ["1", "Memperbaiki empat kasus uji yang belum lulus (FR-19 lengkap, threshold EWS, notifikasi, ekspor Kaprodi) dan menguji ulang.", "Tim", "Minggu 10–11", "Semua TC terkait Lulus"],
        ["2", "Melengkapi komponen FR-19 untuk 17 baris sisa dan memastikan fallback tidak menyesatkan.", "Tim", "Minggu 10", "507/507 baris punya komponen atau alasan eksplisit"],
        ["3", "Menambahkan tabel ews_thresholds, halaman konfigurasi Admin/Kaprodi, dan hitung ulang status EWS.", "Tim", "Minggu 11", "Threshold dapat diubah tanpa mengedit config"],
        ["4", "Menambahkan ekspor CSV/PDF untuk Kaprodi serta notifikasi email/tindak lanjut.", "Tim", "Minggu 11–12", "TC-17 dan TC-18 Lulus"],
        ["5", "Mengaktifkan ekstensi zip di lingkungan uji dan mendokumentasikan setup.", "Tim", "Minggu 10", "php -m menampilkan zip; TC-06 stabil"],
        ["6", "Menyiapkan deployment demo dan dokumentasi teknis ringkas.", "Scrum Master", "Minggu 12–13", "Demo dapat diakses melalui tautan"],
        ["7", "Menambahkan audit log aktivitas penting.", "Tim", "Minggu 12", "Perubahan data master dan threshold tercatat"],
        ["8", "Menguji Firefox, Safari, dan perangkat fisik.", "Tim", "Minggu 12", "Hasil uji lintas browser dan perangkat tercatat"],
        ["9", "Menyelesaikan UI CRUD data master akademik agar US-03 mencapai Definition of Done.", "Tim", "Minggu 11–12", "US-03 berstatus Done di papan Siap PBL"],
    ], [0.9, 6.4, 2.3, 2.5, 3.9], 8.5),

    ("h1", "6 Kesimpulan"),
    ("p", "Minggu ke-9 menutup Sprint 2 dengan tiga luaran: kandidat rilis v1.0.0 yang mengintegrasikan fitur inti dan perluasan, matriks pengujian terisi yang siap menjadi Subbab 4.2 laporan, serta notulen retrospektif dengan action items terukur. Dari 25 kasus uji penerimaan dan kompatibilitas, 21 Lulus (84,0%) dan 4 belum Lulus karena fitur memang belum selesai, bukan karena bug yang disembunyikan. Uji otomatis Laravel mencatat 292 test dan 1.002 asersi lulus, sedangkan layanan analytics mencatat 52 test lulus."),
    ("p", "Model klasterisasi tetap diposisikan sebagai alat bantu, bukan penentu tunggal. Status EWS masih sementara dan ambang resmi belum ditetapkan; karena itu, keputusan akhir tetap berada pada Dosen dan Kaprodi. Sprint 3 (Minggu 11–14) akan berfokus pada penutupan empat acceptance criteria, konsistensi pipeline analitik, deployment demo, dokumentasi teknis, dan persiapan final showcase."),

    ("h1", "Daftar Pustaka"),
    ("refs", [
        "K. Schwaber and J. Sutherland, The Scrum Guide: The Definitive Guide to Scrum. Scrum.org, 2020.",
        "M. Cohn, User Stories Applied: For Agile Software Development. Boston, MA, USA: Addison-Wesley, 2004.",
        "E. F. Crawley, J. Malmqvist, S. Östlund, D. R. Brodeur, and K. Edström, Rethinking Engineering Education: The CDIO Approach, 2nd ed. Cham, Switzerland: Springer, 2014.",
        "P. J. Rousseeuw, “Silhouettes: A graphical aid to the interpretation and validation of cluster analysis,” Journal of Computational and Applied Mathematics, vol. 20, pp. 53–65, 1987.",
        "F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "D. M. W. Powers, “Evaluation: From precision, recall and F-measure to ROC, informedness, markedness and correlation,” Journal of Machine Learning Technologies, vol. 2, no. 1, pp. 37–63, 2011.",
        "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed. New York, NY, USA: McGraw-Hill, 2020.",
    ]),
]


# ---------------------------------------------------------------------------
# DOCX helpers
# ---------------------------------------------------------------------------


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=35, start=55, bottom=35, end=55):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_paragraph_border(paragraph, color="0B1B3D", size="8"):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)
    run.font.color.rgb = LIGHT_GRAY


def style_run(run, size=11, bold=False, italic=False, color=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_paragraph(doc, text, size=11, bold=False, italic=False, color=None,
                  align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=True,
                  space_before=0, space_after=6, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    fmt = p.paragraph_format
    fmt.space_before = Pt(space_before)
    fmt.space_after = Pt(space_after)
    fmt.line_spacing = 1.15
    if first_line:
        fmt.first_line_indent = Cm(0.9)
    fmt.keep_with_next = keep_with_next
    run = p.add_run(text)
    style_run(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.keep_with_next = True
    if level == 1:
        fmt.space_before = Pt(14)
        fmt.space_after = Pt(5)
        size = 14
    else:
        fmt.space_before = Pt(10)
        fmt.space_after = Pt(4)
        size = 12
    run = p.add_run(text)
    style_run(run, size=size, bold=True, color=NAVY)
    if level == 1:
        set_paragraph_border(p, color="EBA83A", size="10")
    return p


def add_list(doc, items, numbered=False, size=10.5):
    # Nomor ditulis manual supaya setiap daftar mulai dari 1. Gaya bawaan
    # "List Number" Word melanjutkan penomoran daftar sebelumnya.
    for index, item in enumerate(items, 1):
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(2)
        fmt.line_spacing = 1.1
        fmt.left_indent = Cm(0.9)
        fmt.first_line_indent = Cm(-0.5)
        prefix = f"{index}. " if numbered else "• "
        run = p.add_run(prefix + item)
        style_run(run, size=size)


def add_caption(doc, label, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(8)
    fmt.space_after = Pt(3)
    fmt.keep_with_next = True
    run = p.add_run(label + " ")
    style_run(run, size=9, bold=True, color=NAVY)
    run2 = p.add_run(text)
    style_run(run2, size=9, bold=False, color=GRAY)


def add_table(doc, headers, rows, widths, font_size=8.5, keep_together=False, pad=35):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False

    for i, width in enumerate(widths):
        table.columns[i].width = Cm(width)

    header_row = table.rows[0]
    tr_pr = header_row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for i, header in enumerate(headers):
        cell = header_row.cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "0B1B3D")
        set_cell_margins(cell, top=pad, bottom=pad)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(header)
        style_run(run, size=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell = cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=pad, bottom=pad)
            if row_index % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            text = str(value)
            if len(headers) == 2:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif len(text) <= 18 and i > 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(text)
            color = None
            if text.startswith("Lulus") or text == "Done":
                color = GREEN
            elif text.startswith("Gagal"):
                color = RED
            elif text.startswith("Sebagian") or text == "In Progress":
                color = AMBER
            style_run(run, size=font_size, bold=False, color=color)
            if text.startswith(("Lulus", "Gagal", "Sebagian")) or text in ("Done", "In Progress"):
                run.bold = True

    # Satu baris tabel tidak boleh terpotong ke halaman berikutnya.
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)

    # Tabel pendek yang muat satu halaman tidak boleh meninggalkan satu baris
    # sendirian di halaman berikutnya.
    if keep_together:
        for row in table.rows[:-1]:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.keep_with_next = True

    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_note(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(8)
    fmt.left_indent = Cm(0.4)
    fmt.right_indent = Cm(0.2)
    run = p.add_run("Catatan: ")
    style_run(run, size=8.5, bold=True, color=GRAY)
    run2 = p.add_run(text)
    style_run(run2, size=8.5, italic=True, color=GRAY)


def add_title_page(doc):
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("LAPORAN OUTPUT MINGGU KE-9")
    style_run(run, size=15, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(28)
    run = p.add_run("IF314 Proyek Inovasi Agile")
    style_run(run, size=12, bold=False, color=ROYAL)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.right_indent = Cm(1.0)
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run("Penuntasan Fitur Sprint 2, Eksekusi Matriks Pengujian, dan Evaluasi Sprint pada Smart Learning Analytics EduTrack")
    style_run(run, size=19, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(30)
    set_paragraph_border(p, color="EBA83A", size="12")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("Tim PBL Smart Learning Analytics (EduTrack)")
    style_run(run, size=12, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("Muhammad Fauzia Azhari")
    style_run(run, size=11, bold=False, color=GRAY)

    for text in (
        "Program Studi D3 Informatika",
        "Politeknik Negeri Batam · Kelas IF3D-PAGI",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(text)
        style_run(run, size=11, bold=False, color=GRAY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    run = p.add_run("Batam, Desember 2026")
    style_run(run, size=11, bold=False, color=GRAY)

    doc.add_page_break()


def add_abstract_keywords(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run("Kata kunci—")
    style_run(run, size=10, bold=True, italic=True, color=NAVY)
    run2 = p.add_run(text)
    style_run(run2, size=10, italic=True, color=GRAY)


def build_docx():
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.3)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    # Header
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("EduTrack — Laporan Output Minggu ke-9 (Sprint 2)")
    style_run(hr, size=8, color=LIGHT_GRAY)
    set_paragraph_border(hp, color="E2E8F0", size="4")

    # Footer with page number
    footer = section.footer
    fp = footer.paragraphs[0]
    add_page_number(fp)

    add_title_page(doc)

    for block in BLOCKS:
        kind = block[0]
        if kind == "h1":
            add_heading(doc, block[1], 1)
        elif kind == "h2":
            add_heading(doc, block[1], 2)
        elif kind == "p":
            add_paragraph(doc, block[1])
        elif kind == "numbers":
            add_list(doc, block[1], numbered=True)
        elif kind == "bullets":
            add_list(doc, block[1], numbered=False)
        elif kind == "caption":
            add_caption(doc, block[1], block[2])
        elif kind == "table":
            add_table(
                doc, block[1], block[2], block[3], block[4],
                block[5] if len(block) > 5 else False,
                block[6] if len(block) > 6 else 35,
            )
        elif kind == "note":
            add_note(doc, block[1])
        elif kind == "keywords":
            add_abstract_keywords(doc, block[1])
        elif kind == "refs":
            for i, ref in enumerate(block[1], 1):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                fmt = p.paragraph_format
                fmt.space_after = Pt(4)
                fmt.left_indent = Cm(0.8)
                fmt.first_line_indent = Cm(-0.8)
                run = p.add_run(f"{i}. {ref}")
                style_run(run, size=10)
        elif kind == "pagebreak":
            doc.add_page_break()
        elif kind == "title":
            pass
        elif kind == "subtitle":
            pass
        elif kind == "title_main":
            pass
        elif kind == "meta":
            pass
        else:
            raise ValueError(f"Unknown block: {kind}")

    doc.save(OUT_DOCX)


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------


def build_markdown():
    lines = []
    for block in BLOCKS:
        kind = block[0]
        if kind == "h1":
            lines.append(f"## {block[1]}")
        elif kind == "h2":
            lines.append(f"### {block[1]}")
        elif kind == "p":
            lines.append(block[1])
        elif kind == "numbers":
            for i, item in enumerate(block[1], 1):
                lines.append(f"{i}. {item}")
        elif kind == "bullets":
            for item in block[1]:
                lines.append(f"- {item}")
        elif kind == "caption":
            lines.append(f"**{block[1]}** {block[2]}")
        elif kind == "table":
            headers, rows = block[1], block[2]
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
            for row in rows:
                lines.append("| " + " | ".join(str(cell) if "|" not in str(cell) else str(cell).replace("|", "\\|") for cell in row) + " |")
        elif kind == "note":
            lines.append(f"> **Catatan:** {block[1]}")
        elif kind == "keywords":
            lines.append(f"*Kata kunci—{block[1]}*")
        elif kind == "refs":
            for i, ref in enumerate(block[1], 1):
                lines.append(f"{i}. {ref}")
        elif kind == "pagebreak":
            lines.append("---")
        lines.append("")

    header = """# Laporan Output Minggu ke-9 — IF314 Proyek Inovasi Agile

**Penuntasan Fitur Sprint 2, Eksekusi Matriks Pengujian, dan Evaluasi Sprint pada Smart Learning Analytics EduTrack**

Tim PBL Smart Learning Analytics (EduTrack) · Muhammad Fauzia Azhari
Program Studi D3 Informatika, Politeknik Negeri Batam · Kelas IF3D-PAGI
Batam, Desember 2026

---
"""
    OUT_MD.write_text(header + "\n".join(lines).strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    build_docx()
    build_markdown()
    print(f"DOCX: {OUT_DOCX}")
    print(f"MD:   {OUT_MD}")
