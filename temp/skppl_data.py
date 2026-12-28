# -*- coding: utf-8 -*-
"""Data terstruktur untuk penyusunan dokumen SKPPL EduTrack.

Seluruh angka dan struktur diambil dari basis data `db_analytic`, model
Eloquent, migration, dan dokumentasi proyek per Desember 2026.
"""

# ---------------------------------------------------------------------------
# 1.3 Definisi, akronim, dan singkatan
# ---------------------------------------------------------------------------
TERMS = [
    ("EduTrack", "Nama produk perangkat lunak Smart Learning Analytics yang dikembangkan pada proyek PBL ini."),
    ("LMS", "Learning Management System, yaitu sistem pengelolaan pembelajaran daring. Pada proyek ini digunakan Moodle."),
    ("Log aktivitas", "Rekaman kejadian yang diekspor dari LMS, berisi waktu, pelaku, konteks, dan nama kejadian."),
    ("Engagement", "Tingkat keterlibatan mahasiswa yang dihitung dari empat komponen aktivitas pembelajaran."),
    ("Klaster", "Kelompok mahasiswa yang memiliki kemiripan pola aktivitas berdasarkan algoritme K-Means."),
    ("K-Means", "Algoritme pengelompokan tanpa label (unsupervised) yang meminimalkan jarak anggota terhadap pusat klaster."),
    ("Skor risiko", "Nilai kontinu yang menyatakan kecenderungan seorang mahasiswa mengalami masalah akademik."),
    ("EWS", "Early Warning System, yaitu mekanisme peringatan dini berbasis skor risiko dan status tindak lanjut."),
    ("Batch import", "Satu proses unggah berkas log yang dicatat sebagai satu baris pada tabel `import_batches`."),
    ("Sidik jari", "Nilai hash unik per baris log yang mencegah duplikasi data lintas batch."),
    ("Roster", "Daftar mahasiswa per kelas beserta kelas asal dan waktu pembelajaran (Pagi/Malam)."),
    ("FRK", "Kebutuhan Fungsional Konsolidasi, yaitu 19 kebutuhan fungsional hasil pemadatan 27 FR asli."),
    ("NFR", "Non-Functional Requirement, yaitu kebutuhan non-fungsional yang mengatur mutu sistem."),
    ("UC", "Use Case, yaitu interaksi antara aktor dan sistem yang menghasilkan manfaat teramati."),
    ("TC", "Test Case, yaitu kasus uji penerimaan yang dipakai memverifikasi kebutuhan."),
    ("Prodi", "Program studi, yaitu unit akademik tempat mata kuliah dan kelas bernaung."),
    ("Kaprodi", "Ketua Program Studi, yaitu peran yang memantau seluruh kelas pada program studinya."),
    ("Dosen", "Pengampu atau pembantu pada kelas, serta pemegang izin akses per mata kuliah."),
    ("Admin", "Pengelola sistem yang membuat akun, mengimpor log, dan menetapkan penugasan."),
    ("Mahasiswa", "Objek analitik yang datanya berasal dari log dan roster; bukan pengguna aplikasi."),
    ("API", "Application Programming Interface, yaitu kontrak pertukaran data antarlayanan."),
    ("JSON", "Format pertukaran data terstruktur yang dipakai Laravel dan layanan analytics."),
    ("ORM", "Object-Relational Mapping, yaitu pemetaan tabel basis data ke kelas pada Laravel."),
    ("MVC", "Model-View-Controller, yaitu pola arsitektur yang dipakai Laravel."),
    ("SP", "Story Point, yaitu satuan estimasi usaha pada papan backlog Scrum."),
    ("DoD", "Definition of Done, yaitu kriteria kelayakan sebuah user story dinyatakan selesai."),
    ("ATS/AAS", "Asesmen Tengah Semester dan Asesmen Akhir Semester."),
]

# ---------------------------------------------------------------------------
# 3.1 Tabel kebutuhan fungsional konsolidasi (19 FRK)
# ---------------------------------------------------------------------------
FRK_ROWS = [
    ("FRK-01", "Autentikasi pengguna", "Sistem memverifikasi email dan password, membuat sesi login, serta membatasi percobaan login.", "Semua peran", "Selesai"),
    ("FRK-02", "Manajemen akun pengguna", "Admin membuat, mengubah, menonaktifkan, dan mereset password akun Dosen serta Kaprodi.", "Admin", "Selesai"),
    ("FRK-03", "Data akademik dan penetapan cakupan", "Admin mengelola data prodi, mata kuliah, kelas, serta menetapkan dosen pengampu dan izin mata kuliah.", "Admin", "Selesai*"),
    ("FRK-04", "Otorisasi berbasis peran dan cakupan", "Sistem menolak akses ke halaman atau data di luar peran dan cakupan pengguna, diperiksa di server pada setiap permintaan.", "Semua peran", "Selesai"),
    ("FRK-05", "Unggah dan pratinjau log", "Admin mengunggah satu berkas CSV/XLSX, melihat pratinjau header, jumlah baris, dan daftar masalah sebelum disimpan.", "Admin", "Selesai"),
    ("FRK-06", "Pemrosesan dan pembersihan log", "Sistem menormalkan pemisah kolom, format waktu, dan nama kolom, lalu membuang baris kosong serta menandai baris tidak valid.", "Sistem", "Selesai"),
    ("FRK-07", "Pelacakan batch dan log kesalahan", "Setiap import tercatat sebagai satu batch beserta jumlah berhasil, duplikat, gagal, dan rincian baris bermasalah.", "Admin", "Selesai"),
    ("FRK-08", "Perhitungan engagement rate", "Sistem menghitung tingkat keterlibatan mahasiswa terhadap kelasnya untuk satu periode semester.", "Sistem", "Selesai"),
    ("FRK-09", "Integrasi layanan analytics", "Sistem mengirim data teragregasi ke layanan analitik eksternal dan menerima hasil perhitungan, dengan mekanisme fallback.", "Sistem", "Selesai"),
    ("FRK-10", "Klasterisasi dan profil", "Sistem mengelompokkan mahasiswa berdasarkan kemiripan pola aktivitas, lalu memberi label dan deskripsi profil tiap klaster.", "Sistem", "Selesai"),
    ("FRK-11", "Skor risiko prediktif", "Sistem menghasilkan skor risiko beserta tingkat keyakinan untuk setiap mahasiswa, kelas, dan periode.", "Sistem", "Selesai"),
    ("FRK-12", "Penetapan status EWS dan hitung ulang", "Sistem menetapkan status peringatan berdasarkan skor risiko dan ambang aktif, lalu menghitung ulang ketika ambang berubah atau halaman diminta.", "Sistem", "Selesai"),
    ("FRK-13", "Konfigurasi ambang EWS", "Admin dan Kaprodi menetapkan nilai batas Early Warning, termasuk nilai berbeda untuk Dosen dan Kaprodi.", "Admin, Kaprodi", "Selesai"),
    ("FRK-14", "Penyajian insight otomatis", "Sistem menampilkan penjelasan singkat mengapa seorang mahasiswa berstatus berisiko, dalam bentuk pop-up.", "Dosen, Kaprodi", "Sebagian"),
    ("FRK-15", "Dashboard analitik per peran", "Dosen melihat statistik kelas yang diampu; Kaprodi melihat ringkasan kelas, EWS, aktivitas dosen, dan pemantauan unggahan dari log.", "Dosen, Kaprodi", "Sebagian"),
    ("FRK-16", "Filter dan visualisasi statistik", "Pengguna menyaring statistik sesuai opsi yang tersedia; pemantauan unggahan Kaprodi mewajibkan pilihan mata kuliah dan menyajikan ringkasan mingguan per dosen/kelas.", "Dosen, Kaprodi", "Sebagian"),
    ("FRK-17", "Notifikasi status berisiko", "Dosen dan Kaprodi mengirim pemberitahuan kepada mahasiswa berisiko beserta konteksnya dan melihat riwayat kiriman.", "Dosen, Kaprodi", "Belum"),
    ("FRK-18", "Ekspor laporan analitik", "Pengguna mengunduh laporan CSV/PDF yang mengikuti filter dan cakupan akses yang sedang aktif.", "Dosen, Kaprodi", "Sebagian"),
    ("FRK-19", "Audit log aktivitas penting", "Sistem mencatat perubahan data master, perubahan ambang, dan aktivitas impor yang dilakukan.", "Sistem", "Belum"),
]

FRK_STATUS_NOTE = (
    "Keterangan status: Selesai berarti kode dan pengujian tersedia; Selesai* berarti "
    "fungsi utama berjalan tetapi antarmuka CRUD data master akademik belum lengkap; "
    "Sebagian berarti fondasi tersedia namun cakupan belum penuh; Belum berarti fitur "
    "belum diimplementasikan. Status disusun per Desember 2026 (revisi) dan diverifikasi "
    "melalui kode, basis data, serta rangkaian pengujian Laravel dan analytics."
)

# ---------------------------------------------------------------------------
# 3.1.1 Daftar use case
# ---------------------------------------------------------------------------
UC_ROWS = [
    ("UC-01", "Autentikasi", "Admin, Dosen, Kaprodi", "FRK-01, FRK-04"),
    ("UC-02", "Kelola Akun", "Admin", "FRK-02"),
    ("UC-03", "Atur Penugasan dan Akses", "Admin", "FRK-03, FRK-04"),
    ("UC-04", "Impor dan Validasi Log", "Admin", "FRK-05, FRK-06, FRK-07"),
    ("UC-05", "Lihat Riwayat Import", "Admin", "FRK-07"),
    ("UC-06", "Lihat Dashboard dan Statistik", "Dosen, Kaprodi", "FRK-15, FRK-16"),
    ("UC-07", "Lihat EWS dan Insight", "Dosen, Kaprodi", "FRK-11, FRK-14"),
    ("UC-08", "Tindak Lanjut EWS", "Dosen", "FRK-12"),
    ("UC-09", "Ekspor Laporan EWS", "Dosen, Kaprodi", "FRK-18"),
    ("UC-10", "Ubah Password", "Admin, Dosen, Kaprodi", "FRK-01, FRK-02"),
    ("UC-11", "Hitung Engagement, Klaster, dan Risiko", "Layanan Analytics", "FRK-08, FRK-09, FRK-10, FRK-11"),
]

# ---------------------------------------------------------------------------
# Skenario use case rinci
# ---------------------------------------------------------------------------
SCENARIOS = [
    {
        "kode": "UC-01",
        "nama": "Autentikasi",
        "aktor": "Admin, Dosen, Kaprodi",
        "tujuan": "Memastikan hanya pengguna terdaftar dan aktif yang dapat masuk ke sistem.",
        "prasyarat": "Akun telah dibuat Admin dan berstatus aktif.",
        "pemicu": "Pengguna membuka halaman `/login` dan mengirim formulir.",
        "utama": [
            "Pengguna membuka halaman login.",
            "Sistem menampilkan formulir email dan password.",
            "Pengguna mengisi email dan password, lalu menekan tombol Masuk.",
            "Sistem memvalidasi format masukan dan mencocokkan kredensial.",
            "Sistem memeriksa status aktif akun dan mengambil peran pengguna.",
            "Sistem membuat sesi dan mengarahkan pengguna ke dashboard sesuai peran.",
        ],
        "alternatif": [
            "Format email tidak valid atau password kosong: sistem menampilkan pesan validasi dan tidak membuat sesi.",
            "Kredensial salah: sistem menampilkan pesan yang sama untuk password salah dan akun nonaktif agar tidak membocorkan status akun.",
            "Percobaan gagal melebihi 5 kali per email dan alamat IP dalam 60 detik: sistem menolak percobaan berikutnya.",
            "Pengguna sudah memiliki sesi dan membuka `/login`: sistem langsung mengarahkan ke dashboard perannya.",
        ],
        "pascakondisi": "Sesi aktif terbentuk dan pengguna berada pada dashboard sesuai peran.",
        "terkait": "FRK-01, FRK-04, UC-10",
    },
    {
        "kode": "UC-02",
        "nama": "Kelola Akun",
        "aktor": "Admin",
        "tujuan": "Mengelola akun Dosen dan Kaprodi beserta izin mata kuliah yang diampu.",
        "prasyarat": "Admin telah login dan berada pada tab Kelola Akun.",
        "pemicu": "Admin memilih tambah, ubah, nonaktifkan, atau reset password akun.",
        "utama": [
            "Admin membuka tab Kelola Akun.",
            "Sistem menampilkan daftar akun beserta peran, status, dan mata kuliah yang diizinkan.",
            "Admin memilih aksi tambah, ubah, aktif/nonaktif, atau reset password.",
            "Admin mengisi nama, email, nomor induk, peran, dan daftar mata kuliah.",
            "Sistem memvalidasi keunikan email serta nomor induk dan menyimpan perubahan.",
            "Sistem menampilkan notifikasi keberhasilan dan memperbarui daftar.",
        ],
        "alternatif": [
            "Email atau nomor induk sudah dipakai: sistem menolak dan menampilkan pesan pada kolom terkait.",
            "Akun dinonaktifkan: pengguna tidak dapat login, tetapi data historisnya tetap tersimpan.",
            "Password dikosongkan saat membuat akun: sistem memakai password bawaan `password123`.",
        ],
        "pascakondisi": "Data akun tersimpan dan hak akses mengikuti peran serta mata kuliah yang dipilih.",
        "terkait": "FRK-02, FRK-03, UC-03",
    },
    {
        "kode": "UC-04",
        "nama": "Impor dan Validasi Log",
        "aktor": "Admin",
        "tujuan": "Memasukkan log LMS ke basis data secara terkendali, tanpa duplikasi, dan dapat ditelusuri.",
        "prasyarat": "Admin telah login dan berkas log CSV/XLSX tersedia.",
        "pemicu": "Admin mengunggah berkas pada tab Upload Log.",
        "utama": [
            "Admin memilih atau melepas berkas log ke area unggah.",
            "Sistem membaca header dan menampilkan pratinjau jumlah baris serta kolom.",
            "Sistem memetakan nama kolom, mendeteksi pemisah, dan menormalkan format waktu.",
            "Admin meninjau daftar masalah dan menekan tombol simpan bila data valid.",
            "Sistem menyimpan baris valid, melewati baris kosong, dan menolak duplikat melalui sidik jari unik.",
            "Sistem mencatat satu batch import beserta jumlah berhasil, duplikat, gagal, dan baris yang ditolak.",
            "Sistem melengkapi kode mata kuliah dari konteks Course bila batch hanya memuat satu mata kuliah.",
            "Sistem menampilkan ringkasan hasil dan menyediakan berkas asli untuk diunduh.",
        ],
        "alternatif": [
            "Header tidak dikenal: sistem menolak seluruh berkas dan menampilkan kolom yang bermasalah.",
            "Sebagian baris tidak valid: baris tersebut dicatat pada `log_import_errors`, sedangkan baris valid tetap disimpan.",
            "Seluruh baris merupakan duplikat: batch ditandai gagal, tetapi jumlah duplikat tetap dilaporkan.",
            "Berkas melebihi batas `php.ini`: sistem menampilkan pesan kegagalan unggah.",
        ],
        "pascakondisi": "Log tersimpan, batch tercatat, dan data siap dihitung oleh layanan analytics.",
        "terkait": "FRK-05, FRK-06, FRK-07",
    },
    {
        "kode": "UC-06",
        "nama": "Lihat Dashboard dan Statistik",
        "aktor": "Dosen, Kaprodi",
        "tujuan": "Menampilkan ringkasan aktivitas, engagement, klaster, dan risiko sesuai cakupan pengguna.",
        "prasyarat": "Pengguna telah login dan memiliki kelas dalam cakupannya.",
        "pemicu": "Pengguna membuka dashboard atau memilih tab statistik.",
        "utama": [
            "Sistem menentukan cakupan kelas melalui `Kelas::scopeUntukPengguna()`.",
            "Sistem membaca agregat log dan hasil analitik pada periode semester.",
            "Sistem menampilkan kartu ringkasan, tabel per kelas, dan daftar mahasiswa paling berisiko.",
            "Pengguna memilih filter mata kuliah, kelas asal, jenis kelas, atau rentang tanggal.",
            "Sistem menghitung ulang tampilan sesuai filter dan menyajikan tabel serta grafik.",
            "Kaprodi dapat membuka Pemantauan Unggahan, memilih mata kuliah, lalu melihat aktivitas dosen dan ringkasan mingguan per kelas berdasarkan log.",
        ],
        "alternatif": [
            "Layanan analytics tidak tersedia: dashboard tetap tampil dan menyatakan bahwa skor belum dihitung, bukan menampilkan status aman palsu.",
            "Tidak ada kelas dalam cakupan: sistem menampilkan keadaan kosong beserta penjelasannya.",
            "Nilai filter di luar pilihan: sistem mengabaikan nilai itu dan memakai pilihan bawaan.",
        ],
        "pascakondisi": "Pengguna memperoleh informasi statistik yang konsisten dengan cakupan aksesnya.",
        "terkait": "FRK-15, FRK-16, UC-07",
    },
    {
        "kode": "UC-07",
        "nama": "Lihat EWS dan Tindak Lanjut",
        "aktor": "Dosen, Kaprodi",
        "tujuan": "Menampilkan mahasiswa berisiko beserta alasan dan mencatat tindak lanjutnya.",
        "prasyarat": "Hasil analitik tersedia untuk kelas dalam cakupan pengguna.",
        "pemicu": "Pengguna membuka tab EWS dan memilih status atau mahasiswa.",
        "utama": [
            "Sistem menampilkan daftar mahasiswa beserta engagement, skor risiko, status EWS, dan klaster.",
            "Sistem mengurutkan mahasiswa paling berisiko pada urutan teratas.",
            "Pengguna membuka rincian mahasiswa untuk melihat komponen dan profil klaster.",
            "Pengguna memilih status tindak lanjut dan mengisi catatan.",
            "Sistem menyimpan tindak lanjut per dosen, NIM, dan kode mata kuliah.",
            "Sistem menampilkan status tindak lanjut terbaru pada daftar.",
        ],
        "alternatif": [
            "Mahasiswa belum dianalisis: sistem menampilkan status Belum dihitung dan tidak menganggapnya aman.",
            "Pengguna di luar cakupan mencoba membuka kelas lain: sistem menolak melalui kebijakan akses.",
            "Catatan dikosongkan: status tetap dapat disimpan tanpa catatan.",
        ],
        "pascakondisi": "Tindak lanjut tercatat dan dapat ditindaklanjuti kembali pada kunjungan berikutnya.",
        "terkait": "FRK-11, FRK-12, FRK-14, UC-08",
    },
    {
        "kode": "UC-09",
        "nama": "Ekspor Laporan EWS",
        "aktor": "Dosen, Kaprodi",
        "tujuan": "Mengunduh laporan analitik sesuai filter dan cakupan akses yang aktif.",
        "prasyarat": "Pengguna telah login dan daftar EWS telah tampil.",
        "pemicu": "Pengguna menekan tombol ekspor CSV atau PDF.",
        "utama": [
            "Pengguna menetapkan filter status EWS yang diinginkan.",
            "Pengguna menekan tombol ekspor.",
            "Sistem mengambil baris yang sedang tampil sesuai cakupan pengguna.",
            "Sistem membentuk berkas CSV ber-BOM atau PDF dan mengirimkannya sebagai unduhan.",
        ],
        "alternatif": [
            "Tidak ada baris yang cocok: sistem tetap mengirim berkas dengan header saja.",
            "Layanan analytics tidak tersedia: kolom skor dikosongkan dan alasan dicantumkan pada laporan.",
        ],
        "pascakondisi": "Berkas laporan terunduh dan isinya konsisten dengan tampilan di layar.",
        "terkait": "FRK-18, UC-07",
    },
]

# ---------------------------------------------------------------------------
# 3.1.8 Use case lain (ringkas)
# ---------------------------------------------------------------------------
UC_OTHER_ROWS = [
    ("UC-03", "Atur Penugasan dan Akses", "Admin memilih dosen pengampu atau pembantu per kelas dan menetapkan izin mata kuliah pada Kelola Akun.", "FRK-03, FRK-04"),
    ("UC-05", "Lihat Riwayat Import", "Admin membuka riwayat batch, meninjau status, jumlah baris, dan mengunduh berkas asli.", "FRK-07"),
    ("UC-10", "Ubah Password", "Pengguna memasukkan password lama, password baru, dan konfirmasi; sistem memvalidasi lalu menyimpan hash baru.", "FRK-01, FRK-02"),
    ("UC-11", "Hitung Engagement, Klaster, dan Risiko", "Laravel mengirim agregat ke FastAPI; layanan menghitung empat komponen, K-Means, profil klaster, dan skor risiko, lalu mengembalikan JSON.", "FRK-08 s.d. FRK-11"),
]

# ---------------------------------------------------------------------------
# 3.2 Kebutuhan non-fungsional
# ---------------------------------------------------------------------------
NFR_ROWS = [
    ("NFR-01", "Kinerja", "Dashboard menampilkan statistik atas ±131.000 baris log dalam waktu yang wajar.", "Waktu respons dashboard ±1,3–2,5 detik; latensi layanan analytics 13,9–16,6 ms.", "Uji beban lokal dan pengukuran waktu respons."),
    ("NFR-02", "Skalabilitas", "Sistem mampu memproses berkas log besar dan banyak kelas tanpa perubahan kode.", "Batch uji 131.767 baris; 20 kelas; 507 mahasiswa; 2 mata kuliah.", "Impor batch nyata dan pemantauan memori."),
    ("NFR-03", "Keamanan", "Kredensial, sesi, dan akses data dilindungi di sisi server.", "Password di-hash; CSRF aktif; batas 5 percobaan/60 detik; otorisasi per peran dan cakupan.", "Test LoginTest, AksesKelasTest, dan tinjauan kode."),
    ("NFR-04", "Ketersediaan dan ketahanan", "Kegagalan layanan analytics tidak boleh mematikan dashboard.", "Dashboard tetap tampil dengan status layanan dan alasan eksplisit.", "Simulasi layanan analytics dimatikan."),
    ("NFR-05", "Usabilitas", "Antarmuka konsisten, berbahasa Indonesia, dan mudah dipahami pengguna akademik.", "Palet resmi navy–royal–emas; pesan kesalahan spesifik; navigasi tab tanpa muat ulang.", "Uji kegunaan dan tinjauan tampilan."),
    ("NFR-06", "Kompatibilitas", "Sistem berjalan pada peramban modern dan layar desktop maupun ponsel.", "Chrome 1366×768 dan 390×844 tanpa overflow horizontal atau error konsol.", "Playwright headless dan uji lintas peramban."),
    ("NFR-07", "Integritas data", "Data log tidak boleh terduplikasi dan relasi antar tabel harus konsisten.", "`sidik_jari` UNIQUE; foreign key aktif; import dalam transaksi.", "Test LogImportTest dan pemeriksaan basis data."),
    ("NFR-08", "Kemudahan pemeliharaan", "Kode terpisah menurut tanggung jawab dan tercakup pengujian otomatis.", "Uji saat revisi: 333 test Laravel (331 lulus, 2 gagal) dan 52 test analytics lulus.", "Menjalankan suite PHPUnit dan pytest; dua kegagalan Laravel perlu ditindaklanjuti."),
    ("NFR-09", "Portabilitas", "Aplikasi dapat dijalankan pada lingkungan pengembangan dan produksi yang berbeda.", "Konfigurasi melalui `.env`; komponen PHP, MySQL, dan Python dapat dipasang terpisah.", "Uji instalasi ulang dan dokumentasi setup."),
    ("NFR-10", "Keterlacakan dan audit", "Setiap import dan perubahan penting dapat ditelusuri.", "Batch, baris error, dan tindak lanjut tercatat; audit perubahan data master belum lengkap.", "Pemeriksaan tabel riwayat dan log."),
    ("NFR-11", "Aksesibilitas", "Antarmuka dapat digunakan dengan pembaca layar dan kontras yang memadai.", "Label formulir eksplisit; kontras teks putih pada royal ±10,6:1; navigasi papan ketik.", "Pemeriksaan kontras dan uji papan ketik."),
    ("NFR-12", "Dokumentasi", "Ketersediaan dokumentasi teknis dan kontrak layanan.", "README, dokumentasi kebutuhan, desain basis data, dan OpenAPI `/docs` pada layanan analytics.", "Peninjauan dokumen dan endpoint `/docs`."),
]

# ---------------------------------------------------------------------------
# 4.2–4.12 Kelas
# ---------------------------------------------------------------------------
CLASSES = [
    {
        "nama": "User",
        "stereotype": "entity",
        "desc": "Merepresentasikan akun pengguna aplikasi. Peran hanya admin, dosen, atau kaprodi; mahasiswa tidak memiliki akun. Atribut `nomor_induk` menjadi penghubung ke identitas pada log LMS.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("nama", "varchar(255)", "Nama lengkap pengguna."),
            ("nomor_induk", "varchar(32)", "Nomor induk unik; dipakai mencocokkan pelaku pada log."),
            ("email", "varchar(255)", "Email unik untuk login."),
            ("password", "varchar(255)", "Hash password."),
            ("role", "enum", "Peran: admin, dosen, atau kaprodi."),
            ("prodi_id", "bigint", "Atribut program studi; tidak dipakai untuk otorisasi."),
            ("is_active", "boolean", "Status aktif; akun nonaktif tidak dapat login."),
        ],
        "methods": "`prodi()`, `kelasDiampu()`, `mataKuliahAkses()`, `kelasMilik()`, `adakahDosen()`. Konstanta `PASSWORD_BAWAAN` menyimpan password awal akun.",
    },
    {
        "nama": "Prodi",
        "stereotype": "entity",
        "desc": "Program studi yang menaungi mata kuliah, kelas, dan pengguna. Pada data nyata hanya terdapat satu prodi aktif.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("kode", "varchar(16)", "Kode unik program studi."),
            ("nama", "varchar(255)", "Nama program studi."),
            ("fakultas_id", "bigint", "Relasi ke fakultas."),
        ],
        "methods": "`fakultas()`, `mataKuliah()`, `kelas()`, `pengguna()`, `scopeUntukPengguna()`.",
    },
    {
        "nama": "Fakultas",
        "stereotype": "entity",
        "desc": "Unit organisasi tertinggi pada data akademik yang menaungi program studi.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("kode", "varchar(16)", "Kode unik fakultas."),
            ("nama", "varchar(255)", "Nama fakultas."),
        ],
        "methods": "`prodi()`.",
    },
    {
        "nama": "MataKuliah",
        "stereotype": "entity",
        "desc": "Mata kuliah yang memiliki kode unik dan menjadi penghubung antara kelas, log, dan hasil analitik.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("kode", "varchar(32)", "Kode unik mata kuliah, misalnya IF209."),
            ("nama", "varchar(255)", "Nama mata kuliah."),
            ("sks", "tinyint", "Bobot satuan kredit semester."),
            ("semester", "tinyint", "Semester penawaran."),
            ("prodi_id", "bigint", "Relasi ke program studi."),
        ],
        "methods": "`prodi()`, `kelas()`, `aksesDosen()`, `scopeUntukPengguna()`.",
    },
    {
        "nama": "Kelas",
        "stereotype": "entity",
        "desc": "Kelas turunan dari satu mata kuliah, dipecah menurut kelas asal dan waktu pembelajaran. Menjadi unit utama cakupan akses Dosen dan Kaprodi.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("kode", "varchar(32)", "Kode kelas."),
            ("nama", "varchar(255)", "Nama kelas."),
            ("asal_kelas", "varchar(32)", "Kelas asal A/B/C/D atau Tanpa Kelas Asal."),
            ("jenis_kelas", "varchar(16)", "Waktu pembelajaran: Pagi atau Malam."),
            ("mata_kuliah_id", "bigint", "Relasi ke mata kuliah."),
            ("prodi_id", "bigint", "Relasi ke program studi."),
            ("tahun_akademik", "varchar(16)", "Tahun akademik, misalnya 2025/2026."),
            ("semester", "tinyint", "Semester penawaran."),
            ("kapasitas", "smallint", "Kapasitas kelas bila diisi."),
        ],
        "methods": "`mataKuliah()`, `prodi()`, `mahasiswa()`, `dosen()`, `aktivitas()`, `scopeUntukPengguna()`, `punyaMahasiswa()`, `label()`.",
    },
    {
        "nama": "Enrollment",
        "stereotype": "entity",
        "desc": "Pemetaan mahasiswa ke kelas pada tabel `kelas_mahasiswa`. Mahasiswa hanya disimpan sebagai NIM dan nama, tanpa akun, email, atau password.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("kelas_id", "bigint", "Relasi ke kelas."),
            ("nim", "varchar(32)", "Nomor induk mahasiswa."),
            ("nama", "varchar(255)", "Nama mahasiswa pada roster."),
            ("terdaftar_pada", "timestamp", "Waktu pendaftaran ke kelas."),
        ],
        "methods": "`kelas()`, `namaTampil()`, `inisial()`.",
    },
    {
        "nama": "ImportBatch",
        "stereotype": "entity",
        "desc": "Mencatat satu proses impor log beserta statistik hasilnya. Menjadi sumber keterlacakan asal data pada tabel `log_aktivitas`.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("admin_id", "bigint", "Pengguna yang melakukan impor."),
            ("nama_file", "varchar(255)", "Nama berkas asli."),
            ("path", "varchar(255)", "Lokasi penyimpanan berkas."),
            ("kode_mata_kuliah", "varchar(32)", "Kode mata kuliah batch bila diketahui."),
            ("nama_mata_kuliah", "varchar(255)", "Nama mata kuliah batch."),
            ("periode", "varchar(16)", "Periode log, misalnya 2026-02."),
            ("jumlah_baris", "int", "Jumlah baris pada berkas."),
            ("jumlah_berhasil", "int", "Baris yang tersimpan."),
            ("jumlah_duplikat", "int", "Baris yang ditolak karena duplikat."),
            ("jumlah_gagal", "int", "Baris yang gagal diproses."),
            ("status", "enum", "menunggu, diproses, berhasil, atau gagal."),
            ("pesan", "text", "Pesan kesalahan atau ringkasan."),
            ("started_at / finished_at", "timestamp", "Waktu mulai dan selesai."),
        ],
        "methods": "`admin()`, `aktivitas()`, `errors()`, `persenBerhasil()`, `selesai()`. Konstanta status: `STATUS_MENUNGGU`, `STATUS_DIPROSES`, `STATUS_BERHASIL`, `STATUS_GAGAL`.",
    },
    {
        "nama": "LogAktivitas",
        "stereotype": "entity",
        "desc": "Menyimpan satu kejadian LMS yang telah dinormalisasi. Kolom `sidik_jari` menjaga keunikan baris lintas batch.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("import_batch_id", "bigint", "Batch asal baris."),
            ("occurred_at", "datetime", "Waktu kejadian."),
            ("actor_name", "varchar(255)", "Nama pelaku."),
            ("actor_identifier", "varchar(32)", "Identitas pelaku pada LMS."),
            ("actor_role", "enum", "Peran pelaku hasil pencocokan."),
            ("actor_user_id", "bigint", "Akun pengguna bila pelaku dikenali."),
            ("context_type", "varchar(64)", "Jenis konteks, misalnya Assignment atau Forum."),
            ("context_name", "varchar(255)", "Nama konteks."),
            ("component", "varchar(64)", "Komponen Moodle."),
            ("event_name", "varchar(255)", "Nama kejadian."),
            ("kode_mata_kuliah", "varchar(32)", "Kode mata kuliah hasil pelengkapan."),
            ("periode", "varchar(16)", "Periode log."),
            ("sidik_jari", "char(32)", "Hash unik pencegah duplikasi."),
        ],
        "methods": "`batch()`, `user()`. Konstanta kejadian: `EVENT_TUGAS_DIKUMPULKAN`, `EVENT_KUIS_DITOLAK`, `EVENT_TUGAS_DIBUAT`, `EVENT_MODUL_DILIHAT`.",
    },
    {
        "nama": "LogImportError",
        "stereotype": "entity",
        "desc": "Mencatat baris atau kolom yang ditolak saat impor sehingga Admin dapat menelusuri penyebabnya.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("import_batch_id", "bigint", "Batch asal kesalahan."),
            ("nomor_baris", "int", "Nomor baris pada berkas."),
            ("kolom", "varchar(64)", "Nama kolom bermasalah."),
            ("kode_error", "varchar(64)", "Kode kesalahan terstruktur."),
            ("pesan", "text", "Penjelasan kesalahan."),
            ("nilai_asal", "varchar(255)", "Nilai asli yang ditolak."),
        ],
        "methods": "`batch()`. Kode kesalahan: `header_tidak_valid`, `waktu_tidak_valid`, `nama_kosong`, `event_kosong`, `baris_kurang`.",
    },
    {
        "nama": "EwsTindakLanjut",
        "stereotype": "entity",
        "desc": "Menyimpan catatan tindak lanjut Dosen terhadap mahasiswa berisiko. Satu baris berlaku untuk satu dosen, satu NIM, dan satu kode mata kuliah.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("dosen_id", "bigint", "Dosen yang menindaklanjuti."),
            ("nim", "varchar(32)", "NIM mahasiswa sasaran."),
            ("kode_mata_kuliah", "varchar(32)", "Mata kuliah terkait."),
            ("status", "varchar(20)", "Status tindak lanjut; bawaan `belum`."),
            ("catatan", "text", "Catatan tindak lanjut."),
            ("ditindaklanjuti_at", "timestamp", "Waktu tindak lanjut terakhir."),
        ],
        "methods": "Relasi `dosen()` dan pembatasan cakupan melalui `scopeUntukPengguna()`.",
    },
    {
        "nama": "EwsThreshold",
        "stereotype": "entity",
        "desc": "Menyimpan ambang EWS terpisah untuk Dosen dan Kaprodi; perubahan dicatat melalui pengguna yang memperbarui.",
        "attrs": [
            ("id", "bigint", "Kunci utama."),
            ("role", "varchar(20)", "Peran yang ambangnya disimpan; unik."),
            ("perhatian", "decimal(4,3)", "Batas status Perhatian."),
            ("at_risk", "decimal(4,3)", "Batas status At-Risk; lebih besar dari batas Perhatian."),
            ("updated_by", "bigint", "Pengguna yang terakhir mengubah ambang; boleh NULL."),
        ],
        "methods": "`updatedBy()`, `level(risiko)`, `untuk(peran)`, `semua()`. Nilai bawaan: Perhatian 0,400 dan At-Risk 0,650.",
    },
]

SERVICES = [
    ("AnalyticsService", "service", "Membungkus panggilan HTTP ke layanan FastAPI, menangani timeout, dan menyediakan mekanisme fallback.", "`ping()`, `analyze(batchId, period, students, params)`, `isUnavailable()`."),
    ("LogCsvImporter", "service", "Mengorkestrasi impor: parsing, validasi, deduplikasi, penyimpanan batch, dan pencatatan error.", "`import(...)`, `lengkapiKodeMataKuliah(batch)`."),
    ("StatistikKelas", "service", "Menghitung statistik satu kelas dan ringkasan banyak kelas; menjadi satu sumber angka bagi Dosen dan Kaprodi.", "`untukKelas(kelas)`, `untukBanyak(kelasList)`, `ringkasan(kelasList, daftarKelas)`."),
    ("RekapTugas", "service", "Menghitung ketepatan waktu pengumpulan tugas dan menyusun matriks mahasiswa × minggu.", "`untuk()`, `kirimPerMahasiswa()`, `kelasTerpilih()`, `opsiFilter()`, `mahasiswaTerpilih()`. Konstanta `HARI_TENGGAT=7`, `BATAS_MAHASISWA=100`."),
    ("StatistikAktivitas", "service", "Menghitung kartu aktivitas, daftar materi paling sering dan paling jarang diakses.", "`untuk(daftarKelas)`; konstanta `BATAS_MATERI=5`."),
    ("StatistikKeaktifan", "service", "Menyusun tabel detail keaktifan per mahasiswa dari `context_type` log.", "`untuk(dosen, filter, petaAnalitik)`; konstanta `KONTEKS_MATERI`, `KONTEKS_COURSE`, `KONTEKS_FORUM`."),
    ("BuktiPeran", "service", "Mengklasifikasikan identitas pelaku log berdasarkan jenis kejadian, bukan panjang digit.", "`classify()`, `bolehJadiMahasiswa()`, `bentukannyaNim()`."),
    ("PenentuStatusEws", "service", "Menghitung status EWS dari skor risiko dan ambang sesuai peran; level analytics hanya cadangan bila skor belum tersedia.", "`untukPeran()`, `ambang()`, `level()`, `status()`, `selaraskanKelas()`."),
]

STATE_IMPORT = [
    ("Menunggu", "Batch dibuat setelah berkas diunggah.", "Diproses", "Header valid dan pemrosesan dimulai."),
    ("Diproses", "Baris sedang diparsing dan disimpan.", "Berhasil", "Seluruh baris selesai diproses."),
    ("Diproses", "Baris sedang diparsing dan disimpan.", "Gagal", "Kesalahan fatal, header tidak valid, atau tidak ada baris tersimpan."),
    ("Berhasil", "Batch selesai dan data tersedia.", "—", "Tidak ada transisi keluar; unggah ulang membuat batch baru."),
    ("Gagal", "Batch berhenti dengan pesan dan baris error.", "—", "Tidak ada transisi keluar; unggah ulang membuat batch baru."),
]

STATE_EWS = [
    ("Belum", "Status bawaan saat tindak lanjut belum dicatat.", "Dihubungi", "Dosen menyimpan status dan catatan."),
    ("Dihubungi", "Tindak lanjut telah dicatat.", "Belum", "Dosen mengubah kembali status."),
]

# ---------------------------------------------------------------------------
# 5.2 Daftar tabel dan 5.3 struktur tabel
# ---------------------------------------------------------------------------
DB_TABLES = [
    {
        "nama": "fakultas",
        "desc": "Menyimpan unit fakultas sebagai akar data akademik.",
        "pk": "id",
        "jumlah": "1 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik fakultas."),
            ("kode", "varchar(16)", "Tidak", "UNI", "—", "Kode fakultas."),
            ("nama", "varchar(255)", "Tidak", "—", "—", "Nama fakultas."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "prodis",
        "desc": "Menyimpan program studi yang bernaung di bawah fakultas.",
        "pk": "id",
        "jumlah": "1 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik prodi."),
            ("kode", "varchar(16)", "Tidak", "UNI", "—", "Kode prodi."),
            ("nama", "varchar(255)", "Tidak", "—", "—", "Nama prodi."),
            ("fakultas_id", "bigint unsigned", "Ya", "FK", "NULL", "Relasi ke fakultas."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "mata_kuliahs",
        "desc": "Menyimpan mata kuliah yang memiliki kode unik.",
        "pk": "id",
        "jumlah": "2 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik mata kuliah."),
            ("kode", "varchar(32)", "Tidak", "UNI", "—", "Kode mata kuliah, misalnya IF209."),
            ("nama", "varchar(255)", "Tidak", "—", "—", "Nama mata kuliah."),
            ("sks", "tinyint unsigned", "Tidak", "—", "3", "Bobot SKS."),
            ("semester", "tinyint unsigned", "Ya", "—", "NULL", "Semester penawaran."),
            ("prodi_id", "bigint unsigned", "Ya", "FK", "NULL", "Relasi ke prodi."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "users",
        "desc": "Menyimpan akun Admin, Dosen, dan Kaprodi. Mahasiswa tidak memiliki akun.",
        "pk": "id",
        "jumlah": "22 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik pengguna."),
            ("nama", "varchar(255)", "Tidak", "—", "—", "Nama lengkap."),
            ("nomor_induk", "varchar(32)", "Ya", "UNI", "NULL", "Nomor induk; penghubung ke log."),
            ("email", "varchar(255)", "Tidak", "UNI", "—", "Email login."),
            ("email_verified_at", "timestamp", "Ya", "—", "NULL", "Waktu verifikasi email."),
            ("password", "varchar(255)", "Tidak", "—", "—", "Hash password."),
            ("role", "enum", "Tidak", "—", "dosen", "Peran: admin, dosen, kaprodi."),
            ("prodi_id", "bigint unsigned", "Ya", "FK", "NULL", "Atribut prodi, bukan otorisasi."),
            ("is_active", "tinyint(1)", "Tidak", "—", "1", "Status aktif akun."),
            ("remember_token", "varchar(100)", "Ya", "—", "NULL", "Token sesi jangka panjang."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "kelas",
        "desc": "Menyimpan kelas turunan mata kuliah beserta kelas asal dan waktu pembelajaran.",
        "pk": "id",
        "jumlah": "20 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik kelas."),
            ("kode", "varchar(32)", "Tidak", "—", "—", "Kode kelas."),
            ("nama", "varchar(255)", "Tidak", "—", "—", "Nama kelas."),
            ("asal_kelas", "varchar(32)", "Ya", "MUL", "NULL", "Kelas asal A/B/C/D atau Tanpa Kelas Asal."),
            ("jenis_kelas", "varchar(16)", "Ya", "MUL", "NULL", "Pagi atau Malam."),
            ("mata_kuliah_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke mata kuliah."),
            ("prodi_id", "bigint unsigned", "Ya", "FK", "NULL", "Relasi ke prodi."),
            ("tahun_akademik", "varchar(16)", "Tidak", "MUL", "—", "Tahun akademik."),
            ("semester", "tinyint unsigned", "Tidak", "MUL", "—", "Semester."),
            ("kapasitas", "smallint unsigned", "Ya", "—", "NULL", "Kapasitas kelas."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "kelas_dosen",
        "desc": "Tabel pivot penugasan Dosen sebagai pengampu atau pembantu pada kelas.",
        "pk": "id",
        "jumlah": "176 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik penugasan."),
            ("kelas_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke kelas."),
            ("user_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke pengguna (Dosen)."),
            ("peran", "enum", "Tidak", "—", "pengampu", "Peran: pengampu atau pembantu."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "dosen_mata_kuliah",
        "desc": "Tabel pivot izin akses Dosen per mata kuliah; mencakup kelas yang dibuat setelah izin diberikan.",
        "pk": "id",
        "jumlah": "2 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik izin."),
            ("user_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke pengguna (Dosen)."),
            ("mata_kuliah_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke mata kuliah."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "kelas_mahasiswa",
        "desc": "Menyimpan daftar mahasiswa per kelas (roster) tanpa akun pengguna.",
        "pk": "id",
        "jumlah": "507 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik pendaftaran."),
            ("kelas_id", "bigint unsigned", "Tidak", "FK", "—", "Relasi ke kelas."),
            ("nim", "varchar(32)", "Tidak", "MUL", "—", "NIM mahasiswa."),
            ("nama", "varchar(255)", "Ya", "—", "NULL", "Nama mahasiswa pada roster."),
            ("terdaftar_pada", "timestamp", "Ya", "—", "NULL", "Waktu pendaftaran."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "import_batches",
        "desc": "Mencatat setiap proses impor log beserta statistik hasil dan statusnya.",
        "pk": "id",
        "jumlah": "3 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik batch."),
            ("admin_id", "bigint unsigned", "Tidak", "FK", "—", "Admin yang mengimpor."),
            ("nama_file", "varchar(255)", "Tidak", "—", "—", "Nama berkas asli."),
            ("path", "varchar(255)", "Ya", "—", "NULL", "Lokasi berkas."),
            ("kode_mata_kuliah", "varchar(32)", "Ya", "MUL", "NULL", "Kode mata kuliah batch."),
            ("nama_mata_kuliah", "varchar(255)", "Ya", "—", "NULL", "Nama mata kuliah batch."),
            ("periode", "varchar(16)", "Ya", "MUL", "NULL", "Periode log."),
            ("tahun_akademik", "varchar(16)", "Ya", "—", "NULL", "Konteks tahun ajaran yang dipilih Admin saat upload."),
            ("semester_label", "varchar(16)", "Ya", "—", "NULL", "Konteks semester (1–8) yang dipilih Admin saat upload."),
            ("jumlah_baris", "int unsigned", "Tidak", "—", "0", "Jumlah baris berkas."),
            ("jumlah_berhasil", "int unsigned", "Tidak", "—", "0", "Baris tersimpan."),
            ("jumlah_duplikat", "int unsigned", "Tidak", "—", "0", "Baris duplikat."),
            ("jumlah_gagal", "int unsigned", "Tidak", "—", "0", "Baris gagal."),
            ("jumlah_terkenal", "int unsigned", "Tidak", "—", "0", "Baris dengan pelaku dikenali."),
            ("jumlah_tak_dikenal", "int unsigned", "Tidak", "—", "0", "Baris dengan pelaku tak dikenal."),
            ("status", "enum", "Tidak", "MUL", "menunggu", "menunggu, diproses, berhasil, gagal."),
            ("pesan", "text", "Ya", "—", "NULL", "Pesan kesalahan atau ringkasan."),
            ("started_at", "timestamp", "Ya", "—", "NULL", "Waktu mulai."),
            ("finished_at", "timestamp", "Ya", "—", "NULL", "Waktu selesai."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "log_aktivitas",
        "desc": "Menyimpan kejadian LMS yang telah dinormalisasi dan bebas duplikasi.",
        "pk": "id",
        "jumlah": "131.188 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik kejadian."),
            ("import_batch_id", "bigint unsigned", "Tidak", "FK", "—", "Batch asal baris."),
            ("occurred_at", "datetime", "Tidak", "MUL", "—", "Waktu kejadian."),
            ("actor_name", "varchar(255)", "Tidak", "—", "—", "Nama pelaku."),
            ("actor_identifier", "varchar(32)", "Ya", "MUL", "NULL", "Identitas pelaku pada LMS."),
            ("actor_role", "enum", "Tidak", "MUL", "tak_diketahui", "Peran pelaku hasil pencocokan."),
            ("actor_user_id", "bigint unsigned", "Ya", "MUL", "NULL", "Akun pengguna bila dikenali."),
            ("target_name", "varchar(255)", "Ya", "—", "NULL", "Nama sasaran kejadian."),
            ("target_identifier", "varchar(32)", "Ya", "MUL", "NULL", "Identitas sasaran."),
            ("target_user_id", "bigint unsigned", "Ya", "—", "NULL", "Akun sasaran bila ada."),
            ("context_type", "varchar(64)", "Ya", "MUL", "NULL", "Jenis konteks."),
            ("context_name", "varchar(255)", "Ya", "—", "NULL", "Nama konteks."),
            ("component", "varchar(64)", "Ya", "MUL", "NULL", "Komponen Moodle."),
            ("event_name", "varchar(255)", "Tidak", "MUL", "—", "Nama kejadian."),
            ("description", "text", "Ya", "—", "NULL", "Deskripsi kejadian."),
            ("origin", "varchar(32)", "Ya", "—", "NULL", "Asal kejadian."),
            ("kode_mata_kuliah", "varchar(32)", "Ya", "MUL", "NULL", "Kode mata kuliah."),
            ("nama_mata_kuliah", "varchar(255)", "Ya", "—", "NULL", "Nama mata kuliah."),
            ("periode", "varchar(16)", "Ya", "MUL", "NULL", "Periode log."),
            ("sidik_jari", "char(32)", "Tidak", "UNI", "—", "Hash unik pencegah duplikasi."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "log_import_errors",
        "desc": "Menyimpan baris atau kolom yang ditolak saat impor.",
        "pk": "id",
        "jumlah": "0 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik kesalahan."),
            ("import_batch_id", "bigint unsigned", "Tidak", "FK", "—", "Batch asal kesalahan."),
            ("nomor_baris", "int unsigned", "Ya", "—", "NULL", "Nomor baris pada berkas."),
            ("kolom", "varchar(64)", "Ya", "—", "NULL", "Nama kolom bermasalah."),
            ("kode_error", "varchar(64)", "Ya", "MUL", "NULL", "Kode kesalahan."),
            ("pesan", "text", "Tidak", "—", "—", "Penjelasan kesalahan."),
            ("nilai_asal", "varchar(255)", "Ya", "—", "NULL", "Nilai asli yang ditolak."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "hasil_analitik",
        "desc": "Menyimpan satu baris hasil analitik per mahasiswa, mata kuliah, dan periode.",
        "pk": "id",
        "jumlah": "507 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik hasil."),
            ("kode_mata_kuliah", "varchar(32)", "Tidak", "MUL", "—", "Kode mata kuliah."),
            ("periode_awal", "varchar(7)", "Tidak", "—", "—", "Awal periode (YYYY-MM)."),
            ("periode_akhir", "varchar(7)", "Tidak", "—", "—", "Akhir periode (YYYY-MM)."),
            ("nim", "varchar(32)", "Tidak", "—", "—", "NIM mahasiswa."),
            ("engagement_rate", "decimal(8,6)", "Ya", "—", "NULL", "Nilai engagement 0–1."),
            ("komponen", "json", "Ya", "—", "NULL", "Rincian empat komponen engagement."),
            ("cluster_label", "varchar(255)", "Ya", "—", "NULL", "Label klaster K-Means."),
            ("risk_score", "decimal(8,6)", "Ya", "—", "NULL", "Skor risiko 0–1."),
            ("risk_level", "varchar(16)", "Ya", "—", "NULL", "low, medium, atau high."),
            ("batch_id", "bigint unsigned", "Tidak", "—", "—", "Batch sumber (relasi logis)."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "ews_tindak_lanjut",
        "desc": "Menyimpan tindak lanjut Dosen terhadap mahasiswa berisiko.",
        "pk": "id",
        "jumlah": "1 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik tindak lanjut."),
            ("dosen_id", "bigint unsigned", "Tidak", "FK", "—", "Dosen yang menindaklanjuti."),
            ("nim", "varchar(32)", "Tidak", "—", "—", "NIM mahasiswa sasaran."),
            ("kode_mata_kuliah", "varchar(32)", "Ya", "—", "NULL", "Mata kuliah terkait."),
            ("status", "varchar(20)", "Tidak", "—", "belum", "Status tindak lanjut."),
            ("catatan", "text", "Ya", "—", "NULL", "Catatan tindak lanjut."),
            ("ditindaklanjuti_at", "timestamp", "Ya", "—", "NULL", "Waktu tindak lanjut."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
    {
        "nama": "ews_thresholds",
        "desc": "Menyimpan ambang Early Warning System per peran pengguna.",
        "pk": "id",
        "jumlah": "2 baris",
        "cols": [
            ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik ambang."),
            ("role", "varchar(20)", "Tidak", "UNI", "—", "Peran: dosen atau kaprodi."),
            ("perhatian", "decimal(4,3)", "Tidak", "—", "0.400", "Batas minimum status Perhatian."),
            ("at_risk", "decimal(4,3)", "Tidak", "—", "0.650", "Batas minimum status At-Risk."),
            ("updated_by", "bigint unsigned", "Ya", "FK", "NULL", "Pengguna yang terakhir mengubah ambang."),
            ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
            ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
        ],
    },
]

RELATIONS = [
    ("fakultas", "id", "prodis", "fakultas_id", "1 : N", "Fisik", "Satu fakultas menaungi banyak prodi."),
    ("prodis", "id", "mata_kuliahs", "prodi_id", "1 : N", "Fisik", "Satu prodi memiliki banyak mata kuliah."),
    ("prodis", "id", "kelas", "prodi_id", "1 : N", "Fisik", "Satu prodi memiliki banyak kelas."),
    ("prodis", "id", "users", "prodi_id", "1 : N", "Fisik", "Atribut prodi pengguna; bukan dasar otorisasi."),
    ("mata_kuliahs", "id", "kelas", "mata_kuliah_id", "1 : N", "Fisik", "Satu mata kuliah memiliki banyak kelas."),
    ("kelas", "id", "kelas_dosen", "kelas_id", "1 : N", "Fisik", "Satu kelas memiliki banyak penugasan dosen."),
    ("users", "id", "kelas_dosen", "user_id", "1 : N", "Fisik", "Satu dosen dapat ditugaskan pada banyak kelas."),
    ("users", "id", "dosen_mata_kuliah", "user_id", "1 : N", "Fisik", "Satu dosen dapat memiliki izin banyak mata kuliah."),
    ("mata_kuliahs", "id", "dosen_mata_kuliah", "mata_kuliah_id", "1 : N", "Fisik", "Satu mata kuliah dapat diizinkan ke banyak dosen."),
    ("kelas", "id", "kelas_mahasiswa", "kelas_id", "1 : N", "Fisik", "Satu kelas berisi banyak mahasiswa."),
    ("users", "id", "import_batches", "admin_id", "1 : N", "Fisik", "Satu admin dapat melakukan banyak impor."),
    ("import_batches", "id", "log_aktivitas", "import_batch_id", "1 : N", "Fisik", "Satu batch menghasilkan banyak baris log."),
    ("import_batches", "id", "log_import_errors", "import_batch_id", "1 : N", "Fisik", "Satu batch dapat memiliki banyak baris error."),
    ("users", "id", "ews_tindak_lanjut", "dosen_id", "1 : N", "Fisik", "Satu dosen dapat menindaklanjuti banyak mahasiswa."),
    ("users", "id", "ews_thresholds", "updated_by", "1 : N", "Fisik", "Satu pengguna dapat memperbarui ambang EWS; relasi boleh kosong sebelum ambang diubah."),
    ("log_aktivitas", "nim/kode_mk", "hasil_analitik", "nim/kode_mk", "N : 1", "Logis", "Hasil analitik dihubungkan melalui NIM dan kode mata kuliah."),
    ("import_batches", "id", "hasil_analitik", "batch_id", "1 : N", "Logis", "Batch sumber hasil analitik; tanpa foreign key fisik."),
    ("kelas_mahasiswa", "nim", "hasil_analitik", "nim", "1 : N", "Logis", "Identitas mahasiswa dihubungkan melalui NIM."),
    ("hasil_analitik", "nim/kode_mk", "ews_tindak_lanjut", "nim/kode_mk", "1 : N", "Logis", "Tindak lanjut merujuk hasil analitik melalui NIM dan kode mata kuliah."),
]

# ---------------------------------------------------------------------------
# 7.1 Matriks keterunutan
# ---------------------------------------------------------------------------
MATRIKS = [
    ("FRK-01", "UC-01, UC-10", "User, AuthController", "users", "TC-01, TC-02"),
    ("FRK-02", "UC-02, UC-10", "User, AkunController", "users, kelas_dosen, dosen_mata_kuliah", "TC-03, TC-04"),
    ("FRK-03", "UC-02, UC-03", "Kelas, MataKuliah, Prodi", "kelas, mata_kuliahs, prodis, kelas_dosen", "TC-05"),
    ("FRK-04", "UC-01, UC-03, UC-06", "Kelas, User, KelasPolicy", "kelas, users, kelas_dosen", "TC-06"),
    ("FRK-05", "UC-04", "LogCsvImporter, ImportBatch", "import_batches, log_aktivitas", "TC-07"),
    ("FRK-06", "UC-04", "LogCsvImporter, MoodleLogParser", "log_aktivitas, log_import_errors", "TC-08"),
    ("FRK-07", "UC-04, UC-05", "ImportBatch, LogImportError", "import_batches, log_import_errors", "TC-09"),
    ("FRK-08", "UC-11", "StatistikKelas, AnalyticsService", "log_aktivitas, hasil_analitik", "TC-10"),
    ("FRK-09", "UC-11", "AnalyticsService", "hasil_analitik, import_batches", "TC-11"),
    ("FRK-10", "UC-06, UC-11", "AnalyticsService, StatistikKelas", "hasil_analitik", "TC-12"),
    ("FRK-11", "UC-07, UC-11", "AnalyticsService, StatistikKelas", "hasil_analitik", "TC-13"),
    ("FRK-12", "UC-07, UC-08", "PenentuStatusEws, EwsThreshold, StatistikKeaktifan, EwsTindakLanjut", "hasil_analitik, ews_tindak_lanjut, ews_thresholds", "TC-14"),
    ("FRK-13", "UC-07", "ThresholdEwsController, EwsThreshold", "ews_thresholds", "TC-15"),
    ("FRK-14", "UC-07", "StatistikKelas, AnalyticsService", "hasil_analitik", "TC-16"),
    ("FRK-15", "UC-06", "StatistikDosen, StatistikKaprodi, StatistikKelas, PemantauanUnggahan", "kelas, log_aktivitas, hasil_analitik", "TC-19"),
    ("FRK-16", "UC-06", "StatistikKelas, StatistikKeaktifan, RekapTugas, PemantauanUnggahan", "kelas, log_aktivitas, import_batches", "TC-20"),
    ("FRK-17", "—", "—", "—", "—"),
    ("FRK-18", "UC-09", "DashboardController, StatistikKelas", "hasil_analitik, ews_tindak_lanjut", "TC-21, TC-22"),
    ("FRK-19", "—", "—", "—", "—"),
]

# ---------------------------------------------------------------------------
# 2.3 Karakteristik pengguna
# ---------------------------------------------------------------------------
USERS = [
    ("Admin", "Pengelola sistem dan data akademik.", "Mengelola akun, penugasan, impor log, dan riwayat import.", "Menengah; terbiasa mengelola berkas dan formulir web."),
    ("Dosen", "Pengampu atau pembantu pada kelas.", "Melihat dashboard kelas dalam cakupannya, menindaklanjuti EWS, mengekspor laporan.", "Menengah; memahami istilah akademik."),
    ("Kaprodi", "Ketua program studi.", "Melihat ringkasan kelas, EWS, aktivitas dosen, dan pemantauan unggahan berdasarkan mata kuliah.", "Menengah; berorientasi pada ringkasan dan tindak lanjut."),
    ("Mahasiswa", "Objek analitik, bukan pengguna aplikasi.", "Tidak memiliki akses; datanya berasal dari log dan roster.", "—"),
    ("Layanan Analytics", "Aktor sistem berupa layanan Python/FastAPI.", "Menghitung engagement, klaster, dan risiko atas permintaan Laravel.", "—"),
]

# ---------------------------------------------------------------------------
# 2.5 Lingkungan implementasi
# ---------------------------------------------------------------------------
ENV_ROWS = [
    ("Sistem operasi", "Windows 11 (pengembangan)", "Dapat dipindahkan ke Linux pada produksi."),
    ("Peramban", "Google Chrome 1366×768 dan 390×844", "Uji kompatibilitas utama."),
    ("Bahasa backend", "PHP 8.5.8", "Menjalankan aplikasi Laravel."),
    ("Framework web", "Laravel 13.35.0", "Routing, autentikasi, ORM, dan antarmuka Blade."),
    ("Basis data", "MySQL 8.4.3", "Basis data `db_analytic`."),
    ("Antarmuka", "Blade, Tailwind CSS 4.3.3, Vite 8", "Komponen tampilan dan bundling aset."),
    ("Bahasa analytics", "Python 3.14.3", "Layanan analitik."),
    ("Framework analytics", "FastAPI 0.143.2", "Kontrak HTTP dan OpenAPI."),
    ("Pustaka ML", "scikit-learn 1.9.1", "K-Means dan evaluasi klaster."),
    ("Pustaka impor", "OpenSpout 4.32", "Membaca berkas XLSX/CSV."),
    ("Pustaka PDF", "DomPDF 3.1.2", "Ekspor laporan PDF."),
    ("Pengujian", "PHPUnit 12.5.39, pytest 9.1.1", "333 test Laravel (331 lulus, 2 gagal pada eksekusi revisi) dan 52 test analytics lulus."),
    ("Layanan lokal", "Laravel `127.0.0.1:8000`, analytics `127.0.0.1:8001`", "Dua proses runtime terpisah."),
]
