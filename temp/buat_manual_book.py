# -*- coding: utf-8 -*-
"""Menyusun Manual Book Smart Learning Analytics (EduTrack) sesuai template resmi,
lengkap dengan tangkapan layar setiap menu sidebar untuk Admin, Dosen, dan Kaprodi.

Keluaran:
    docs/Manual_Book_Smart_Learning_Analytics_EduTrack.docx
"""
from __future__ import annotations

from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SHOT = ROOT / "docs" / "manual-book-screenshots"
OUT_DOCX = ROOT / "docs" / "Manual_Book_Smart_Learning_Analytics_EduTrack.docx"

NAVY_HEX = "0B1B3D"
AMBER_HEX = "EBA83A"
CREAM_HEX = "FDF6E9"
BORDER_HEX = "CBD5E1"

NAVY_RGB = RGBColor(0x0B, 0x1B, 0x3D)
AMBER_RGB = RGBColor(0xC4, 0x7F, 0x0A)
AMBER_BRIGHT_RGB = RGBColor(0xEB, 0xA8, 0x3A)
TEXT_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.3)
sec.right_margin = Cm(2.3)
sec.header_distance = Cm(1.1)
sec.footer_distance = Cm(1.1)
sec.different_first_page_header_footer = True

CONTENT_W = 16.4  # 21.0 - 2.3 - 2.3


# ---------------------------------------------------------------------------
# Utilitas XML & gaya
# ---------------------------------------------------------------------------
def _set_rfonts(el, name=FONT):
    rpr = el.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(attr), name)


def _shd(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _cell_margins(cell, top=80, bottom=80, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def _set_table_borders(table, color=BORDER_HEX, sz=4, none=False):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        if none:
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def _set_table_widths(table, widths_cm: list[float]):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
    tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)

    grid = table._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths_cm):
            gc.set(qn("w:w"), str(int(widths_cm[i] * 567)))
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            if i < len(widths_cm):
                cell.width = Cm(widths_cm[i])


def _p_bottom_border(par, color_hex=AMBER_HEX, sz=18):
    pPr = par._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:pBdr")):
        pPr.remove(old)
    pBdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single")
    bot.set(qn("w:sz"), str(sz))
    bot.set(qn("w:space"), "4")
    bot.set(qn("w:color"), color_hex)
    pBdr.append(bot)
    pPr.append(pBdr)


def _p_left_accent(par, color_hex=AMBER_HEX, sz=24):
    pPr = par._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:pBdr")):
        pPr.remove(old)
    pBdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(sz))
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color_hex)
    pBdr.append(left)
    pPr.append(pBdr)


def _add_field(par, instr: str, placeholder="1", size=9.5, color=TEXT_RGB):
    run = par.add_run()
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.color.rgb = color
    for ftype in ("begin", "separate", "end"):
        if ftype == "separate":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {instr} "
            run._r.append(it)
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), ftype)
        run._r.append(el)
        if ftype == "separate":
            t = OxmlElement("w:t")
            t.text = placeholder
            run._r.append(t)


#Konfigurasi gaya bawaan
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(10.5)
normal.font.color.rgb = TEXT_RGB
_set_rfonts(normal.element)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.15

for lvl, sz, before, after, pb in (
    ("Heading 1", 15, 0, 8, True),
    ("Heading 2", 12, 10, 4, False),
):
    st = doc.styles[lvl]
    st.font.name = FONT
    st.font.size = Pt(sz)
    st.font.bold = True
    st.font.color.rgb = NAVY_RGB
    _set_rfonts(st.element)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.page_break_before = pb

for _toc_name, _bold in (("toc 1", True), ("toc 2", False)):
    try:
        _st = doc.styles[_toc_name]
    except KeyError:
        _st = doc.styles.add_style(_toc_name, 1)
    _st.base_style = doc.styles["Normal"]
    _st.font.name = FONT
    _st.font.size = Pt(10.5)
    _st.font.bold = _bold
    _st.font.color.rgb = NAVY_RGB if _bold else TEXT_RGB
    _set_rfonts(_st.element)
    _st.paragraph_format.space_before = Pt(2 if _bold else 0)
    _st.paragraph_format.space_after = Pt(2)
    _st.paragraph_format.line_spacing = 1.05


# ---------------------------------------------------------------------------
# Header & Footer
# ---------------------------------------------------------------------------
hdr = sec.header
hp = hdr.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hp.paragraph_format.space_after = Pt(4)
r_hdr = hp.add_run("Manual Book  |  Smart Learning Analytics (EduTrack)")
r_hdr.font.name = FONT
r_hdr.font.size = Pt(9)
r_hdr.font.color.rgb = MUTED_RGB
_p_bottom_border(hp, AMBER_HEX, sz=12)

ftr = sec.footer
fp = ftr.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
_add_field(fp, "PAGE", "1", size=9.5, color=TEXT_RGB)

for p in sec.first_page_header.paragraphs:
    p.text = ""
for p in sec.first_page_footer.paragraphs:
    p.text = ""


# ---------------------------------------------------------------------------
# Helper konten
# ---------------------------------------------------------------------------
def p_text(text: str, bold=False, italic=False, color=TEXT_RGB, size=10.5, after=5, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.color.rgb = color
    return p


def bab(judul: str):
    p = doc.add_paragraph(judul, style="Heading 1")
    _p_bottom_border(p, AMBER_HEX, sz=18)
    return p


def subbab(judul: str):
    p = doc.add_paragraph(judul, style="Heading 2")
    _p_left_accent(p, AMBER_HEX, sz=24)
    return p


def subjudul_kecil(teks: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(teks)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(10.5)
    r.font.color.rgb = AMBER_RGB
    return p


def langkah(items: list[str]):
    for i, teks in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.55)
        p.paragraph_format.first_line_indent = Cm(-0.45)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.12
        r1 = p.add_run(f"{i}. ")
        r1.bold = True
        r1.font.name = FONT
        r1.font.size = Pt(10.2)
        r1.font.color.rgb = NAVY_RGB
        r2 = p.add_run(teks)
        r2.font.name = FONT
        r2.font.size = Pt(10.2)
        r2.font.color.rgb = TEXT_RGB


def screenshot(filename: str, caption: str, width_cm: float = 15.6):
    path = SHOT / filename
    if not path.exists():
        raise FileNotFoundError(f"Screenshot tidak ditemukan: {path}")

    # Bingkai tipis di sekitar tangkapan layar
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_table_borders(t, BORDER_HEX, sz=6)
    _set_table_widths(t, [width_cm])
    cell = t.cell(0, 0)
    _cell_margins(cell, top=40, bottom=40, left=40, right=40)
    cp = cell.paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after = Pt(0)
    cp.paragraph_format.keep_with_next = True
    cp.add_run().add_picture(str(path), width=Cm(width_cm - 0.25))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(6)
    r = cap.add_run(caption)
    r.italic = True
    r.font.name = FONT
    r.font.size = Pt(9.2)
    r.font.color.rgb = MUTED_RGB


def tabel_berwarna(headers: list[str], rows: list[tuple[str, ...]], widths: list[float]):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_table_borders(t, BORDER_HEX, sz=4)

    hdr_row = t.rows[0]
    for i, h in enumerate(headers):
        c = hdr_row.cells[i]
        _shd(c, NAVY_HEX)
        _cell_margins(c, top=90, bottom=90, left=120, right=120)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = FONT
        r.font.size = Pt(10)
        r.font.color.rgb = WHITE_RGB

    for idx, data in enumerate(rows):
        row = t.add_row()
        fill = CREAM_HEX if idx % 2 == 0 else "FFFFFF"
        for i, val in enumerate(data):
            c = row.cells[i]
            _shd(c, fill)
            _cell_margins(c, top=80, bottom=80, left=120, right=120)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(val)
            r.bold = (i == 0)
            r.font.name = FONT
            r.font.size = Pt(9.8)
            r.font.color.rgb = NAVY_RGB if i == 0 else TEXT_RGB

    _set_table_widths(t, widths)


# ===========================================================================
# HALAMAN SAMPUL (COVER)
# ===========================================================================
# Banner atas Navy
t_top = doc.add_table(rows=1, cols=1)
t_top.alignment = WD_TABLE_ALIGNMENT.CENTER
t_top.autofit = False
_set_table_borders(t_top, none=True)
_set_table_widths(t_top, [CONTENT_W])
c_top = t_top.cell(0, 0)
_shd(c_top, NAVY_HEX)
_cell_margins(c_top, top=420, bottom=420, left=320, right=320)

p1 = c_top.paragraphs[0]
p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p1.paragraph_format.space_after = Pt(6)
r1 = p1.add_run("MANUAL BOOK")
r1.bold = True
r1.font.name = FONT
r1.font.size = Pt(24)
r1.font.color.rgb = AMBER_BRIGHT_RGB

p2 = c_top.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.paragraph_format.space_after = Pt(6)
r2 = p2.add_run("Smart Learning Analytics (EduTrack)")
r2.bold = True
r2.font.name = FONT
r2.font.size = Pt(20)
r2.font.color.rgb = WHITE_RGB

p3 = c_top.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
p3.paragraph_format.space_after = Pt(0)
r3 = p3.add_run("Platform Pemantauan Aktivitas dan Risiko Akademik Mahasiswa Berdasarkan Log LMS")
r3.font.name = FONT
r3.font.size = Pt(11.5)
r3.font.color.rgb = WHITE_RGB

# Garis aksen amber di bawah banner
p_line = doc.add_paragraph()
p_line.paragraph_format.space_before = Pt(6)
p_line.paragraph_format.space_after = Pt(40)
_p_bottom_border(p_line, AMBER_HEX, sz=28)

p_sp = doc.add_paragraph()
p_sp.paragraph_format.space_after = Pt(36)

p_by = doc.add_paragraph()
p_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_by.paragraph_format.space_after = Pt(8)
r_by = p_by.add_run("Disusun oleh:")
r_by.bold = True
r_by.font.name = FONT
r_by.font.size = Pt(11.5)
r_by.font.color.rgb = NAVY_RGB

for nim_nama in (
    "3312501066  —  M. Fauzi Azhari",
    "3312501011  —  Della Reska Damayanti",
    "Kelas IF3D Pagi",
):
    pn = doc.add_paragraph()
    pn.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pn.paragraph_format.space_after = Pt(3)
    rn = pn.add_run(nim_nama)
    rn.font.name = FONT
    rn.font.size = Pt(11)
    rn.font.color.rgb = TEXT_RGB

p_sp2 = doc.add_paragraph()
p_sp2.paragraph_format.space_after = Pt(60)

# Banner bawah Navy
t_bot = doc.add_table(rows=1, cols=1)
t_bot.alignment = WD_TABLE_ALIGNMENT.CENTER
t_bot.autofit = False
_set_table_borders(t_bot, none=True)
_set_table_widths(t_bot, [CONTENT_W])
c_bot = t_bot.cell(0, 0)
_shd(c_bot, NAVY_HEX)
_cell_margins(c_bot, top=260, bottom=260, left=280, right=280)

pb1 = c_bot.paragraphs[0]
pb1.alignment = WD_ALIGN_PARAGRAPH.CENTER
pb1.paragraph_format.space_after = Pt(4)
rb1 = pb1.add_run("Program Studi D-III Teknik Informatika")
rb1.bold = True
rb1.font.name = FONT
rb1.font.size = Pt(12.5)
rb1.font.color.rgb = AMBER_BRIGHT_RGB

pb2 = c_bot.add_paragraph()
pb2.alignment = WD_ALIGN_PARAGRAPH.CENTER
pb2.paragraph_format.space_after = Pt(3)
rb2 = pb2.add_run("Politeknik Negeri Batam")
rb2.bold = True
rb2.font.name = FONT
rb2.font.size = Pt(12)
rb2.font.color.rgb = WHITE_RGB

pb3 = c_bot.add_paragraph()
pb3.alignment = WD_ALIGN_PARAGRAPH.CENTER
pb3.paragraph_format.space_after = Pt(0)
rb3 = pb3.add_run("2026")
rb3.font.name = FONT
rb3.font.size = Pt(11)
rb3.font.color.rgb = WHITE_RGB

doc.add_page_break()


# ===========================================================================
# DAFTAR ISI
# ===========================================================================
p_toc_title = doc.add_paragraph()
p_toc_title.paragraph_format.space_after = Pt(10)
rtoc = p_toc_title.add_run("Daftar Isi")
rtoc.bold = True
rtoc.font.name = FONT
rtoc.font.size = Pt(16)
rtoc.font.color.rgb = NAVY_RGB
_p_bottom_border(p_toc_title, AMBER_HEX, sz=18)

toc_p = doc.add_paragraph()
toc_p.paragraph_format.space_after = Pt(6)
trun = toc_p.add_run()
b = OxmlElement("w:fldChar")
b.set(qn("w:fldCharType"), "begin")
it = OxmlElement("w:instrText")
it.set(qn("xml:space"), "preserve")
it.text = ' TOC \\o "1-2" \\h \\z \\u '
sep = OxmlElement("w:fldChar")
sep.set(qn("w:fldCharType"), "separate")
t_el = OxmlElement("w:t")
t_el.text = "Daftar isi akan diperbarui otomatis saat dokumen dibuka."
e = OxmlElement("w:fldChar")
e.set(qn("w:fldCharType"), "end")
trun._r.append(b)
trun._r.append(it)
trun._r.append(sep)
trun._r.append(t_el)
trun._r.append(e)


# ===========================================================================
# BAB 1 PENDAHULUAN
# ===========================================================================
bab("BAB 1 Pendahuluan")

subbab("1.1 Tentang Sistem")
p_text(
    "EduTrack (Smart Learning Analytics) adalah aplikasi web yang mengolah rekaman log aktivitas "
    "Learning Management System (LMS Moodle) menjadi informasi terstruktur berupa tingkat keterlibatan "
    "(engagement rate), klaster pola belajar (K-Means), skor risiko akademik, dan status Early Warning "
    "System (EWS). Dosen serta Kaprodi menggunakan informasi ini untuk memantau perkembangan mahasiswa "
    "dan melakukan tindak lanjut lebih dini. Mahasiswa tidak perlu memiliki akun aplikasi karena "
    "identitas mahasiswa tercatat melalui NIM dan nama pada roster kelas."
)

subbab("1.2 Tujuan Manual Book")
p_text(
    "Manual book ini disusun sebagai panduan operasional langkah demi langkah bagi tiga kelompok pengguna "
    "utama—Admin, Dosen, dan Kaprodi—dalam mengoperasikan setiap menu pada sidebar aplikasi, mulai dari "
    "autentikasi, impor log LMS, penugasan akademik, pemantauan keaktifan dan EWS, hingga pelaporan."
)

subbab("1.3 Hak Akses Pengguna")
tabel_berwarna(
    ["Peran Pengguna", "Hak Akses dan Cakupan Utama", "Menu Sidebar"],
    [
        (
            "Admin",
            "Mengelola akun Dosen/Kaprodi, mengimpor file log LMS (.csv/.xlsx), menyinkronkan kelas & penugasan akademik, serta menetapkan ambang EWS.",
            "Dashboard, Upload Log, Kelola Akun, Penugasan, Ambang EWS",
        ),
        (
            "Dosen",
            "Memantau ringkasan aktivitas, matriks pengumpulan tugas, keaktifan, status EWS, dan mencatat tindak lanjut mahasiswa pada kelas yang diampu.",
            "Dashboard, Pengumpulan Tugas, Keaktifan Mahasiswa, EWS, Tindak Lanjut, Pengaturan",
        ),
        (
            "Kaprodi",
            "Memantau performa pembelajaran tingkat program studi (mahasiswa, dosen, mata kuliah, unggahan tugas/materi, dan laporan) dalam mode hanya-baca.",
            "Dashboard, Mahasiswa, Dosen, Mata Kuliah, Pemantauan Unggahan, Laporan, Pengaturan",
        ),
    ],
    [2.8, 7.8, 5.8],
)

subbab("1.4 Kebutuhan Perangkat")
p_text(
    "Aplikasi dapat diakses melalui komputer/laptop dengan peramban web modern (Google Chrome, Microsoft Edge, "
    "atau Mozilla Firefox) dan koneksi jaringan menuju server aplikasi (pada lingkungan lokal: "
    "http://127.0.0.1:8000, sedangkan layanan analitik Python berjalan pada port 8001)."
)


# ===========================================================================
# BAB 2 MEMULAI APLIKASI
# ===========================================================================
bab("BAB 2 Memulai Aplikasi")

subbab("2.1 Login")
langkah([
    "Buka peramban web dan akses alamat aplikasi EduTrack (/login).",
    "Masukkan alamat email akun yang telah didaftarkan Admin beserta kata sandinya.",
    "Klik tombol Masuk. Sistem memverifikasi kredensial serta status aktif akun, lalu mengarahkan pengguna ke dashboard sesuai perannya (Admin, Dosen, atau Kaprodi).",
])
screenshot("01-login.png", "Gambar 2.1 Halaman Login EduTrack")

subbab("2.2 Logout")
langkah([
    "Perhatikan area header di pojok kanan atas pada halaman dashboard mana pun.",
    "Klik tombol Keluar di samping profil pengguna yang sedang masuk.",
    "Sistem mengakhiri sesi autentikasi dan mengarahkan pengguna kembali ke halaman Login.",
])
screenshot("02-logout.png", "Gambar 2.2 Letak Tombol Keluar (Logout) pada Header Aplikasi")


# ===========================================================================
# BAB 3 PANDUAN ADMIN
# ===========================================================================
bab("BAB 3 Panduan Admin")
p_text(
    "Admin bertugas menyiapkan fondasi data aplikasi: mengimpor log LMS, mengelola akun Dosen/Kaprodi, "
    "mengatur penugasan kelas dan mahasiswa, serta menentukan ambang resmi Early Warning System (EWS). "
    "Sidebar Admin memiliki lima menu utama."
)

# 3.1
subbab("3.1 Dashboard Admin")
p_text(
    "Menu Dashboard pada sidebar Admin merangkum total mata kuliah, kelas, mahasiswa unik, dan jumlah baris "
    "log yang tersimpan di basis data, disertai tabel aktivitas per mata kuliah serta kartu Insight."
)
screenshot("03-admin-dashboard.png", "Gambar 3.1 Tampilan Sidebar Menu Dashboard (Admin)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Login sebagai Admin lalu klik menu Dashboard pada sidebar kiri.",
    "Periksa empat kartu ringkasan (Mata kuliah, Kelas, Mahasiswa, dan Baris log) serta tabel Mata Kuliah Terdaftar.",
    "Tinjau panel Insight di sisi kanan; klik Buka Upload Log jika ingin menambahkan data log baru.",
])

# 3.2
subbab("3.2 Upload Log Aktivitas")
p_text(
    "Menu Upload Log digunakan untuk mengunggah berkas log aktivitas Moodle berformat .csv atau .xlsx. "
    "Sebelum data disimpan ke database, sistem menampilkan pratinjau struktur kolom dan catatan validasi. "
    "Setelah unggahan berhasil, sistem otomatis menyinkronkan akun pengajar, kelas, dan penugasan."
)
screenshot("04-admin-uploadlog.png", "Gambar 3.2 Tampilan Sidebar Menu Upload Log (Admin)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Upload Log pada sidebar Admin.",
    "Isi Konteks Log (opsional): ketik atau pilih Tahun Ajaran (mis. 2025/2026) dan pilih Semester (1 sampai 8).",
    "Klik area unggah atau seret berkas .csv / .xlsx log LMS ke kotak unggah, lalu periksa ringkasan pratinjau.",
    "Klik tombol Simpan ke Database untuk mengimpor log; pantau hasilnya pada tabel Riwayat Upload di bagian bawah atau klik Riwayat Import untuk halaman riwayat lengkap.",
])
screenshot("05-admin-riwayat-import.png", "Gambar 3.3 Halaman Riwayat Import Log LMS dan Aksi Hapus/Unduh (Admin)")

# 3.3
subbab("3.3 Kelola Akun")
p_text(
    "Menu Kelola Akun digunakan untuk membuat, mengubah, mengaktifkan/menonaktifkan, mengatur izin mata "
    "kuliah, serta mereset kata sandi akun Dosen dan Kaprodi. Pendaftaran mandiri ditutup sehingga seluruh "
    "akun dibuat dari halaman ini."
)
screenshot("06-admin-kelola-akun.png", "Gambar 3.4 Tampilan Sidebar Menu Kelola Akun (Admin)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Kelola Akun pada sidebar Admin.",
    "Untuk menambah akun manual, isi Nama Lengkap, Email, Nomor Induk (NIP/NIK yang sama persis dengan identitas di log LMS), pilih Peran (Dosen atau Kaprodi), dan isi Password bila perlu, lalu klik + Buat Akun.",
    "Gunakan kolom Cari dan filter Peran untuk menemukan akun tertentu pada Daftar Akun.",
    "Pada setiap baris Dosen, Admin dapat mencentang izin Mata Kuliah Terpantau, mengubah data akun, mereset password ke kata sandi bawaan, atau menonaktifkan akun.",
])

# 3.4
subbab("3.4 Penugasan Akademik")
p_text(
    "Menu Penugasan menghubungkan kelas dengan dosen pengampu/pembantu serta daftar mahasiswa (NIM dan nama). "
    "Mahasiswa tidak dibuatkan akun karena tidak login ke sistem."
)
screenshot("07-admin-penugasan.png", "Gambar 3.5 Tampilan Sidebar Menu Penugasan (Admin)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Penugasan pada sidebar Admin.",
    "Gunakan kolom Cari atau dropdown Mata Kuliah untuk menyaring daftar kelas, lalu klik Kelola pada baris kelas yang diinginkan.",
    "Tambahkan dosen pengampu atau pembantu menggunakan Nomor Induk (NIP) yang sudah terdaftar di Kelola Akun.",
    "Tambahkan atau keluarkan daftar NIM mahasiswa pada kelas tersebut sesuai roster resmi.",
])

# 3.5
subbab("3.5 Ambang EWS")
p_text(
    "Menu Ambang EWS digunakan Admin untuk menetapkan nilai batas resmi status Perhatian dan At-Risk "
    "secara terpisah bagi tampilan Dosen dan Kaprodi (rentang 0,000 sampai 1,000)."
)
screenshot("08-admin-ambang-ews.png", "Gambar 3.6 Tampilan Sidebar Menu Ambang EWS (Admin)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Ambang EWS pada sidebar Admin.",
    "Sesuaikan nilai ambang Perhatian (bawaan 0,400) dan At-Risk (bawaan 0,650) untuk peran Dosen maupun Kaprodi. Nilai At-Risk harus lebih besar daripada nilai Perhatian.",
    "Klik Simpan Ambang EWS; status EWS seluruh mahasiswa akan otomatis menyesuaikan pada permintaan dashboard berikutnya.",
])


# ===========================================================================
# BAB 4 PANDUAN DOSEN
# ===========================================================================
bab("BAB 4 Panduan Dosen")
p_text(
    "Dosen menggunakan EduTrack untuk memantau keterlibatan mahasiswa, ketepatan pengumpulan tugas, "
    "keaktifan harian, status Early Warning System (EWS), serta mencatat tindak lanjut pembinaan pada "
    "kelas yang diampu. Sidebar Dosen memiliki enam menu utama."
)

# 4.1
subbab("4.1 Dashboard Dosen")
p_text(
    "Menu Dashboard menampilkan ringkasan kelas yang diampu, jumlah mahasiswa unik, rata-rata engagement, "
    "jumlah mahasiswa berisiko tinggi, grafik donat Ringkasan Engagement, dan panel Insight rekomendasi."
)
screenshot("09-dosen-dashboard.png", "Gambar 4.1 Tampilan Sidebar Menu Dashboard (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Login sebagai Dosen; halaman akan terbuka pada menu Dashboard.",
    "Gunakan filter Mata Kuliah, Waktu (Pagi/Malam), dan Kelas Asal (A/B/C/D), lalu klik Terapkan bila ingin menyaring kelas tertentu.",
    "Tinjau kartu indikator, status koneksi layanan Analytics Python, dan klik Lihat Rekomendasi untuk langsung meninjau mahasiswa berisiko.",
])

# 4.2
subbab("4.2 Pengumpulan Tugas")
p_text(
    "Menu Pengumpulan Tugas menampilkan matriks mahasiswa per minggu semester dengan penanda warna: hijau "
    "(Tepat waktu, maksimal 7 hari setelah tugas dibuat), kuning (Terlambat), merah (Tidak mengumpulkan), "
    "dan abu-abu (Tidak ada tugas)."
)
screenshot("10-dosen-pengumpulan-tugas.png", "Gambar 4.2 Tampilan Sidebar Menu Pengumpulan Tugas (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Pengumpulan Tugas pada sidebar Dosen.",
    "Saring tampilan berdasarkan Mata Kuliah, Jenis kelas, Kelas, atau cari Nama/NIM mahasiswa.",
    "Arahkan kursor pada sel kotak minggu untuk melihat rincian tugas dan status pengumpulan mahasiswa tersebut.",
])

# 4.3
subbab("4.3 Keaktifan Mahasiswa")
p_text(
    "Menu Keaktifan Mahasiswa menyajikan rincian aktivitas per mahasiswa dalam rentang tanggal terpilih, "
    "meliputi akses course, akses materi, forum, submission, ketepatan tugas, klaster, skor risiko, status EWS, "
    "dan tingkat engagement."
)
screenshot("11-dosen-keaktifan.png", "Gambar 4.3 Tampilan Sidebar Menu Keaktifan Mahasiswa (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Keaktifan Mahasiswa pada sidebar Dosen.",
    "Atur filter Mata Kuliah, Jenis kelas, Kelas, rentang tanggal (Dari–Sampai), atau pencarian Nama/NIM, lalu klik Terapkan.",
    "Bandingkan metrik aktivitas antar mahasiswa sebagai bahan evaluasi pembelajaran.",
])

# 4.4
subbab("4.4 Early Warning System (EWS)")
p_text(
    "Menu EWS memprioritaskan daftar mahasiswa berdasarkan tingkat risiko (At-Risk, Perhatian, Aman, atau "
    "Belum dihitung) lengkap dengan ringkasan per kelas, komponen penyebab risiko, serta tombol ekspor laporan."
)
screenshot("12-dosen-ews.png", "Gambar 4.4 Tampilan Sidebar Menu EWS (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu EWS pada sidebar Dosen.",
    "Gunakan filter Mata Kuliah, Jenis Kelas, Kelas, Status EWS, rentang tanggal, atau pencarian Nama/NIM.",
    "Tinjau empat kartu jumlah status serta tabel Ringkasan EWS per Kelas dan daftar mahasiswa di bawahnya.",
    "Buka rincian mahasiswa untuk melihat insight empat komponen engagement, atau gunakan tombol ekspor CSV/PDF sesuai filter aktif.",
])

# 4.5
subbab("4.5 Tindak Lanjut")
p_text(
    "Menu Tindak Lanjut menampilkan progres penanganan mahasiswa berisiko yang telah ditandai oleh Dosen "
    "(status Belum atau Dihubungi beserta catatan pendampingan dan waktu tindak lanjut)."
)
screenshot("13-dosen-tindak-lanjut.png", "Gambar 4.5 Tampilan Sidebar Menu Tindak Lanjut (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Tindak Lanjut pada sidebar Dosen.",
    "Tinjau daftar mahasiswa yang sudah maupun belum dihubungi beserta catatan tindak lanjut yang tersimpan.",
    "Perbarui status atau catatan tindak lanjut apabila sudah dilakukan komunikasi lanjutan dengan mahasiswa.",
])

# 4.6
subbab("4.6 Pengaturan (Dosen)")
p_text(
    "Menu Pengaturan memungkinkan Dosen mengganti kata sandi bawaan akun secara mandiri demi keamanan akses."
)
screenshot("14-dosen-pengaturan.png", "Gambar 4.6 Tampilan Sidebar Menu Pengaturan (Dosen)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Pengaturan pada sidebar Dosen.",
    "Masukkan Password Lama, Password Baru (minimal 8 karakter dan berbeda dari password lama), serta Konfirmasi Password Baru.",
    "Klik Simpan Password; sesi login tetap aktif setelah kata sandi berhasil diperbarui.",
])


# ===========================================================================
# BAB 5 PANDUAN KAPRODI
# ===========================================================================
bab("BAB 5 Panduan Kaprodi")
p_text(
    "Kaprodi memantau kondisi pembelajaran secara menyeluruh pada tingkat program studi dalam mode "
    "hanya-baca (monitoring). Sidebar Kaprodi memiliki tujuh menu utama."
)

# 5.1
subbab("5.1 Dashboard Kaprodi")
p_text(
    "Menu Dashboard Kaprodi merangkum seluruh kelas yang dipantau, jumlah mahasiswa unik, rata-rata "
    "engagement, jumlah mahasiswa risiko tinggi, grafik Ringkasan Engagement, serta kartu Insight."
)
screenshot("15-kaprodi-dashboard.png", "Gambar 5.1 Tampilan Sidebar Menu Dashboard (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Login sebagai Kaprodi; sistem menampilkan tab Dashboard.",
    "Saring tampilan berdasarkan Semester, Mata kuliah, Kelas, atau Periode (YYYY-MM), lalu klik Terapkan.",
    "Tinjau kartu indikator dan klik Lihat Daftar Mahasiswa untuk menelusuri rincian mahasiswa.",
])

# 5.2
subbab("5.2 Mahasiswa")
p_text(
    "Menu Mahasiswa menampilkan daftar seluruh mahasiswa unik lintas kelas dengan kartu sebaran status EWS, "
    "rincian skor engagement, klaster, skor risiko, status tindak lanjut Dosen, serta tombol Export CSV."
)
screenshot("16-kaprodi-mahasiswa.png", "Gambar 5.2 Tampilan Sidebar Menu Mahasiswa (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Mahasiswa pada sidebar Kaprodi.",
    "Gunakan filter Semester, Mata Kuliah, Kelas, Status EWS, atau pencarian Nama/NIM, lalu klik Cari.",
    "Klik tombol Export CSV di kanan atas untuk mengunduh daftar mahasiswa sesuai filter yang aktif.",
])

# 5.3
subbab("5.3 Dosen")
p_text(
    "Menu Dosen menyajikan daftar dosen pengajar di program studi beserta jumlah kelas diampu, total aktivitas "
    "log LMS, hari aktif, dan aksi terbanyak dosen pada LMS."
)
screenshot("17-kaprodi-dosen.png", "Gambar 5.3 Tampilan Sidebar Menu Dosen (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Dosen pada sidebar Kaprodi.",
    "Tinjau aktivitas pengajaran masing-masing dosen pada tabel daftar dosen.",
])

# 5.4
subbab("5.4 Mata Kuliah")
p_text(
    "Menu Mata Kuliah menampilkan daftar mata kuliah aktif beserta kode, semester, jumlah kelas, jumlah "
    "mahasiswa terdaftar, dan nama dosen pengampu."
)
screenshot("18-kaprodi-mata-kuliah.png", "Gambar 5.4 Tampilan Sidebar Menu Mata Kuliah (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Mata Kuliah pada sidebar Kaprodi.",
    "Periksa kelengkapan kelas, jumlah mahasiswa, dan dosen pengampu pada setiap mata kuliah.",
])

# 5.5
subbab("5.5 Pemantauan Unggahan")
p_text(
    "Menu Pemantauan Unggahan menelusuri log pembuatan tugas maupun materi per mata kuliah untuk membantu "
    "Kaprodi memeriksa keaktifan unggahan bahan ajar berdasarkan konteks log LMS."
)
screenshot("19-kaprodi-pemantauan-unggahan.png", "Gambar 5.5 Tampilan Sidebar Menu Pemantauan Unggahan (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Pemantauan Unggahan pada sidebar Kaprodi.",
    "Pilih Mata kuliah pada dropdown lalu klik Tampilkan data.",
    "Tinjau tabel dosen dan kelas yang terdeteksi membuat tugas/materi dari konteks log.",
])

# 5.6
subbab("5.6 Laporan")
p_text(
    "Menu Laporan menyajikan ringkasan jenis laporan pembelajaran yang tersedia di sistem berdasarkan data "
    "log LMS dan analitik EWS pada cakupan program studi."
)
screenshot("20-kaprodi-laporan.png", "Gambar 5.6 Tampilan Sidebar Menu Laporan (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Laporan pada sidebar Kaprodi.",
    "Tinjau enam jenis laporan ringkasan yang tersedia pada halaman Laporan Pembelajaran.",
])

# 5.7
subbab("5.7 Pengaturan (Kaprodi)")
p_text(
    "Menu Pengaturan pada sidebar Kaprodi menyediakan dua pengaturan: penyesuaian Ambang EWS khusus tampilan "
    "Kaprodi serta formulir Ubah Password mandiri."
)
screenshot("21-kaprodi-pengaturan.png", "Gambar 5.7 Tampilan Sidebar Menu Pengaturan (Kaprodi)")
subjudul_kecil("Langkah penggunaan")
langkah([
    "Klik menu Pengaturan pada sidebar Kaprodi.",
    "Ubah nilai ambang Perhatian atau At-Risk khusus peran Kaprodi bila diperlukan, lalu klik Simpan.",
    "Gunakan formulir Ubah Password di bagian bawah untuk memperbarui kata sandi akun Kaprodi.",
])


# ===========================================================================
# BAB 6 KENDALA DAN SOLUSI
# ===========================================================================
bab("BAB 6 Kendala dan Solusi")
p_text(
    "Tabel berikut merangkum kendala umum yang dapat ditemui saat mengoperasikan EduTrack beserta langkah "
    "penanganannya."
)

tabel_berwarna(
    ["Kendala", "Penyebab Umum", "Solusi"],
    [
        (
            "Tidak dapat login",
            "Email/password salah, akun dinonaktifkan Admin, atau melebihi batas 5 percobaan gagal dalam 60 detik.",
            "Pastikan email dan kata sandi benar, tunggu 60 detik bila terkena pembatasan percobaan, atau hubungi Admin untuk mengaktifkan akun / mereset kata sandi.",
        ),
        (
            "File log gagal diunggah",
            "Format file bukan .csv/.xlsx atau kolom wajib Moodle (Time, User full name, Event context, Event name) tidak ditemukan.",
            "Ekspor ulang log aktivitas dari Moodle dalam format .csv atau .xlsx dengan header pada baris pertama, periksa catatan validasi sebelum klik Simpan.",
        ),
        (
            "Kelola Akun atau Penugasan kosong setelah hapus log",
            "Menghapus seluruh batch log otomatis membersihkan mata kuliah, kelas, penugasan, dan akun dosen otomatis (@edutrack.local) yang tidak memiliki log aktif.",
            "Unggah kembali file log LMS melalui menu Upload Log agar akun dosen, kelas, dan penugasan tersinkronisasi ulang secara otomatis.",
        ),
        (
            "Dashboard atau daftar kelas Dosen kosong",
            "Dosen belum ditugaskan pada kelas di Penugasan Akademik atau belum diberi izin Mata Kuliah Terpantau di Kelola Akun.",
            "Minta Admin menetapkan dosen pengampu pada menu Penugasan atau mencentang izin mata kuliah pada menu Kelola Akun.",
        ),
        (
            "Skor engagement, klaster, atau risiko belum muncul",
            "Layanan analytics Python (FastAPI port 8001) sedang tidak aktif atau tidak terjangkau.",
            "Dashboard tetap tampil dengan mode fallback aman. Pastikan layanan analytics berjalan (`uvicorn app.main:app --port 8001`) lalu muat ulang halaman.",
        ),
    ],
    [3.8, 5.4, 7.2],
)

p_text("", after=6)
p_text(
    "Kontak Bantuan Tim Pengembang: M. Fauzi Azhari (3312501066) & Della Reska Damayanti (3312501011) — "
    "Program Studi D-III Teknik Informatika, Politeknik Negeri Batam.",
    bold=True,
    color=NAVY_RGB,
    size=10,
)

OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT_DOCX))
print(f"Manual Book DOCX tersimpan: {OUT_DOCX}")
print(f"Total paragraf: {len(doc.paragraphs)}, tabel: {len(doc.tables)}, gambar: {len(doc.inline_shapes)}")
