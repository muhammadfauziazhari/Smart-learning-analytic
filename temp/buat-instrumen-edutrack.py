# -*- coding: utf-8 -*-
"""Membuat instrumen pengujian produk PBL (kuesioner) EduTrack.

Menghasilkan tiga berkas:
1. Instrumen ... _Fauzi.docx  (US-01, US-03, US-05, US-07, US-09, US-11, US-12)
2. Instrumen ... _Della.docx  (US-02, US-04, US-06, US-08, US-10)
3. Instrumen ....docx         (gabungan keduanya, US-01 s.d. US-12)
Pembagian user story mengikuti RPP PBL IF-3PD-02.
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DIR = Path(r"C:\laragon\www\smart-learning-analytic\docs")

NAVY = RGBColor(0x0B, 0x1B, 0x3D)
ROYAL = RGBColor(0x0F, 0x3C, 0x8A)
GRAY = RGBColor(0x47, 0x55, 0x69)
LIGHT = RGBColor(0x64, 0x74, 0x8B)
HEADER_FILL = "D9E2F3"
SECTION_FILL = "EEF3FB"
GROUP_FILL = "C9D6EE"


# --------------------------------------------------------------------------- util
def set_cell_bg(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def set_col_widths(table, widths_cm):
    table.autofit = False
    for row in table.rows:
        for i, w in enumerate(widths_cm):
            row.cells[i].width = Cm(w)


def cell_text(cell, text, *, bold=False, italic=False, size=10, color=None,
              align=WD_ALIGN_PARAGRAPH.LEFT, symbol=False):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    par = cell.paragraphs[0]
    par.alignment = align
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.line_spacing = 1.0
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if symbol:
        run.font.name = "Segoe UI Symbol"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI Symbol")


def style_table(table):
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False


def add_par(doc, text="", *, bold=False, italic=False, size=11, color=None,
            align=None, before=0, after=6, line=1.15):
    par = doc.add_paragraph()
    if align is not None:
        par.alignment = align
    par.paragraph_format.space_before = Pt(before)
    par.paragraph_format.space_after = Pt(after)
    par.paragraph_format.line_spacing = line
    if text:
        run = par.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
    return par


def add_section_heading(doc, text, *, before=14, after=6):
    par = add_par(doc, text, bold=True, size=12, color=NAVY,
                  before=before, after=after)
    par.paragraph_format.keep_with_next = True
    return par


def add_dotted(doc, lines=2):
    for _ in range(lines):
        add_par(doc, "." * 105, size=10, color=LIGHT, after=0, line=1.0)


def add_likert_table(doc, rows, *, first_no=1):
    """rows: ('group', title) | ('section', title) | ('item', statement)."""
    headers = ["No", "Pernyataan", "STS\n(1)", "TS\n(2)", "N\n(3)", "S\n(4)", "SS\n(5)"]
    table = doc.add_table(rows=1, cols=7)
    style_table(table)
    widths = [1.0, 9.2, 1.46, 1.46, 1.46, 1.46, 1.46]
    hdr = table.rows[0]
    repeat_header(hdr)
    for i, h in enumerate(headers):
        cell_text(hdr.cells[i], h, bold=True, size=9.5,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_bg(hdr.cells[i], HEADER_FILL)

    no = first_no
    for row in rows:
        table_row = table.add_row()
        no_split(table_row)
        cells = table_row.cells
        if row[0] in ("group", "section"):
            merged = cells[0].merge(cells[-1])
            is_group = row[0] == "group"
            cell_text(merged, row[1], bold=True, size=10,
                      color=NAVY if is_group else ROYAL)
            set_cell_bg(merged, GROUP_FILL if is_group else SECTION_FILL)
            for c in merged.paragraphs:
                c.paragraph_format.keep_with_next = True
            continue
        cell_text(cells[0], str(no), size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(cells[1], row[1], size=10)
        for c in cells[2:]:
            cell_text(c, "☐", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, symbol=True)
        no += 1
    set_col_widths(table, widths)
    return table, no


def add_plain_table(doc, headers, rows, widths, *, size=9.5, center_cols=()):
    table = doc.add_table(rows=1, cols=len(headers))
    style_table(table)
    hdr = table.rows[0]
    repeat_header(hdr)
    for i, h in enumerate(headers):
        cell_text(hdr.cells[i], h, bold=True, size=size,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_bg(hdr.cells[i], HEADER_FILL)
    for r in rows:
        tr = table.add_row()
        no_split(tr)
        cells = tr.cells
        for i, val in enumerate(r):
            al = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            cell_text(cells[i], str(val), size=size, align=al)
    set_col_widths(table, widths)
    return table


def add_page_field(par):
    run = par.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " PAGE "
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)
    run.font.size = Pt(9)
    run.font.color.rgb = LIGHT


def add_numpages_field(par):
    run = par.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " NUMPAGES "
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)
    run.font.size = Pt(9)
    run.font.color.rgb = LIGHT


# --------------------------------------------------------------------------- data
USABILITY_ROWS = [
    ("section", "Visibility of System Status"),
    ("item", "Saya tahu kapan data sedang dimuat/dianalisis dan kapan proses unggah atau import selesai."),
    ("section", "Match Between System and the Real World"),
    ("item", "Istilah seperti engagement, EWS, At-Risk, dan Perhatian dijelaskan dengan bahasa yang mudah dipahami."),
    ("section", "User Control and Freedom"),
    ("item", "Saya dapat kembali, membatalkan, atau mengulang tindakan (filter, unggah, ubah threshold) tanpa merasa terjebak."),
    ("section", "Consistency and Standards"),
    ("item", "Tata letak, warna status, dan istilah konsisten di seluruh halaman Admin, Dosen, dan Kaprodi."),
    ("section", "Error Prevention"),
    ("item", "Validasi input mencegah saya menyimpan data yang salah (file log, akun, threshold)."),
    ("section", "Recognition Rather Than Recall"),
    ("item", "Menu, filter, dan status mudah dikenali tanpa harus menghafal."),
    ("section", "Flexibility and Efficiency of Use"),
    ("item", "Saya dapat menyelesaikan tugas umum dengan sedikit langkah dan filter yang membantu."),
    ("section", "Aesthetic and Minimalist Design"),
    ("item", "Tampilan dashboard tidak berlebihan dan fokus pada informasi penting."),
    ("section", "Help Users Recognize, Diagnose, and Recover from Errors"),
    ("item", "Pesan kesalahan menjelaskan penyebab dan cara memperbaikinya."),
    ("section", "Help and Documentation"),
    ("item", "Petunjuk penggunaan dan penjelasan metrik mudah diakses dan jelas."),
]

FAUZI_SECTIONS = [
    ("Modul 1 — Autentikasi, Logout, dan Hak Akses Multi-Role (US-01)", [
        "Saya dapat login dengan akun yang valid dan diarahkan ke dashboard sesuai peran saya (Admin/Dosen/Kaprodi).  [US-01]",
        "Kredensial yang salah ditolak dengan pesan kesalahan yang jelas.  [US-01]",
        "Setelah logout, sesi berakhir dan halaman terproteksi tidak dapat dibuka kembali.  [US-01]",
        "Menu dan halaman di luar peran saya tidak dapat diakses.  [US-01]",
    ]),
    ("Modul 2 — Data Cleaning dan Preprocessing Otomatis (US-03)", [
        "Sistem membersihkan baris duplikat secara otomatis saat impor.  [US-03]",
        "Sistem menangani missing value dan menyeragamkan format timestamp saat impor.  [US-03]",
        "Ringkasan hasil pembersihan (jumlah duplikat, data kosong, data valid) ditampilkan setelah impor.  [US-03]",
        "Data yang tampil setelah pembersihan konsisten dan tidak mengandung duplikat.  [US-03]",
    ]),
    ("Modul 3 — Prediksi Risiko Kegagalan Akademik (US-05)", [
        "Saya dapat melihat estimasi probabilitas risiko kegagalan akademik tiap mahasiswa.  [US-05]",
        "Nilai probabilitas disajikan dengan label atau penjelasan yang mudah dipahami.  [US-05]",
        "Daftar mahasiswa dapat diurutkan sehingga yang paling berisiko mudah ditemukan.  [US-05]",
    ]),
    ("Modul 4 — Insight Pop-up Penyebab Status (US-07)", [
        "Saya dapat mengklik status Warning/At-Risk dan melihat pop-up penjelasan penyebabnya.  [US-07]",
        "Pop-up menyebutkan faktor penyebab yang konkret (mis. login rendah, tugas terlambat, forum minim).  [US-07]",
        "Pop-up mudah ditutup dan dapat dibuka kembali tanpa mengganggu data lain.  [US-07]",
    ]),
    ("Modul 5 — Filter dan Parameter Data (US-09)", [
        "Saya dapat memfilter data berdasarkan rentang tanggal, semester, kelas, dan mata kuliah.  [US-09]",
        "Seluruh grafik dan tabel ikut berubah sesuai filter yang saya terapkan.  [US-09]",
        "Kombinasi filter dapat direset dengan mudah ke tampilan awal.  [US-09]",
    ]),
    ("Modul 6 — Quick Action Notifikasi At-Risk (US-11)", [
        "Saya dapat memicu draf notifikasi atau email pengingat untuk mahasiswa berstatus At-Risk.  [US-11]",
        "Draf notifikasi dapat ditinjau sebelum dikirim.  [US-11]",
        "Status tindak lanjut mahasiswa tercatat setelah aksi notifikasi dilakukan.  [US-11]",
    ]),
    ("Modul 7 — Export Laporan Analitik PDF/Excel (US-12)", [
        "Saya dapat mengunduh ringkasan laporan analitik dan daftar status EWS dalam format PDF/Excel.  [US-12]",
        "Hasil ekspor sesuai dengan filter dan data yang tampil di dashboard.  [US-12]",
        "File hasil ekspor mudah dibuka dan informasinya terbaca dengan baik.  [US-12]",
    ]),
]

DELLA_SECTIONS = [
    ("Modul 1 — Import File Log LMS (US-02)", [
        "Saya dapat mengunggah file log LMS berformat CSV/XLSX dengan mudah.  [US-02]",
        "Sistem menampilkan pratinjau atau validasi kolom sebelum data disimpan.  [US-02]",
        "File dengan format atau kolom yang tidak valid ditolak dengan pesan kesalahan yang jelas.  [US-02]",
        "Riwayat impor menampilkan nama file, waktu, jumlah baris, dan status impor.  [US-02]",
    ]),
    ("Modul 2 — Dashboard Dosen Dasar dan Kluster Mahasiswa (US-04)", [
        "Saya dapat melihat keaktifan kelas secara ringkas pada dashboard Dosen.  [US-04]",
        "Grafik kluster mahasiswa (High/Moderate/At-Risk) tampil berdasarkan hasil K-Means.  [US-04]",
        "Jumlah mahasiswa pada tiap kluster konsisten dengan daftar mahasiswa yang ditampilkan.  [US-04]",
    ]),
    ("Modul 3 — Status EWS dan Threshold Konfigurasi (US-06)", [
        "Mahasiswa otomatis diberi status Active, Warning, atau At-Risk sesuai threshold yang berlaku.  [US-06]",
        "Dosen dan Kaprodi dapat mengatur nilai threshold status EWS.  [US-06]",
        "Perubahan threshold langsung memengaruhi status mahasiswa pada tampilan.  [US-06]",
    ]),
    ("Modul 4 — Matriks Materi dan Tabel EWS Dosen (US-08)", [
        "Saya dapat melihat matriks materi/tugas untuk memantau keterlibatan per materi.  [US-08]",
        "Tabel EWS menampilkan status mahasiswa pada mata kuliah yang saya ampu.  [US-08]",
        "Data yang tampil hanya mencakup mata kuliah/kelas yang menjadi cakupan akses saya.  [US-08]",
    ]),
    ("Modul 5 — Dashboard Makro Kaprodi (US-10)", [
        "Saya dapat melihat ringkasan performa pengajaran dosen dalam satu dashboard.  [US-10]",
        "Saya dapat melihat ringkasan kondisi mahasiswa program studi.  [US-10]",
        "Kaprodi dapat melihat data seluruh dosen pada program studinya.  [US-10]",
        "Menu dan halaman khusus Admin tidak dapat diakses oleh Kaprodi.  [US-10]",
    ]),
]

FAUZI_SCENARIO = [
    ["Admin",
     "1. Login sebagai Admin, lalu logout dan login kembali.\n"
     "2. Coba akses halaman di luar peran (mis. halaman Dosen).\n"
     "3. Unggah file log LMS yang berisi baris duplikat dan data kosong.\n"
     "4. Periksa ringkasan hasil pembersihan setelah impor.",
     "Login/logout berjalan; akses di luar peran ditolak; ringkasan "
     "pembersihan (duplikat, missing value, format waktu) tampil."],
    ["Dosen",
     "1. Login sebagai Dosen, buka dashboard dan halaman EWS.\n"
     "2. Lihat probabilitas risiko tiap mahasiswa.\n"
     "3. Klik status Warning/At-Risk untuk membuka pop-up penyebab.\n"
     "4. Terapkan filter tanggal, semester, kelas, dan mata kuliah.\n"
     "5. Picu draf notifikasi At-Risk, lalu ekspor laporan PDF/Excel.",
     "Probabilitas risiko dan pop-up penyebab tampil; grafik/tabel "
     "mengikuti filter; draf notifikasi dan hasil ekspor sesuai data."],
    ["Kaprodi",
     "1. Login sebagai Kaprodi dan pastikan menu Admin tidak dapat diakses.\n"
     "2. Terapkan filter data prodi.\n"
     "3. Picu draf notifikasi untuk mahasiswa At-Risk.\n"
     "4. Ekspor laporan analitik PDF/Excel.",
     "Akses sesuai peran; filter bekerja; notifikasi dan laporan "
     "tersedia sesuai cakupan prodi."],
]

DELLA_SCENARIO = [
    ["Admin",
     "1. Login sebagai Admin, buka menu Upload Log.\n"
     "2. Unggah file log LMS valid (CSV/XLSX) dan periksa pratinjau.\n"
     "3. Unggah file dengan kolom tidak sesuai untuk melihat pesan error.\n"
     "4. Buka riwayat impor dan periksa detail batch.",
     "File valid tersimpan dengan ringkasan impor; file tidak valid "
     "ditolak dengan pesan jelas; riwayat menampilkan detail batch."],
    ["Dosen",
     "1. Login sebagai Dosen dan buka dashboard.\n"
     "2. Periksa keaktifan kelas dan grafik kluster High/Moderate/At-Risk.\n"
     "3. Buka halaman EWS, lalu ubah threshold status.\n"
     "4. Periksa matriks materi/tugas dan tabel EWS mahasiswa.\n"
     "5. Pastikan hanya mata kuliah yang diampu yang tampil.",
     "Kluster dan keaktifan tampil; perubahan threshold mengubah status; "
     "matriks dan tabel EWS hanya memuat kelas yang diampu."],
    ["Kaprodi",
     "1. Login sebagai Kaprodi dan buka dashboard makro.\n"
     "2. Periksa ringkasan performa dosen dan mahasiswa prodi.\n"
     "3. Ubah threshold EWS dan periksa perubahan status.\n"
     "4. Pastikan menu Admin tidak dapat diakses.",
     "Ringkasan prodi tampil; threshold berfungsi; menu Admin "
     "tidak dapat diakses Kaprodi."],
]

COMBINED_SCENARIO = [
    ["Admin",
     "1. Login sebagai Admin, logout, lalu login kembali.\n"
     "2. Coba akses halaman Dosen untuk menguji pembatasan peran.\n"
     "3. Unggah file log tidak valid (kolom tidak sesuai), lalu file valid "
     "yang berisi duplikat dan data kosong.\n"
     "4. Periksa ringkasan pembersihan dan detail riwayat impor.",
     "Akses sesuai peran; file tidak valid ditolak dengan pesan jelas; "
     "file valid tersimpan dengan ringkasan pembersihan; riwayat impor "
     "menampilkan detail batch."],
    ["Dosen",
     "1. Buka dashboard: periksa keaktifan kelas dan grafik kluster "
     "High/Moderate/At-Risk.\n"
     "2. Lihat probabilitas risiko, lalu klik status Warning/At-Risk "
     "untuk membuka pop-up penyebab.\n"
     "3. Terapkan filter tanggal, semester, kelas, dan mata kuliah.\n"
     "4. Ubah threshold EWS dan periksa perubahan status.\n"
     "5. Periksa matriks materi/tugas dan tabel EWS; pastikan hanya kelas "
     "yang diampu yang tampil.\n"
     "6. Picu draf notifikasi At-Risk, lalu ekspor laporan PDF/Excel.",
     "Kluster, probabilitas risiko, dan pop-up penyebab tampil; filter "
     "mengubah grafik/tabel; threshold mengubah status; data terbatas pada "
     "kelas yang diampu; notifikasi dan hasil ekspor sesuai data."],
    ["Kaprodi",
     "1. Buka dashboard makro: periksa performa dosen dan ringkasan "
     "mahasiswa prodi.\n"
     "2. Pastikan data seluruh dosen prodi tampil dan menu Admin tidak "
     "dapat diakses.\n"
     "3. Terapkan filter, lalu ubah threshold EWS.\n"
     "4. Picu draf notifikasi dan ekspor laporan PDF/Excel.",
     "Ringkasan prodi tampil; akses sesuai peran; filter dan threshold "
     "bekerja; notifikasi dan laporan tersedia sesuai cakupan prodi."],
]

FAUZI_QUESTIONS = [
    "Informasi risiko atau insight apa yang paling membantu Anda mengambil keputusan?",
    "Kendala apa yang Anda alami saat login, memfilter data, atau mengekspor laporan?",
    "Apakah penjelasan penyebab status Warning/At-Risk sudah cukup jelas? Bagian mana yang perlu diperbaiki?",
    "Saran perbaikan apa yang Anda usulkan untuk fitur-fitur yang Anda uji?",
]

DELLA_QUESTIONS = [
    "Informasi kluster, status EWS, atau ringkasan prodi apa yang paling membantu Anda?",
    "Kendala apa yang Anda alami saat mengunggah log atau membaca matriks materi?",
    "Apakah grafik kluster dan tabel EWS mudah dipahami? Bagian mana yang perlu diperbaiki?",
    "Saran perbaikan apa yang Anda usulkan untuk fitur-fitur yang Anda uji?",
]

COMBINED_QUESTIONS = [
    "Fitur atau informasi apa yang paling membantu Anda memahami kondisi pembelajaran mahasiswa?",
    "Kendala apa yang Anda alami saat mengunggah log, membaca dashboard, atau menindaklanjuti mahasiswa berisiko?",
    "Apakah penjelasan penyebab status Warning/At-Risk dan grafik kluster mudah dipahami? Bagian mana yang perlu diperbaiki?",
    "Apakah filter, pengaturan threshold, dan ekspor laporan bekerja sesuai kebutuhan Anda?",
    "Saran perbaikan apa yang Anda usulkan untuk EduTrack?",
]


# --------------------------------------------------------------------------- configs
def person_config(slug, name, nim, us_short, modules, coverage, sections,
                  scenario, questions):
    return {
        "slug": slug,
        "names": name + " (" + nim + ")",
        "team_line": "Tim PBL Smart Learning Analytics (EduTrack) — Kelas IF3D Pagi AI",
        "focus": "Fokus: " + modules,
        "foot": name,
        "us_short": us_short,
        "coverage": coverage,
        "sections": sections,
        "scenario": scenario,
        "questions": questions,
        "author": name,
        "title": "Instrumen Pengujian Produk PBL (Kuesioner) — EduTrack — " + name,
        "subject": "Smart Learning Analytics EduTrack — " + us_short,
        "closing_note": "Instrumen ini melengkapi instrumen rekan satu tim. Gunakan "
                        "butir fungsionalitas sesuai modul yang diuji dan pertahankan Bagian C–E.",
    }


PUAN = person_config(
    "Fauzi", "M. Fauzi Azhari", "3312501066",
    "US-01, US-03, US-05, US-07, US-09, US-11, US-12",
    "Autentikasi & Hak Akses, Data Cleaning, Prediksi Risiko, Insight Penyebab, "
    "Filter Data, Notifikasi At-Risk, Ekspor Laporan",
    "US-01 Login, Logout, dan Hak Akses Multi-Role; US-03 Data Cleaning dan "
    "Preprocessing Otomatis; US-05 Prediksi Risiko Kegagalan Akademik; "
    "US-07 Insight Pop-up Penyebab Status; US-09 Filter dan Parameter Data; "
    "US-11 Quick Action Notifikasi At-Risk; US-12 Export Laporan Analitik PDF/Excel.",
    FAUZI_SECTIONS, FAUZI_SCENARIO, FAUZI_QUESTIONS,
)

DELLA = person_config(
    "Della", "Della Reska Damayanti", "................",
    "US-02, US-04, US-06, US-08, US-10",
    "Import Log LMS, Dashboard Dosen & Kluster, Status EWS & Threshold, "
    "Matriks Materi & Tabel EWS, Dashboard Makro Kaprodi",
    "US-02 Import File Log LMS; US-04 Dashboard Dosen Dasar dan Kluster "
    "Mahasiswa; US-06 Status EWS dan Threshold Konfigurasi; US-08 Matriks "
    "Materi dan Tabel EWS Dosen; US-10 Dashboard Makro Kaprodi.",
    DELLA_SECTIONS, DELLA_SCENARIO, DELLA_QUESTIONS,
)

COMBINED = {
    "slug": None,
    "names": "M. Fauzi Azhari (3312501066)  ·  Della Reska Damayanti (................)",
    "team_line": "Tim PBL Smart Learning Analytics (EduTrack) — Kelas IF3D Pagi AI",
    "focus": "Cakupan: US-01 s.d. US-12 — Autentikasi & Hak Akses, Import & Cleaning Log, "
             "Dashboard & Kluster, Risiko & EWS, Filter, Tindak Lanjut, dan Laporan",
    "foot": "Tim PBL Smart Learning Analytics",
    "us_short": "US-01 s.d. US-12",
    "coverage": "US-01 Login, Logout, dan Hak Akses Multi-Role; US-02 Import File Log LMS; "
                "US-03 Data Cleaning dan Preprocessing Otomatis; US-04 Dashboard Dosen Dasar "
                "dan Kluster Mahasiswa; US-05 Prediksi Risiko Kegagalan Akademik; US-06 Status "
                "EWS dan Threshold Konfigurasi; US-07 Insight Pop-up Penyebab Status; US-08 "
                "Matriks Materi dan Tabel EWS Dosen; US-09 Filter dan Parameter Data; US-10 "
                "Dashboard Makro Kaprodi; US-11 Quick Action Notifikasi At-Risk; US-12 Export "
                "Laporan Analitik PDF/Excel.",
    "sections": [
        ("group", "A. Fitur tanggung jawab M. Fauzi Azhari — US-01, US-03, US-05, US-07, "
                  "US-09, US-11, US-12"),
        *FAUZI_SECTIONS,
        ("group", "B. Fitur tanggung jawab Della Reska Damayanti — US-02, US-04, US-06, "
                  "US-08, US-10"),
        *DELLA_SECTIONS,
    ],
    "scenario": COMBINED_SCENARIO,
    "questions": COMBINED_QUESTIONS,
    "author": "M. Fauzi Azhari & Della Reska Damayanti",
    "title": "Instrumen Pengujian Produk PBL (Kuesioner) — EduTrack",
    "subject": "Smart Learning Analytics EduTrack — US-01 s.d. US-12",
    "closing_note": "Instrumen gabungan ini mencakup seluruh user story US-01 s.d. US-12. "
                    "Butir pada kelompok A dan B dapat dinilai terpisah sesuai penanggung jawabnya.",
}


# --------------------------------------------------------------------------- build
def build(cfg):
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.59)
    sec.page_height = Cm(27.94)
    for attr in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, attr, Cm(2.0))

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    footer = sec.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("Instrumen Pengujian Produk PBL — EduTrack  ·  " + cfg["foot"] + "  ·  Halaman ")
    fr.font.size = Pt(9); fr.font.color.rgb = LIGHT
    add_page_field(fp)
    fr2 = fp.add_run(" dari "); fr2.font.size = Pt(9); fr2.font.color.rgb = LIGHT
    add_numpages_field(fp)

    doc.core_properties.title = cfg["title"]
    doc.core_properties.author = cfg["author"]
    doc.core_properties.subject = cfg["subject"]

    # cover
    add_par(doc, "INSTRUMEN PENGUJIAN PRODUK PBL (KUESIONER)", bold=True, size=14,
            align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
    add_par(doc, "Aplikasi Smart Learning Analytics — EduTrack", bold=True, size=12,
            align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    add_par(doc, cfg["focus"],
            bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    add_par(doc, cfg["names"], size=11,
            align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    add_par(doc, cfg["team_line"], size=10,
            color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    add_par(doc, "Mata kuliah IF318 Statistika — Politeknik Negeri Batam",
            size=10, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)

    # rancangan
    add_section_heading(doc, "Rancangan Pengujian", before=2, after=6)
    add_plain_table(
        doc,
        ["Aspek", "Rancangan"],
        [
            ["Tujuan",
             "Mengukur ketercapaian acceptance criteria (fungsionalitas) dan tingkat kegunaan "
             "(usability) EduTrack pada alur kerja Admin, Dosen, dan Kaprodi."],
            ["Metode",
             "Kuesioner tertutup skala Likert 5 poin: butir fungsionalitas per user story "
             "(" + cfg["us_short"] + ") dan 10 heuristik Nielsen, ditambah pertanyaan "
             "terbuka. Dilengkapi pengamatan tugas (task-based observation) dan wawancara "
             "singkat opsional."],
            ["Responden",
             "Minimal 15 orang per kelompok pengguna (Admin, Dosen, Kaprodi), dipilih secara "
             "purposive sesuai peran. Bila hanya tersedia satu kelompok, utamakan Dosen dan "
             "Kaprodi sebagai pengguna utama dashboard."],
            ["Prosedur",
             "Pengantar dan penjelasan tujuan → responden login sesuai peran → menjalankan "
             "skenario tugas → mengisi kuesioner → wawancara singkat (opsional)."],
            ["Skenario tugas",
             "Lihat Lampiran. Responden menjalankan skenario sesuai peran sebelum mengisi "
             "Bagian B dan C."],
            ["Analisis",
             "Rata-rata (mean) per butir dan per aspek dengan skala 1–5, persentase jawaban "
             "setuju, skor SUS (0–100) bila digunakan, dan analisis tema jawaban terbuka."],
        ],
        [3.4, 14.2],
        size=9.5,
    )

    add_par(doc, "", after=2)
    add_par(doc,
            "Catatan: instrumen ini menguji fitur yang sudah tersedia pada prototipe. "
            "Fitur yang belum tersedia saat pengujian tidak dinilai dan dicatat pada bagian saran.",
            italic=True, size=9, color=GRAY, after=0)

    doc.add_page_break()

    # kuesioner
    add_par(doc, "KUESIONER", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    add_par(doc, "Yth. Responden,", after=6)
    add_par(doc,
            "Kami adalah Tim Project Based Learning (PBL) Program Studi D3 Informatika, "
            "Politeknik Negeri Batam, yang sedang mengembangkan EduTrack, aplikasi Smart "
            "Learning Analytics berbasis log LMS. EduTrack mengubah log aktivitas Moodle "
            "menjadi informasi engagement, klaster pola belajar, skor risiko, dan status "
            "Early Warning System (EWS) untuk membantu Dosen dan Kaprodi mengambil keputusan "
            "lebih dini.", after=6)
    add_par(doc, "Cakupan pengujian: " + cfg["coverage"], after=6)
    add_par(doc,
            "Kuesioner ini menilai fungsionalitas dan kegunaan (usability) aplikasi. Mohon "
            "coba aplikasi terlebih dahulu sesuai skenario, lalu beri tanda (✓) pada satu "
            "pilihan untuk setiap pernyataan. Tidak ada jawaban benar atau salah. Seluruh "
            "jawaban dijaga kerahasiaannya dan hanya digunakan untuk kepentingan "
            "penelitian/pengembangan. Keterangan skala: STS = Sangat Tidak Setuju, "
            "TS = Tidak Setuju, N = Netral, S = Setuju, SS = Sangat Setuju. Aplikasi masih "
            "berupa prototipe; fitur yang belum tersedia saat pengujian cukup diberi tanda "
            "“-” dan dicatat pada bagian saran.", after=10)

    # A
    add_section_heading(doc, "Bagian A. Informasi Demografis", before=4)
    for line in [
        "Jenis Kelamin:   ☐ Laki-laki    ☐ Perempuan",
        "Usia:   ☐ < 20 tahun    ☐ 20–29 tahun    ☐ 30–39 tahun    ☐ ≥ 40 tahun",
        "Peran responden:   ☐ Admin    ☐ Dosen    ☐ Kaprodi",
        "Pengalaman menggunakan LMS (Moodle/Edlink):   ☐ Tidak pernah    ☐ < 1 tahun    ☐ 1–3 tahun    ☐ > 3 tahun",
        "Pengalaman dengan dashboard analitik/EWS:   ☐ Tidak pernah    ☐ Sedikit    ☐ Cukup paham    ☐ Mahir",
        "Frekuensi membuka EduTrack:   ☐ Baru pertama kali    ☐ 1–3 kali    ☐ 4–10 kali    ☐ > 10 kali",
    ]:
        add_par(doc, line, size=10.5, after=3)

    # B
    add_section_heading(doc, "Bagian B. Fungsionalitas — " + cfg["us_short"])
    add_par(doc,
            "Cakupan: kesesuaian fitur dengan acceptance criteria tiap user story. "
            "Beri tanda centang pada salah satu kolom skala.",
            italic=True, size=9.5, color=GRAY, after=6)

    rows = []
    for entry in cfg["sections"]:
        if entry[0] in ("group", "section"):
            rows.append((entry[0], entry[1]))
        else:
            title, items = entry
            rows.append(("section", title))
            for it in items:
                rows.append(("item", it))
    _, next_no = add_likert_table(doc, rows)

    # C
    doc.add_page_break()
    add_section_heading(doc, "Bagian C. Usability (10 Heuristik Nielsen)", before=0)
    add_par(doc,
            "Cakupan: kemudahan penggunaan lintas halaman Admin, Dosen, dan Kaprodi.",
            italic=True, size=9.5, color=GRAY, after=6)
    add_likert_table(doc, USABILITY_ROWS, first_no=next_no)

    # D
    doc.add_page_break()
    add_section_heading(doc, "Bagian D. Pertanyaan Terbuka", before=0)
    for i, q in enumerate(cfg["questions"], start=1):
        add_par(doc, f"{i}. {q}", size=10.5, after=1)
        add_dotted(doc, 2)

    # E
    add_section_heading(doc, "Bagian E. Penutup", before=12)
    add_par(doc,
            "Terima kasih atas waktu dan partisipasi Anda. Masukan Anda sangat berharga untuk "
            "meningkatkan kualitas EduTrack agar sesuai dengan kebutuhan pengguna. Jika ada "
            "saran tambahan, silakan tuliskan di bawah ini:", after=4)
    add_dotted(doc, 3)

    # skoring
    add_section_heading(doc, "Pedoman Skoring (untuk peneliti)")
    for line in [
        "Skor Likert: STS = 1, TS = 2, N = 3, S = 4, SS = 5.",
        "Interpretasi rata-rata butir/aspek: 1,00–1,80 sangat kurang; 1,81–2,60 kurang; "
        "2,61–3,40 cukup; 3,41–4,20 baik; 4,21–5,00 sangat baik.",
        "Persentase persetujuan = (jumlah jawaban S + SS) ÷ jumlah responden × 100%.",
        "Butir yang dijawab “-” tidak dihitung; catat sebagai fitur yang belum tersedia.",
        "Bila instrumen diuji cobakan, hitung reliabilitas internal (Cronbach’s alpha); "
        "nilai ≥ 0,70 dianggap cukup baik untuk penelitian eksploratif.",
    ]:
        par = doc.add_paragraph(style="List Bullet")
        par.paragraph_format.space_after = Pt(3)
        run = par.add_run(line)
        run.font.size = Pt(10)

    # lampiran
    doc.add_page_break()
    add_section_heading(doc, "Lampiran. Skenario Tugas per Peran", before=0)
    add_par(doc,
            "Responden menjalankan skenario berikut sebelum mengisi Bagian B dan C. "
            "Penguji mencatat apakah setiap langkah berhasil, menemui error, atau memerlukan bantuan.",
            italic=True, size=9.5, color=GRAY, after=6)

    add_plain_table(
        doc,
        ["Peran", "Skenario Tugas", "Kriteria Berhasil"],
        cfg["scenario"],
        [2.2, 9.0, 6.4],
        size=9.5,
    )

    add_par(doc, "", after=2)
    add_par(doc, cfg["closing_note"], italic=True, size=9, color=GRAY, after=0)

    name = ("Instrumen_Pengujian_Produk_PBL_EduTrack"
            + ("_" + cfg["slug"] if cfg["slug"] else "") + ".docx")
    out = OUT_DIR / name
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    print("OK ->", out)


for cfg in (PUAN, DELLA, COMBINED):
    import sys
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else None
    if arg == "combined" and cfg["slug"] is not None:
        continue
    if arg in ("fauzi", "della") and (cfg["slug"] or "").lower() != arg:
        continue
    build(cfg)
