# -*- coding: utf-8 -*-
"""Menyusun Manual Book Smart Learning Analytics (EduTrack) mengikuti format
persis contoh PDF (Header bar full-width, Cover lingkaran, Bab A..E, dan
halaman penutup Tim Kami) dengan tema warna Amber (#EBA83A) & Navy (#0B1B3D).

Keluaran:
    docs/Manual_Book_Smart_Learning_Analytics_EduTrack.docx
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SHOT = ROOT / "docs" / "manual-book-screenshots"
OUT_DOCX = ROOT / "docs" / "Manual_Book_EduTrack_Amber_Navy.docx"

NAVY_HEX = "0B1B3D"
AMBER_HEX = "EBA83A"
AMBER_DARK_HEX = "D8942A"
CREAM_HEX = "FDF6E9"
BORDER_HEX = "64748B"

NAVY_RGB = RGBColor(0x0B, 0x1B, 0x3D)
AMBER_RGB = RGBColor(0xD8, 0x94, 0x2A)
TEXT_RGB = RGBColor(0x11, 0x18, 0x27)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Times New Roman"


# ---------------------------------------------------------------------------
# 1. Buat aset grafis tema Amber & Navy (cover lingkaran, sudut, URL bar)
# ---------------------------------------------------------------------------
def build_cover_assets() -> tuple[Path, Path, Path]:
    # A. Cover lingkaran komposisi Amber + Navy + screenshot Dashboard EduTrack
    W, H = 1200, 1050
    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    draw = ImageDraw.Draw(canvas)

    # Lingkaran belakang Navy
    draw.ellipse((40, 140, 680, 780), fill=(11, 27, 61, 255))
    # Lingkaran aksen kecil Amber di kiri bawah lingkaran
    draw.ellipse((15, 590, 215, 790), fill=(235, 168, 58, 255))

    # Bayangan lembut untuk lingkaran foto utama
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.ellipse((245, 75, 1095, 925), fill=(11, 27, 61, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas = Image.alpha_composite(canvas, shadow)

    # Foto utama berbentuk lingkaran dari screenshot dashboard dosen/admin
    src = Image.open(SHOT / "09-dosen-dashboard.png").convert("RGBA")
    sw, sh = src.size
    side = min(sw, sh)
    crop_box = (0, 0, int(side * 1.15) if sw > side * 1.15 else side, side)
    src_sq = src.crop((0, 0, side, side)).resize((850, 850), Image.Resampling.LANCZOS)

    mask = Image.new("L", (850, 850), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 850, 850), fill=255)
    canvas.paste(src_sq, (240, 65), mask)

    # Ring tipis Amber di sekeliling lingkaran utama
    draw2 = ImageDraw.Draw(canvas)
    draw2.ellipse((240, 65, 1090, 915), outline=(235, 168, 58, 255), width=10)

    p_circle = SHOT / "_cover_circle.png"
    canvas.save(p_circle)

    # B. Lingkaran sudut kanan bawah cover (Amber & Navy)
    c2 = Image.new("RGBA", (520, 520), (255, 255, 255, 0))
    d2 = ImageDraw.Draw(c2)
    d2.ellipse((40, 40, 540, 540), fill=(235, 168, 58, 255))
    d2.ellipse((140, 140, 560, 560), fill=(11, 27, 61, 255))
    p_corner = SHOT / "_cover_corner.png"
    c2.save(p_corner)

    # C. Address bar browser untuk bagian B
    bw, bh = 1100, 96
    bar = Image.new("RGBA", (bw, bh), (255, 255, 255, 255))
    bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle((6, 6, bw - 6, bh - 6), radius=14, fill=(248, 250, 252, 255), outline=(11, 27, 61, 255), width=3)
    # Ikon panah kiri, refresh, gembok
    bd.text((32, 28), "<-   C", fill=(100, 116, 139, 255), font=ImageFont.load_default(size=30))
    bd.rounded_rectangle((175, 18, bw - 30, bh - 18), radius=10, fill=(255, 255, 255, 255), outline=(235, 168, 58, 255), width=2)
    bd.text((205, 31), "http://127.0.0.1:8000/login", fill=(11, 27, 61, 255), font=ImageFont.load_default(size=30))
    p_url = SHOT / "_url_bar.png"
    bar.save(p_url)

    return p_circle, p_corner, p_url


p_circle, p_corner, p_url = build_cover_assets()


# ---------------------------------------------------------------------------
# 2. Setup dokumen Word (A4, margin kanan-kiri 2.2 cm, header bar full-width)
# ---------------------------------------------------------------------------
doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(1.8)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)
sec.header_distance = Cm(0.0)
sec.footer_distance = Cm(0.8)
sec.different_first_page_header_footer = False

CONTENT_W = 16.6  # 21.0 - 2.2 - 2.2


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


def _cell_margins(cell, top=80, bottom=80, left=140, right=140):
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


def _set_table_borders(table, color=BORDER_HEX, sz=6, none=False, bottom_only_amber=False):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        if bottom_only_amber and edge == "bottom":
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "24")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), AMBER_HEX)
        elif none or bottom_only_amber:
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


def _set_tbl_ind(table, cm_val: float):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblInd")):
        tblPr.remove(old)
    ind = OxmlElement("w:tblInd")
    ind.set(qn("w:w"), str(int(cm_val * 567)))
    ind.set(qn("w:type"), "dxa")
    tblPr.append(ind)


# Gaya Normal
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(11.5)
normal.font.color.rgb = TEXT_RGB
_set_rfonts(normal.element)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25


# ---------------------------------------------------------------------------
# Header bar Navy + garis Amber di setiap halaman (full-width 21 cm)
# ---------------------------------------------------------------------------
hdr = sec.header
for p in list(hdr.paragraphs):
    p._element.getparent().remove(p._element)

ht = hdr.add_table(rows=1, cols=2, width=Cm(21.0))
ht.alignment = WD_TABLE_ALIGNMENT.CENTER
ht.autofit = False
_set_table_borders(ht, bottom_only_amber=True)
_set_table_widths(ht, [10.5, 10.5])

for idx, (teks, align) in enumerate((
    ("IF3D PAGI – EDUTRACK", WD_ALIGN_PARAGRAPH.LEFT),
    ("POLITEKNIK NEGERI BATAM", WD_ALIGN_PARAGRAPH.RIGHT),
)):
    c = ht.cell(0, idx)
    _shd(c, NAVY_HEX)
    _cell_margins(c, top=220, bottom=180, left=1247 if idx == 0 else 120, right=1247 if idx == 1 else 120)
    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = c.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(teks)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(11)
    r.font.color.rgb = AMBER_RGB if idx == 0 else WHITE_RGB
    _set_rfonts(r._r)


# ---------------------------------------------------------------------------
# Helper konten
# ---------------------------------------------------------------------------
def bab_huruf(kode: str, judul: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    _set_table_borders(t, none=True)
    _set_table_widths(t, [1.15, CONTENT_W - 1.15])

    c0 = t.cell(0, 0)
    c1 = t.cell(0, 1)
    _cell_margins(c0, top=40, bottom=60, left=0, right=60)
    _cell_margins(c1, top=40, bottom=60, left=0, right=0)

    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.keep_with_next = True
    r0 = p0.add_run(kode)
    r0.bold = True
    r0.font.name = FONT
    r0.font.size = Pt(20)
    r0.font.color.rgb = AMBER_RGB

    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(judul)
    r1.bold = True
    r1.font.name = FONT
    r1.font.size = Pt(20)
    r1.font.color.rgb = NAVY_RGB

    # Garis bawah aksen Amber tipis
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(0)
    p_sep.paragraph_format.space_after = Pt(10)
    p_sep.paragraph_format.keep_with_next = True
    pPr = p_sep._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single")
    bot.set(qn("w:sz"), "14")
    bot.set(qn("w:space"), "2")
    bot.set(qn("w:color"), AMBER_HEX)
    pBdr.append(bot)
    pPr.append(pBdr)


def subjudul_role(teks: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(teks)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(13)
    r.font.color.rgb = NAVY_RGB


def p_justify(teks: str, indent_cm: float = 0.0, after: float = 8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(indent_cm)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.28
    r = p.add_run(teks)
    r.font.name = FONT
    r.font.size = Pt(11.5)
    r.font.color.rgb = TEXT_RGB
    return p


def bullet_halaman(judul: str, deskripsi_segments: list[tuple[str, bool]]):
    """Bullet `• Halaman ...` diikuti paragraf penjelasan berformat bold/normal."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    rb = p.add_run("•   ")
    rb.bold = True
    rb.font.name = FONT
    rb.font.size = Pt(12)
    rb.font.color.rgb = AMBER_RGB
    rt = p.add_run(judul)
    rt.bold = True
    rt.font.name = FONT
    rt.font.size = Pt(11.5)
    rt.font.color.rgb = NAVY_RGB

    if deskripsi_segments:
        pd = doc.add_paragraph()
        pd.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pd.paragraph_format.left_indent = Cm(0.75)
        pd.paragraph_format.space_after = Pt(5)
        pd.paragraph_format.line_spacing = 1.22
        for txt, is_bold in deskripsi_segments:
            r = pd.add_run(txt)
            r.bold = is_bold
            r.font.name = FONT
            r.font.size = Pt(11)
            r.font.color.rgb = TEXT_RGB


def numbered_sub(items: list[tuple[str, str]], indent_cm: float = 0.75, start: int = 1):
    for i, (lead, body) in enumerate(items, start):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(indent_cm + 0.55)
        p.paragraph_format.first_line_indent = Cm(-0.55)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.2
        r0 = p.add_run(f"{i}.  ")
        r0.bold = True
        r0.font.name = FONT
        r0.font.size = Pt(11)
        r0.font.color.rgb = NAVY_RGB
        if lead:
            r1 = p.add_run(lead + " ")
            r1.bold = True
            r1.font.name = FONT
            r1.font.size = Pt(11)
            r1.font.color.rgb = TEXT_RGB
        r2 = p.add_run(body)
        r2.font.name = FONT
        r2.font.size = Pt(11)
        r2.font.color.rgb = TEXT_RGB


def gambar_berbingkai(img_path: Path, width_cm: float = 14.8, indent_cm: float = 0.75):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_table_borders(t, color=NAVY_HEX, sz=8)
    _set_table_widths(t, [width_cm])
    c = t.cell(0, 0)
    _cell_margins(c, top=35, bottom=35, left=35, right=35)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(str(img_path), width=Cm(width_cm - 0.2))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


# ===========================================================================
# HALAMAN 1 — COVER (SAMPUL)
# ===========================================================================
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(8)
p_title.paragraph_format.space_after = Pt(4)
rt1 = p_title.add_run("MANUAL BOOK")
rt1.bold = True
rt1.font.name = FONT
rt1.font.size = Pt(34)
rt1.font.color.rgb = NAVY_RGB

p_sub1 = doc.add_paragraph()
p_sub1.paragraph_format.space_after = Pt(2)
rs1 = p_sub1.add_run("Website")
rs1.font.name = FONT
rs1.font.size = Pt(26)
rs1.font.color.rgb = NAVY_RGB

p_sub2 = doc.add_paragraph()
p_sub2.paragraph_format.space_after = Pt(12)
rs2 = p_sub2.add_run("Smart Learning Analytics")
rs2.bold = True
rs2.font.name = FONT
rs2.font.size = Pt(28)
rs2.font.color.rgb = AMBER_RGB

# Gambar lingkaran tengah
p_img = doc.add_paragraph()
p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_img.paragraph_format.space_before = Pt(4)
p_img.paragraph_format.space_after = Pt(10)
p_img.add_run().add_picture(str(p_circle), width=Cm(12.2))

# Tabel bawah cover: kiri daftar penulis, kanan lingkaran dekorasi Amber & Navy
t_cov = doc.add_table(rows=1, cols=2)
t_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
t_cov.autofit = False
_set_table_borders(t_cov, none=True)
_set_table_widths(t_cov, [11.0, 5.6])

cl = t_cov.cell(0, 0)
cr = t_cov.cell(0, 1)
cl.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
cr.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
_cell_margins(cl, top=0, bottom=0, left=0, right=60)
_cell_margins(cr, top=0, bottom=0, left=0, right=0)

po = cl.paragraphs[0]
po.paragraph_format.space_after = Pt(4)
ro = po.add_run("Oleh :")
ro.font.name = FONT
ro.font.size = Pt(12)
ro.font.color.rgb = TEXT_RGB

for nama, nim in (
    ("M. Fauzi Azhari", "(3312501066)"),
    ("Della Reska Damayanti", "(3312501011)"),
):
    pa = cl.add_paragraph()
    pa.paragraph_format.space_after = Pt(3)
    ra1 = pa.add_run(f"{nama:<26} ")
    ra1.font.name = FONT
    ra1.font.size = Pt(12)
    ra1.font.color.rgb = NAVY_RGB
    ra2 = pa.add_run(nim)
    ra2.bold = True
    ra2.font.name = FONT
    ra2.font.size = Pt(12)
    ra2.font.color.rgb = AMBER_RGB

pr = cr.paragraphs[0]
pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
pr.paragraph_format.space_after = Pt(0)
pr.add_run().add_picture(str(p_corner), width=Cm(4.8))


# ===========================================================================
# BAGIAN A — DESKRIPSI SINGKAT PROYEK
# ===========================================================================
bab_huruf("A.", "DESKRIPSI SINGKAT PROYEK", page_break=True)

p_justify(
    "Smart Learning Analytics (EduTrack) adalah platform pemantauan aktivitas dan risiko akademik mahasiswa "
    "berbasis web yang dirancang untuk mengolah rekaman log aktivitas Learning Management System (LMS Moodle) "
    "menjadi informasi pembelajaran yang terstruktur dan mudah ditindaklanjuti. Dalam kegiatan perkuliahan "
    "modern, LMS menghasilkan puluhan ribu baris log aktivitas setiap semester, namun data mentah tersebut "
    "sulit dibaca secara langsung oleh dosen maupun ketua program studi untuk melihat pola belajar dan "
    "mendeteksi mahasiswa yang mulai tertinggal.",
    indent_cm=1.0,
)
p_justify(
    "Melalui EduTrack, berkas log LMS berformat CSV maupun XLSX diimpor secara terkendali oleh Admin, "
    "dibersihkan dari duplikasi melalui sidik jari unik, lalu diproses oleh layanan analitik Python (FastAPI "
    "dan scikit-learn) untuk menghasilkan empat indikator utama: tingkat keterlibatan (Engagement Rate), "
    "pengelompokan pola belajar menggunakan algoritme K-Means, skor risiko prediktif, serta status Early "
    "Warning System (EWS).",
    indent_cm=1.0,
)
p_justify(
    "Sistem memisahkan hak akses ke dalam tiga peran pengguna utama, yaitu Admin (pengelola akun, impor log, "
    "penugasan akademik, dan ambang EWS), Ketua Program Studi / Kaprodi (pemantau makro mahasiswa, dosen, "
    "mata kuliah, unggahan, dan laporan pada tingkat program studi), serta Dosen (pemantau kelas yang diampu, "
    "ketepatan pengumpulan tugas, keaktifan, EWS, dan pencatat tindak lanjut). Mahasiswa tidak memerlukan akun "
    "aplikasi karena identitasnya dicatat melalui NIM dan nama pada roster kelas.",
    indent_cm=1.0,
)
p_justify(
    "Dengan adanya EduTrack, proses pemantauan keaktifan mahasiswa menjadi lebih cepat, objektif, dan "
    "terdokumentasi. Keputusan intervensi akademik tetap berada di tangan Dosen dan Kaprodi dengan "
    "dukungan insight komponen penyebab risiko serta riwayat tindak lanjut yang tersimpan rapi di basis data.",
    indent_cm=1.0,
)


# ===========================================================================
# BAGIAN B — LANGKAH INSTALASI DAN HALAMAN ARAHAN WEBSITE
# ===========================================================================
bab_huruf("B.", "LANGKAH AKSES DAN HALAMAN MASUK WEBSITE", page_break=True)

numbered_sub([
    ("Buka Browser", "(Google Chrome, Microsoft Edge, Mozilla Firefox, dan sebagainya)."),
    ("Ketikkan URL aplikasi", "(pada lingkungan lokal: http://127.0.0.1:8000/login)."),
], indent_cm=0.2)

p_url_img = doc.add_paragraph()
p_url_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_url_img.paragraph_format.space_before = Pt(4)
p_url_img.paragraph_format.space_after = Pt(8)
p_url_img.add_run().add_picture(str(p_url), width=Cm(11.5))

numbered_sub([
    ("", "Tekan tombol Enter, maka Anda akan diarahkan ke halaman Masuk (Login) EduTrack. Pengguna memasukkan email dan kata sandi sesuai peran (Admin, Ketua Program Studi, atau Dosen), lalu menekan tombol Masuk seperti yang ditunjukkan pada gambar berikut."),
], indent_cm=0.2, start=3)

gambar_berbingkai(SHOT / "01-login.png", width_cm=14.6)


# ===========================================================================
# BAGIAN C — SEBAGAI ADMIN
# ===========================================================================
bab_huruf("C.", "SEBAGAI ADMIN", page_break=True)
subjudul_role("Masuk ke Aplikasi EduTrack Sebagai Admin")

bullet_halaman(
    "Halaman Dasbor Pengguna Admin",
    [
        ("Setelah pengguna dengan peran ", False),
        ("Admin", True),
        (" berhasil login, sistem menampilkan halaman ", False),
        ("Dashboard", True),
        (". Halaman ini menyajikan ringkasan jumlah ", False),
        ("Mata kuliah, Kelas, Mahasiswa, dan Baris log", True),
        (", tabel ", False),
        ("Mata Kuliah Terdaftar", True),
        (" beserta volume log, serta kartu ", False),
        ("Insight", True),
        (" seperti ditunjukkan pada gambar berikut.", False),
    ],
)
gambar_berbingkai(SHOT / "03-admin-dashboard.png")

bullet_halaman(
    "Halaman Upload Log Aktivitas (Sidebar: Upload Log)",
    [
        ("Menu ", False),
        ("Upload Log", True),
        (" digunakan Admin untuk mengunggah file log LMS Moodle berformat ", False),
        (".csv atau .xlsx", True),
        (". Admin dapat mengisi konteks ", False),
        ("Tahun Ajaran", True),
        (" dan ", False),
        ("Semester (1 sampai 8)", True),
        (", melihat pratinjau baris dan kolom sebelum disimpan, serta memantau ", False),
        ("Riwayat Upload", True),
        (" di bagian bawah. Setelah berhasil diunggah, sistem otomatis menyinkronkan akun dosen, kelas, dan penugasan.", False),
    ],
)
gambar_berbingkai(SHOT / "04-admin-uploadlog.png")

bullet_halaman(
    "Halaman Riwayat Import Log LMS",
    [
        ("Melalui tombol ", False),
        ("Riwayat Import", True),
        (", Admin dapat melihat daftar lengkap seluruh batch yang pernah diunggah beserta jumlah baris terbaca, tersimpan, duplikat, gagal, identitas dikenal, tombol ", False),
        ("Unduh", True),
        (" berkas asli, serta tombol ", False),
        ("Hapus", True),
        (" batch beserta data terkaitnya.", False),
    ],
)
gambar_berbingkai(SHOT / "05-admin-riwayat-import.png")

bullet_halaman(
    "Halaman Kelola Akun (Sidebar: Kelola Akun)",
    [
        ("Menu ", False),
        ("Kelola Akun", True),
        (" digunakan Admin untuk membuat akun baru (Dosen/Kaprodi) dengan ", False),
        ("Nomor Induk (NIP/NIK)", True),
        (" sebagai penghubung ke log LMS, menyaring akun, mencentang izin ", False),
        ("Mata Kuliah Terpantau", True),
        (", mereset password, atau menonaktifkan akun.", False),
    ],
)
gambar_berbingkai(SHOT / "06-admin-kelola-akun.png")

bullet_halaman(
    "Halaman Penugasan Akademik (Sidebar: Penugasan)",
    [
        ("Menu ", False),
        ("Penugasan", True),
        (" digunakan Admin untuk menghubungkan setiap kelas dengan dosen pengampu/pembantu serta daftar NIM mahasiswa (tanpa membuatkan akun untuk mahasiswa).", False),
    ],
)
gambar_berbingkai(SHOT / "07-admin-penugasan.png")

bullet_halaman(
    "Halaman Ambang EWS (Sidebar: Ambang EWS)",
    [
        ("Menu ", False),
        ("Ambang EWS", True),
        (" digunakan Admin untuk menetapkan batas nilai ", False),
        ("Perhatian", True),
        (" dan ", False),
        ("At-Risk", True),
        (" secara terpisah untuk dashboard ", False),
        ("Dosen", True),
        (" dan ", False),
        ("Kaprodi", True),
        (".", False),
    ],
)
gambar_berbingkai(SHOT / "08-admin-ambang-ews.png")

bullet_halaman(
    "Tombol Keluar (Header Aplikasi)",
    [
        ("Untuk mengakhiri sesi penggunaan, klik tombol ", False),
        ("Keluar", True),
        (" di pojok kanan atas header, dan sistem akan mengarahkan pengguna kembali ke halaman Login.", False),
    ],
)
gambar_berbingkai(SHOT / "02-logout.png")


# ===========================================================================
# BAGIAN D — SEBAGAI KETUA PROGRAM STUDI (KAPRODI)
# ===========================================================================
bab_huruf("D.", "SEBAGAI KETUA PROGRAM STUDI", page_break=True)
subjudul_role("Masuk ke Aplikasi EduTrack Sebagai Ketua Program Studi")

bullet_halaman(
    "Halaman Dashboard Ketua Program Studi (Sidebar: Dashboard)",
    [
        ("Setelah login sebagai ", False),
        ("Kaprodi", True),
        (", sistem menampilkan ringkasan makro tingkat program studi: kartu ", False),
        ("Kelas dipantau, Mahasiswa/i, Rata-rata engagement, dan Risiko tinggi", True),
        (", grafik donat ", False),
        ("Ringkasan Engagement", True),
        (", panel ", False),
        ("Insight", True),
        (", serta filter Semester, Mata Kuliah, Kelas, dan Periode.", False),
    ],
)
gambar_berbingkai(SHOT / "15-kaprodi-dashboard.png")

bullet_halaman(
    "Halaman Mahasiswa (Sidebar: Mahasiswa)",
    [
        ("Menu ", False),
        ("Mahasiswa", True),
        (" menampilkan daftar seluruh mahasiswa unik lintas kelas beserta kartu sebaran status EWS, skor engagement, klaster, skor risiko, status tindak lanjut, serta tombol ", False),
        ("Export CSV", True),
        (" (mode hanya-baca).", False),
    ],
)
gambar_berbingkai(SHOT / "16-kaprodi-mahasiswa.png")

bullet_halaman(
    "Halaman Dosen (Sidebar: Dosen)",
    [
        ("Menu ", False),
        ("Dosen", True),
        (" menyajikan daftar dosen di program studi beserta jumlah kelas diampu, total aktivitas log, hari aktif, dan aksi terbanyak dosen pada LMS.", False),
    ],
)
gambar_berbingkai(SHOT / "17-kaprodi-dosen.png")

bullet_halaman(
    "Halaman Mata Kuliah (Sidebar: Mata Kuliah)",
    [
        ("Menu ", False),
        ("Mata Kuliah", True),
        (" menampilkan kode, nama mata kuliah, semester, jumlah kelas, jumlah mahasiswa terdaftar, dan nama dosen pengampu.", False),
    ],
)
gambar_berbingkai(SHOT / "18-kaprodi-mata-kuliah.png")

bullet_halaman(
    "Halaman Pemantauan Unggahan (Sidebar: Pemantauan Unggahan)",
    [
        ("Menu ", False),
        ("Pemantauan Unggahan", True),
        (" menelusuri log pembuatan tugas/materi per mata kuliah agar Kaprodi dapat memantau keaktifan unggahan bahan ajar dari konteks log LMS.", False),
    ],
)
gambar_berbingkai(SHOT / "19-kaprodi-pemantauan-unggahan.png")

bullet_halaman(
    "Halaman Laporan (Sidebar: Laporan)",
    [
        ("Menu ", False),
        ("Laporan", True),
        (" merangkum enam jenis laporan pembelajaran yang tersedia berdasarkan data log LMS dan analitik EWS pada cakupan program studi.", False),
    ],
)
gambar_berbingkai(SHOT / "20-kaprodi-laporan.png")

bullet_halaman(
    "Halaman Pengaturan (Sidebar: Pengaturan)",
    [
        ("Menu ", False),
        ("Pengaturan", True),
        (" menyediakan pengaturan ", False),
        ("Ambang EWS Kaprodi", True),
        (" serta formulir ", False),
        ("Ubah Password", True),
        (" mandiri.", False),
    ],
)
gambar_berbingkai(SHOT / "21-kaprodi-pengaturan.png")


# ===========================================================================
# BAGIAN E — SEBAGAI DOSEN
# ===========================================================================
bab_huruf("E.", "SEBAGAI DOSEN", page_break=True)
subjudul_role("Masuk ke Aplikasi EduTrack Sebagai Dosen")

bullet_halaman(
    "Halaman Dashboard Dosen (Sidebar: Dashboard)",
    [
        ("Setelah login sebagai ", False),
        ("Dosen", True),
        (", sistem menampilkan ringkasan kelas yang diampu atau diizinkan Admin: kartu ", False),
        ("Kelas diawasi, Mahasiswa/i, Rata-rata engagement, dan Risiko tinggi", True),
        (", grafik donat engagement, serta filter Mata Kuliah, Waktu, dan Kelas Asal.", False),
    ],
)
gambar_berbingkai(SHOT / "09-dosen-dashboard.png")

bullet_halaman(
    "Halaman Pengumpulan Tugas (Sidebar: Pengumpulan Tugas)",
    [
        ("Menu ", False),
        ("Pengumpulan Tugas", True),
        (" menampilkan matriks mahasiswa per minggu dengan penanda warna: ", False),
        ("Tepat waktu", True),
        (" (hijau, maksimal 7 hari), ", False),
        ("Terlambat", True),
        (" (kuning), ", False),
        ("Tidak mengumpulkan", True),
        (" (merah), dan ", False),
        ("Tidak ada tugas", True),
        (" (abu-abu).", False),
    ],
)
gambar_berbingkai(SHOT / "10-dosen-pengumpulan-tugas.png")

bullet_halaman(
    "Halaman Keaktifan Mahasiswa (Sidebar: Keaktifan Mahasiswa)",
    [
        ("Menu ", False),
        ("Keaktifan Mahasiswa", True),
        (" menampilkan rincian metrik per mahasiswa: akses course, akses materi, forum, submission, ketepatan waktu, klaster, skor risiko, status EWS, dan engagement.", False),
    ],
)
gambar_berbingkai(SHOT / "11-dosen-keaktifan.png")

bullet_halaman(
    "Halaman Early Warning System (Sidebar: EWS)",
    [
        ("Menu ", False),
        ("EWS", True),
        (" memprioritaskan mahasiswa berstatus ", False),
        ("At-Risk", True),
        (" dan ", False),
        ("Perhatian", True),
        (" beserta ringkasan per kelas, komponen penyebab risiko, serta tombol ekspor laporan CSV dan PDF.", False),
    ],
)
gambar_berbingkai(SHOT / "12-dosen-ews.png")

bullet_halaman(
    "Halaman Tindak Lanjut (Sidebar: Tindak Lanjut)",
    [
        ("Menu ", False),
        ("Tindak Lanjut", True),
        (" mencatat dan menampilkan progres pembinaan mahasiswa berisiko (status ", False),
        ("Belum / Dihubungi", True),
        (" beserta catatan komunikasi dan waktu tindak lanjut).", False),
    ],
)
gambar_berbingkai(SHOT / "13-dosen-tindak-lanjut.png")

bullet_halaman(
    "Halaman Pengaturan (Sidebar: Pengaturan)",
    [
        ("Menu ", False),
        ("Pengaturan", True),
        (" digunakan Dosen untuk mengganti kata sandi bawaan secara mandiri dengan mengisi Password Lama, Password Baru (minimal 8 karakter), dan Konfirmasi Password Baru.", False),
    ],
)
gambar_berbingkai(SHOT / "14-dosen-pengaturan.png")


# ===========================================================================
# HALAMAN PENUTUP — UNTUK INFORMASI LAINNYA SILAHKAN HUBUNGI TIM KAMI
# ===========================================================================
doc.add_page_break()

for line_txt, sz, col in (
    ("UNTUK INFORMASI", 28, NAVY_RGB),
    ("LAINNYA", 28, NAVY_RGB),
    ("SILAHKAN HUBUNGI", 28, AMBER_RGB),
    ("Tim Kami", 24, NAVY_RGB),
):
    pt = doc.add_paragraph()
    pt.paragraph_format.space_before = Pt(2)
    pt.paragraph_format.space_after = Pt(2)
    rt = pt.add_run(line_txt)
    rt.bold = True
    rt.font.name = FONT
    rt.font.size = Pt(sz)
    rt.font.color.rgb = col

p_sp_end = doc.add_paragraph()
p_sp_end.paragraph_format.space_after = Pt(24)

# Kartu Tim Pengembang bernuansa Navy & Amber
t_team = doc.add_table(rows=2, cols=2)
t_team.alignment = WD_TABLE_ALIGNMENT.CENTER
t_team.autofit = False
_set_table_borders(t_team, color=AMBER_HEX, sz=10)
_set_table_widths(t_team, [8.3, 8.3])

members = [
    ("M. Fauzi Azhari", "3312501066", "Backend, Analytics & Integrasi Sistem", "Kelas IF3D Pagi — D-III Teknik Informatika"),
    ("Della Reska Damayanti", "3312501011", "Frontend, Pengujian & Dokumentasi", "Kelas IF3D Pagi — D-III Teknik Informatika"),
]

for idx, (nama, nim, peran, kelas) in enumerate(members):
    c_hdr = t_team.cell(0, idx)
    _shd(c_hdr, NAVY_HEX)
    _cell_margins(c_hdr, top=140, bottom=140, left=180, right=180)
    ph = c_hdr.paragraphs[0]
    ph.paragraph_format.space_after = Pt(2)
    rh1 = ph.add_run(nama)
    rh1.bold = True
    rh1.font.name = FONT
    rh1.font.size = Pt(14)
    rh1.font.color.rgb = WHITE_RGB
    ph2 = c_hdr.add_paragraph()
    ph2.paragraph_format.space_after = Pt(0)
    rh2 = ph2.add_run(f"NIM {nim}")
    rh2.bold = True
    rh2.font.name = FONT
    rh2.font.size = Pt(11.5)
    rh2.font.color.rgb = AMBER_RGB

    c_body = t_team.cell(1, idx)
    _shd(c_body, CREAM_HEX)
    _cell_margins(c_body, top=140, bottom=140, left=180, right=180)
    pb = c_body.paragraphs[0]
    pb.paragraph_format.space_after = Pt(4)
    rb1 = pb.add_run(peran)
    rb1.bold = True
    rb1.font.name = FONT
    rb1.font.size = Pt(11)
    rb1.font.color.rgb = NAVY_RGB
    pb2 = c_body.add_paragraph()
    pb2.paragraph_format.space_after = Pt(0)
    rb2 = pb2.add_run(kelas + "\nPoliteknik Negeri Batam")
    rb2.font.name = FONT
    rb2.font.size = Pt(10.5)
    rb2.font.color.rgb = TEXT_RGB

OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT_DOCX))
print(f"Manual Book format contoh (Amber & Navy) tersimpan: {OUT_DOCX}")
print(f"Total paragraf: {len(doc.paragraphs)}, tabel: {len(doc.tables)}, gambar: {len(doc.inline_shapes)}")
