# -*- coding: utf-8 -*-
"""Menyusun SKPPL EduTrack mengikuti format contoh SKPPL PBLIF3-PD07.

Jalankan dari akar proyek:
    python temp/buat-skppl-contoh.py

Keluaran:
    docs/SKPPL-EduTrack-FormatContoh.docx
"""

from pathlib import Path
import re

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import skppl_data as D

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "SKPPL-EduTrack-FormatContoh.docx"
FIGDIR = ROOT / "temp" / "diagram"
SHOT = ROOT / "temp"

HEADER_FILL = "D9D9D9"
SUBHEAD_FILL = "F2F2F2"
BORDER = "000000"
FONT = "Arial"

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(3.0)
sec.bottom_margin = Cm(3.0)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(3.0)
sec.header_distance = Cm(1.5)
sec.footer_distance = Cm(1.5)
sec.different_first_page_header_footer = True

bab_no = 1
tabel_no = 0
gambar_no = 0


# ---------------------------------------------------------------------------
# Gaya dan utilitas
# ---------------------------------------------------------------------------
def _set_rfonts(el, name=FONT):
    rpr = el.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(attr), name)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(attr)) is not None:
            del rf.attrib[qn(attr)]


def gaya(nama, size, bold=False, italic=False, before=None, after=None,
         align=None, line=None, keep=False, page_break=False):
    st = doc.styles[nama]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.italic = italic
    st.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(st.element)
    pf = st.paragraph_format
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if align is not None:
        pf.alignment = align
    if line is not None:
        pf.line_spacing = line
    pf.keep_with_next = keep
    pf.page_break_before = page_break


gaya("Normal", 11, after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.15)
gaya("Heading 1", 14, bold=True, before=0, after=12, keep=True, page_break=True)
gaya("Heading 2", 12, bold=True, before=12, after=6, keep=True)
gaya("Heading 3", 11, bold=True, before=10, after=4, keep=True)
gaya("Heading 4", 11, bold=True, before=8, after=2, keep=True)
gaya("Caption", 10, italic=True, before=4, after=12, align=WD_ALIGN_PARAGRAPH.CENTER)

for _nama_toc, _bold_toc in (("toc 1", True), ("toc 2", False), ("toc 3", False)):
    try:
        _st = doc.styles[_nama_toc]
    except KeyError:
        _st = doc.styles.add_style(_nama_toc, 1)
    _st.base_style = doc.styles["Normal"]
    _st.font.name = FONT
    _st.font.size = Pt(10.5)
    _st.font.bold = _bold_toc
    _st.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(_st.element)
    _st.paragraph_format.space_before = Pt(0)
    _st.paragraph_format.space_after = Pt(1)
    _st.paragraph_format.line_spacing = 1.0


def bersih(text):
    return str(text).replace("`", "")


def P(text="", bold_lead=None, align=None, size=None, bold=False, italic=False,
      after=None, before=None, keep=False, style=None):
    par = doc.add_paragraph(style=style)
    if align is not None:
        par.alignment = align
    if after is not None:
        par.paragraph_format.space_after = Pt(after)
    if before is not None:
        par.paragraph_format.space_before = Pt(before)
    if keep:
        par.paragraph_format.keep_with_next = True
    if bold_lead and text.startswith(bold_lead):
        r1 = par.add_run(bold_lead)
        r1.bold = True
        r1.font.name = FONT
        r1.font.size = Pt(size or 11)
        rest = text[len(bold_lead):]
        r2 = par.add_run(bersih(rest))
        r2.bold = bold
        r2.italic = italic
        r2.font.name = FONT
        r2.font.size = Pt(size or 11)
    else:
        r = par.add_run(bersih(text))
        r.bold = bold
        r.italic = italic
        r.font.name = FONT
        if size:
            r.font.size = Pt(size)
    return par


def H(text, level):
    global bab_no, tabel_no, gambar_no
    text = bersih(text)
    if level == 1:
        m = re.match(r"(\d+)", text)
        if m:
            bab_no = int(m.group(1))
        tabel_no = 0
        gambar_no = 0
    return doc.add_paragraph(text, style=f"Heading {level}")


def BUL(items, size=11, after=3):
    out = []
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(bersih(item))
        r.font.name = FONT
        r.font.size = Pt(size)
        out.append(p)
    return out


def NUM(items, size=11):
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(3)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(f"{i}. ")
        r.bold = False
        r.font.name = FONT
        r.font.size = Pt(size)
        r2 = p.add_run(bersih(item))
        r2.font.name = FONT
        r2.font.size = Pt(size)


def _caption(text):
    global tabel_no, gambar_no
    if text[0] == "T":
        tabel_no += 1
        label = f"Tabel {bab_no}.{tabel_no}. "
    else:
        gambar_no += 1
        label = f"Gambar {bab_no}.{gambar_no}. "
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.keep_with_next = (text[0] == "T")
    r = p.add_run(label + text[1:])
    r.font.name = FONT
    r.font.size = Pt(10)
    r.italic = True
    return p


def spasi(tinggi=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(tinggi)
    r = p.add_run("")
    r.font.size = Pt(tinggi)
    return p


def _shd(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def isi_sel(cell, text, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT,
            fill=None, italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = align
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    lines = bersih(text).split("\n")
    for i, line in enumerate(lines):
        if i > 0:
            p.add_run().add_break()
        r = p.add_run(line)
        r.bold = bold
        r.italic = italic
        r.font.name = FONT
        r.font.size = Pt(size)
    if fill:
        _shd(cell, fill)


def _border_el(tag, sz=4):
    el = OxmlElement(tag)
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), BORDER)
    return el


def atur_tabel(table, widths, pad=90):
    tbl = table._tbl
    tblPr = tbl.tblPr
    for tag in ("w:tblW", "w:jc", "w:tblBorders", "w:tblLayout",
                "w:tblCellMar", "w:tblLook"):
        for el in tblPr.findall(qn(tag)):
            tblPr.remove(el)

    total = int(sum(widths) * 567)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(total))
    tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)

    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    tblPr.append(jc)

    borders = OxmlElement("w:tblBorders")
    for edge in ("w:top", "w:left", "w:bottom", "w:right", "w:insideH", "w:insideV"):
        borders.append(_border_el(edge))
    tblPr.append(borders)

    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

    mar = OxmlElement("w:tblCellMar")
    for side, w in (("w:top", 40), ("w:left", pad), ("w:bottom", 40), ("w:right", pad)):
        el = OxmlElement(side)
        el.set(qn("w:w"), str(w))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)

    look = OxmlElement("w:tblLook")
    look.set(qn("w:val"), "04A0")
    look.set(qn("w:firstRow"), "1")
    look.set(qn("w:lastRow"), "0")
    look.set(qn("w:firstColumn"), "0")
    look.set(qn("w:lastColumn"), "0")
    look.set(qn("w:noHBand"), "0")
    look.set(qn("w:noVBand"), "1")
    tblPr.append(look)

    grid = tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths):
            gc.set(qn("w:w"), str(int(widths[i] * 567)))
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            if i < len(widths):
                cell.width = Cm(widths[i])


def _header_row(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def _cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def tabel(headers, rows, widths, caption=None, size=9, center_cols=(), bold_col0=False,
          keep_together=None, pad=90):
    if caption:
        _caption("T" + caption)
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0]
    _cant_split(hdr)
    _header_row(hdr)
    for i, h in enumerate(headers):
        isi_sel(hdr.cells[i], h, bold=True, size=size, fill=HEADER_FILL,
                align=WD_ALIGN_PARAGRAPH.CENTER)
    for data in rows:
        row = t.add_row()
        _cant_split(row)
        for i, val in enumerate(data):
            isi_sel(row.cells[i], val, size=size,
                    align=WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT,
                    bold=(bold_col0 and i == 0))
    atur_tabel(t, widths, pad=pad)
    if keep_together is None:
        keep_together = len(rows) <= 14
    if keep_together:
        for row in t.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    return t


def gambar(path, caption, width=14.8):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.keep_with_next = True
    run = par.add_run()
    run.add_picture(str(path), width=Cm(width))
    shape = doc.inline_shapes[-1]
    if shape.height > Cm(15.5):
        ratio = shape.width / shape.height
        shape.height = Cm(15.5)
        shape.width = Cm(15.5 * ratio)
    _caption("G" + caption)


def add_field(paragraph, instr, placeholder="1", size=9):
    run = paragraph.add_run()
    run.font.name = FONT
    run.font.size = Pt(size)
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = placeholder
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    run._r.append(b)
    run._r.append(it)
    run._r.append(sep)
    run._r.append(t)
    run._r.append(e)


# Footer: Halaman X dari Y
footer = sec.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("Halaman ")
r.font.name = FONT
r.font.size = Pt(9)
add_field(fp, "PAGE")
r = fp.add_run(" dari ")
r.font.name = FONT
r.font.size = Pt(9)
add_field(fp, "NUMPAGES")

# Footer halaman pertama dikosongkan
ff = sec.first_page_footer
for p in ff.paragraphs:
    p.text = ""

# ---------------------------------------------------------------------------
# Halaman sampul
# ---------------------------------------------------------------------------
for _ in range(2):
    spasi(11)

P("SPESIFIKASI KEBUTUHAN DAN PERANCANGAN", align=WD_ALIGN_PARAGRAPH.CENTER,
  size=14, bold=True, after=0)
P("PERANGKAT LUNAK", align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, after=18)
P("EduTrack — Smart Learning Analytics", align=WD_ALIGN_PARAGRAPH.CENTER,
  size=16, bold=True, after=6)
P("Sistem Analitik Pembelajaran Berbasis Log LMS untuk Dosen dan Kaprodi",
  align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=30)
P("Dipersiapkan oleh:", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=8)
P("3312501066  M. Fauzi Azhari", align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
  bold=True, after=2)
P("................  Della Reska Damayanti", align=WD_ALIGN_PARAGRAPH.CENTER,
  size=11, bold=True, after=4)
P("Kelas IF3D Pagi", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=28)
P("Program Studi D-III Teknik Informatika", align=WD_ALIGN_PARAGRAPH.CENTER,
  size=11, bold=True, after=2)
P("Politeknik Negeri Batam", align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
  bold=True, after=2)
P("Jl. Ahmad Yani, Batam 29461", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=18)
P("2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, bold=True, after=0)

doc.add_page_break()

# ---------------------------------------------------------------------------
# Daftar Isi
# ---------------------------------------------------------------------------
P("DAFTAR ISI", align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, after=14)
toc_p = doc.add_paragraph()
toc_p.paragraph_format.space_after = Pt(6)
trun = toc_p.add_run()
b = OxmlElement("w:fldChar")
b.set(qn("w:fldCharType"), "begin")
it = OxmlElement("w:instrText")
it.set(qn("xml:space"), "preserve")
it.text = ' TOC \\o "1-3" \\h \\z \\u '
sep = OxmlElement("w:fldChar")
sep.set(qn("w:fldCharType"), "separate")
t = OxmlElement("w:t")
t.text = "Daftar isi akan diperbarui saat dokumen dibuka di Word."
e = OxmlElement("w:fldChar")
e.set(qn("w:fldCharType"), "end")
trun._r.append(b)
trun._r.append(it)
trun._r.append(sep)
trun._r.append(t)
trun._r.append(e)

# ===========================================================================
# BAB 1 PENDAHULUAN
# ===========================================================================
H("1  Pendahuluan", 1)

H("1.1 Tujuan", 2)
P("Dokumen Spesifikasi Kebutuhan dan Perancangan Perangkat Lunak (SKPPL) ini "
  "disusun sebagai acuan teknis dan dokumentasi resmi pengembangan EduTrack, "
  "yaitu sistem analitik pembelajaran yang mengubah log Learning Management "
  "System (LMS) menjadi informasi keterlibatan mahasiswa, pola belajar, dan "
  "risiko akademik. Dokumen ini menjembatani kebutuhan pengguna akademik dengan "
  "keputusan perancangan perangkat lunak yang telah diimplementasikan.")
P("Secara khusus, dokumen ini bertujuan untuk:")
NUM([
    "menetapkan batas dan lingkup perangkat lunak yang dikembangkan sehingga tidak terjadi salah tafsir antara kebutuhan, implementasi, dan pengujian;",
    "menjelaskan aktor, hak akses, dan tanggung jawab setiap peran dalam penggunaan sistem;",
    "merinci 19 kebutuhan fungsional dan 12 kebutuhan non-fungsional beserta kriteria penerimaannya;",
    "merekam keputusan perancangan kelas, basis data, antarmuka, serta keterunutan kebutuhan terhadap implementasi dan pengujian.",
])

H("1.2 Lingkup Masalah", 2)
P("EduTrack dikembangkan untuk menjawab keterbatasan informasi yang dihadapi "
  "Dosen dan Kaprodi ketika harus menilai keterlibatan mahasiswa dari log LMS "
  "yang besar dan tidak terbaca. Log Moodle mencatat setiap kejadian, tetapi "
  "tidak memberikan ringkasan yang dapat ditindaklanjuti. EduTrack mengubah log "
  "tersebut menjadi tiga lapis informasi: keterlibatan (engagement), pola "
  "belajar (klaster), dan risiko akademik (skor risiko serta Early Warning "
  "System/EWS).")
P("Sistem terdiri atas dua layanan runtime yang dipisahkan dengan sengaja. "
  "Aplikasi Laravel menangani autentikasi, otorisasi, impor, aturan bisnis, "
  "dashboard, dan ekspor. Layanan analytics berbasis Python dan FastAPI "
  "menangani perhitungan engagement, klasterisasi K-Means, dan skor risiko. "
  "Layanan Python tidak pernah mengakses basis data secara langsung; pertukaran "
  "data terjadi melalui kontrak HTTP dengan payload teragregasi.")
P("Ruang lingkup fungsional perangkat lunak mencakup:")
BUL([
    "pengelolaan akun Admin, Dosen, dan Kaprodi beserta penugasan kelas dan izin mata kuliah;",
    "impor log LMS dari berkas CSV/XLSX, pembersihan, deduplikasi, pelacakan batch, dan riwayat kesalahan;",
    "perhitungan engagement, klasterisasi, skor risiko, dan status EWS dengan ambang yang tersimpan per peran;",
    "dashboard analitik, daftar mahasiswa berisiko, insight, tindak lanjut, dan ekspor laporan;",
    "pengaturan ambang EWS oleh Admin dan Kaprodi serta perhitungan ulang status setelah ambang berubah.",
])
P("Di luar lingkup, EduTrack tidak menggantikan LMS, tidak menyediakan akun "
  "bagi mahasiswa, tidak mengirim pesan atau notifikasi otomatis kepada "
  "mahasiswa (FRK-17 belum diimplementasikan), dan tidak melakukan pembinaan "
  "akademik secara otomatis. Keputusan akhir atas tindak lanjut tetap berada "
  "pada Dosen dan Kaprodi.")

H("1.3 Definisi, Akronim dan Singkatan", 2)
P("Istilah dan akronim yang dipakai dalam dokumen ini dijelaskan pada Tabel 1.1.")
tabel(["Istilah / Akronim", "Penjelasan"], D.TERMS, [4.2, 10.8],
      caption="Daftar istilah, akronim, dan singkatan", size=9)

H("1.4 Aturan Penamaan dan Penomoran", 2)
P("Penamaan dan penomoran pada dokumen serta kode mengikuti aturan pada Tabel 1.2 "
  "agar setiap elemen dapat dirujuk secara konsisten.")
tabel(["Kategori", "Pola Penamaan / Penomoran", "Contoh"],
      [
          ("Kebutuhan fungsional", "FRK-XX (XX = nomor urut dua digit)", "FRK-01, FRK-12"),
          ("Kebutuhan non-fungsional", "NFR-XX (XX = nomor urut dua digit)", "NFR-01, NFR-04"),
          ("Use case", "UC-XX (XX = nomor urut dua digit)", "UC-01, UC-11"),
          ("Kasus uji", "TC-XX (XX = nomor urut dua digit)", "TC-07, TC-14"),
          ("Kelas UML", "PascalCase untuk nama kelas; camelCase untuk atribut dan operasi", "ImportBatch, jumlahBerhasil"),
          ("Tabel basis data", "snake_case huruf kecil, bentuk jamak bila memuat banyak entitas", "import_batches, log_aktivitas"),
          ("Kolom basis data", "snake_case huruf kecil", "jumlah_duplikat, kode_mata_kuliah"),
          ("Gambar dan tabel", "Nomor bab diikuti nomor urut, misalnya Gambar 2.1 dan Tabel 5.3", "Gambar 3.1, Tabel 7.1"),
      ],
      [3.6, 7.4, 4.0], caption="Aturan penamaan dan penomoran", size=9,
      bold_col0=True)

H("1.5 Referensi", 2)
P("Bahan rujukan yang dipakai dalam penyusunan dokumen dan pengembangan sistem "
  "adalah:")
NUM([
    "Rencana Pelaksanaan Proyek (RPP) PBL Semester Ganjil 2026/2027 untuk proyek Smart Learning Analytics (EduTrack), Program Studi Teknik Informatika, Politeknik Negeri Batam.",
    "Panduan Penyusunan Dokumen Spesifikasi Kebutuhan dan Perancangan Perangkat Lunak (SKPPL), Program Studi Teknik Informatika, Politeknik Negeri Batam, 2026.",
    "IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications.",
    "IEEE Std 1016-2009, Standard for Information Technology—Systems Design—Software Design Descriptions.",
    "K. Schwaber dan J. Sutherland, The Scrum Guide: The Definitive Guide to Scrum, Scrum.org, 2020.",
    "F. Pedregosa dkk., “Scikit-learn: machine learning in Python,” Journal of Machine Learning Research, vol. 12, hlm. 2825–2830, 2011.",
    "P. J. Rousseeuw, “Silhouettes: a graphical aid to the interpretation and validation of cluster analysis,” Journal of Computational and Applied Mathematics, vol. 20, hlm. 53–65, 1987.",
    "Dokumen internal proyek: kebutuhan-fungsional.md, desain-basis-data.md, laporan-sprint2-edutrack.md, dan dokumentasi Laravel, FastAPI, scikit-learn, serta Moodle, 2026.",
])

H("1.6 Ikhtisar Dokumen", 2)
P("Dokumen ini disusun dalam tujuh bab dengan urutan sebagai berikut.")
BUL([
    "Bab 1 Pendahuluan memuat tujuan, lingkup masalah, definisi, aturan penamaan, referensi, dan ikhtisar dokumen.",
    "Bab 2 Deskripsi Umum Perangkat Lunak menjelaskan gambaran sistem, proses bisnis, karakteristik pengguna, batasan, dan rancangan lingkungan implementasi.",
    "Bab 3 Deskripsi Rinci Kebutuhan memuat daftar kebutuhan fungsional, use case diagram, sebelas skenario use case, dan kebutuhan non-fungsional.",
    "Bab 4 Deskripsi Kelas-Kelas memuat class diagram, deskripsi setiap kelas domain, kelas layanan, dan state machine diagram untuk objek yang memiliki status.",
    "Bab 5 Deskripsi Data memuat Entity-Relationship Diagram (ERD), daftar tabel, struktur setiap tabel, dan skema relasi antar tabel.",
    "Bab 6 Perancangan Antarmuka menampilkan rancangan antarmuka utama beserta penjelasannya.",
    "Bab 7 Matriks Keterunutan menghubungkan setiap kebutuhan fungsional dengan use case, kelas, tabel, dan kasus uji.",
])

# ===========================================================================
# BAB 2 DESKRIPSI UMUM
# ===========================================================================
H("2  Deskripsi Umum Perangkat Lunak", 1)

H("2.1 Deskripsi Umum Sistem", 2)
P("EduTrack adalah aplikasi web terintegrasi yang menghubungkan tiga kelompok "
  "aktor—Admin, Dosen, dan Kaprodi—dengan data aktivitas pembelajaran yang "
  "berasal dari LMS Moodle. Admin mengelola akun, penugasan, dan impor log. "
  "Dosen melihat kelas yang diampu beserta mahasiswa yang perlu perhatian. "
  "Kaprodi melihat ringkasan seluruh kelas pada program studinya. Mahasiswa "
  "tidak memiliki akun; mereka menjadi objek analitik melalui NIM yang "
  "tercatat pada roster dan log.")
P("Arsitektur sistem memisahkan tanggung jawab menjadi dua layanan. Laravel "
  "menjadi sumber kebenaran untuk autentikasi, otorisasi berbasis peran dan "
  "cakupan kelas, pengelolaan data akademik, impor, serta penyajian antarmuka "
  "Blade. Layanan FastAPI menerima payload teragregasi dan mengembalikan hasil "
  "engagement, klaster, dan risiko. Pemisahan ini memungkinkan model analitik "
  "diuji dan diganti tanpa mengubah alur bisnis aplikasi utama.")
P("Lapisan data menggunakan MySQL. Tabel akademik (fakultas, prodi, mata "
  "kuliah, kelas, pengguna, penugasan, roster) menyimpan konteks. Tabel impor "
  "(import_batches, log_aktivitas, log_import_errors) menyimpan jejak data "
  "mentah. Tabel hasil_analitik menyimpan satu baris per mahasiswa, mata "
  "kuliah, dan periode. Tabel ews_tindak_lanjut dan ews_thresholds menyimpan "
  "tindak lanjut serta ambang peringatan resmi per peran. Hubungan antar "
  "lapisan digambarkan pada Gambar 2.1.")
gambar(FIGDIR / "arsitektur.png", "Gambaran umum arsitektur EduTrack")

H("2.2 Proses Bisnis Sistem", 2)
P("Proses bisnis to-be EduTrack berjalan dari unggahan log hingga keputusan "
  "akademik. Alur utamanya adalah sebagai berikut.")
NUM([
    "Admin menyiapkan berkas log aktivitas LMS dalam format CSV atau XLSX dan membuka tab Upload Log.",
    "Sistem membaca header, menampilkan pratinjau, menormalkan nama kolom dan format waktu, lalu memvalidasi setiap baris.",
    "Sistem menyimpan baris valid, menolak duplikat melalui sidik jari unik, mencatat baris bermasalah, dan membuat satu batch import.",
    "Setelah data tersedia, Laravel mengirim agregat aktivitas ke layanan analytics melalui kontrak HTTP.",
    "Layanan analytics menghitung engagement, menjalankan K-Means, membentuk profil klaster, dan menghitung skor risiko beserta keyakinannya.",
    "Laravel menyimpan hasil ke tabel hasil_analitik dan menetapkan status EWS berdasarkan ambang yang tersimpan untuk peran pengguna.",
    "Dosen atau Kaprodi membuka dashboard dan melihat ringkasan kelas dalam cakupannya, termasuk tren aktivitas dan mahasiswa berisiko.",
    "Pengguna membuka tab EWS, meninjau alasan risiko, lalu mencatat status tindak lanjut beserta catatan.",
    "Pengguna mengekspor laporan CSV atau PDF yang mengikuti filter dan cakupan akses yang aktif.",
    "Admin atau Kaprodi dapat mengubah ambang EWS; sistem menghitung ulang status pada permintaan berikutnya.",
])
P("Alur tersebut menempatkan manusia sebagai pengambil keputusan. Sistem hanya "
  "menyajikan sinyal, alasan, dan riwayat; sistem tidak menghukum atau "
  "mengubah nilai mahasiswa secara otomatis. Proses bisnis lengkap ditunjukkan "
  "pada Gambar 2.2.")
gambar(FIGDIR / "alur-bisnis.png", "Proses bisnis to-be EduTrack")

H("2.3 Karakteristik Pengguna", 2)
P("Pengguna sistem dan tanggung jawabnya dirangkum pada Tabel 2.1. Tingkat "
  "keahlian teknis menunjukkan asumsi rancangan antarmuka, bukan syarat formal.")
tabel(["Kategori Pengguna", "Deskripsi", "Hak Akses dan Tanggung Jawab", "Tingkat Keahlian Teknis"],
      D.USERS, [3.2, 4.3, 5.2, 2.3],
      caption="Karakteristik pengguna sistem", size=8.8)

H("2.4 Batasan", 2)
P("Batasan berikut membatasi ruang gerak sistem dan harus diperhatikan dalam "
  "penggunaan maupun pengembangan lanjutan.")
BUL([
    "Analisis menggunakan satu semester penuh sebagai dasar kalibrasi agar skor risiko dapat dibandingkan antarperiode. Data yang lebih pendek tetap dapat diproses, tetapi tingkat keyakinannya lebih rendah.",
    "Impor hanya menerima format dan nama kolom log Moodle yang telah dipetakan. Berkas dengan header tidak dikenal ditolak seluruhnya dan kolom bermasalah dilaporkan.",
    "Layanan analytics dapat tidak tersedia. Dalam kondisi itu dashboard tetap tampil dengan hasil tersimpan dan menyatakan status layanan secara eksplisit; sistem tidak boleh menampilkan status aman palsu.",
    "Ambang EWS resmi disimpan pada tabel ews_thresholds, terpisah untuk Dosen dan Kaprodi. Nilai bawaan adalah Perhatian 0,400 dan At-Risk 0,650; perubahan ambang hanya berlaku setelah disimpan dan status dihitung ulang.",
    "Mahasiswa bukan pengguna aplikasi. Identitas mahasiswa hanya berupa NIM dan nama pada roster; sistem tidak menyimpan email, password, atau data pribadi lain di luar kebutuhan analitik.",
    "Notifikasi otomatis kepada mahasiswa (FRK-17) dan audit perubahan data master secara menyeluruh (FRK-19) belum diimplementasikan sehingga tidak menjadi bagian dari perilaku sistem saat ini.",
    "Data uji yang dipakai pada dokumen ini meliputi 2 mata kuliah, 20 kelas, 260 mahasiswa aktif, dan 131.188 baris log tersimpan; angka pada tangkapan layar dapat berbeda bila data berubah.",
])

H("2.5 Rancangan Lingkungan Implementasi", 2)
P("Lingkungan implementasi yang dipakai pada pengembangan dan pengujian "
  "dirangkum pada Tabel 2.2.")
tabel(["Komponen", "Spesifikasi", "Keterangan"],
      D.ENV_ROWS, [4.2, 6.4, 4.4],
      caption="Rancangan lingkungan implementasi", size=9, bold_col0=True)


# ===========================================================================
# BAB 3 DESKRIPSI RINCI KEBUTUHAN
# ===========================================================================
H("3  Deskripsi Rinci Kebutuhan", 1)

H("3.1 Deskripsi Fungsional", 2)

H("3.1.1 Daftar Kebutuhan Fungsional", 3)
P("EduTrack memiliki 19 kebutuhan fungsional yang dikelompokkan menurut alur "
  "kerja Admin, sistem analitik, dan pengguna akademik. Tabel 3.1 merangkum "
  "kebutuhan beserta aktor utama dan status implementasinya per Desember 2026.")
tabel(["Kode", "Kebutuhan", "Deskripsi Singkat", "Aktor", "Status"],
      D.FRK_ROWS, [1.5, 3.3, 6.0, 2.3, 1.9],
      caption="Daftar kebutuhan fungsional", size=8.4, center_cols=(0, 4),
      bold_col0=True)
P(D.FRK_STATUS_NOTE, size=9, italic=True, after=8)

H("3.1.2 Use Case Diagram", 3)
P("Diagram use case pada Gambar 3.1 memodelkan interaksi tiga aktor manusia "
  "(Admin, Dosen, dan Kaprodi) serta satu aktor sistem (Layanan Analytics) "
  "terhadap sebelas use case utama di dalam batas sistem. Relasi include "
  "menunjukkan pemanggilan perilaku bersama, sedangkan extend menunjukkan "
  "perilaku opsional seperti ekspor laporan.")
gambar(FIGDIR / "usecase.png", "Use Case Diagram EduTrack")
P("Seluruh use case dirangkum pada Tabel 3.2 dan diuraikan skenarionya pada "
  "subbab berikutnya.")
tabel(["Kode", "Nama Use Case", "Aktor Utama", "Kebutuhan Terkait"],
      D.UC_ROWS, [1.5, 5.7, 3.8, 4.0],
      caption="Daftar use case", size=9, center_cols=(0,), bold_col0=True)


# ---------------------------------------------------------------------------
# Data skenario tambahan dan penyesuaian
# ---------------------------------------------------------------------------
SCEN_EXTRA = {
    "UC-03": {
        "kode": "UC-03",
        "nama": "Atur Penugasan dan Akses",
        "aktor": "Admin",
        "prasyarat": "Admin telah login dan data mata kuliah serta kelas tersedia.",
        "pemicu": "Admin membuka tab Penugasan.",
        "utama": [
            "Admin membuka tab Penugasan dan memilih mata kuliah.",
            "Sistem menampilkan kelas, dosen pengampu, dosen pembantu, serta daftar mata kuliah yang diizinkan.",
            "Admin memilih kelas dan menetapkan dosen pengampu.",
            "Admin menambahkan dosen pembantu bila diperlukan.",
            "Admin mencentang mata kuliah yang boleh diakses dosen pada tab Kelola Akun.",
            "Sistem memvalidasi bahwa setiap kelas memiliki tepat satu dosen pengampu.",
            "Sistem menyimpan penugasan pada tabel kelas_dosen dan memperbarui cakupan akses.",
            "Sistem menampilkan notifikasi dan daftar penugasan terbaru.",
        ],
        "alternatif": [
            "Kelas belum memiliki dosen pengampu: sistem menandai kelas dan menolak menyimpan.",
            "Dosen yang sama dipilih sebagai pengampu dan pembantu: sistem menghapus duplikasi.",
            "Dosen berstatus nonaktif: sistem menolak penugasan.",
            "Admin mengubah penugasan kelas yang sudah memiliki log: log tetap tersimpan dan cakupan baru berlaku pada permintaan berikutnya.",
        ],
        "pascakondisi": "Penugasan tersimpan dan cakupan akses Dosen serta Kaprodi mengikuti data terbaru.",
        "terkait": "FRK-03, FRK-04",
    },
    "UC-05": {
        "kode": "UC-05",
        "nama": "Lihat Riwayat Import",
        "aktor": "Admin",
        "prasyarat": "Admin telah login dan minimal satu batch import pernah dibuat.",
        "pemicu": "Admin membuka tab Riwayat Import.",
        "utama": [
            "Admin membuka tab Riwayat Import.",
            "Sistem menampilkan daftar batch terbaru beserta nama berkas, waktu, status, dan jumlah baris.",
            "Admin memilih satu batch.",
            "Sistem menampilkan rincian berhasil, duplikat, gagal, serta baris yang pelakunya dikenali.",
            "Admin membuka daftar baris error untuk melihat nomor baris dan kolom bermasalah.",
            "Admin mengunduh berkas asli atau berpindah halaman daftar.",
        ],
        "alternatif": [
            "Belum ada batch: sistem menampilkan keadaan kosong dan tautan menuju Upload Log.",
            "Berkas asli sudah dihapus dari penyimpanan: sistem menonaktifkan tautan unduh dan menampilkan alasannya.",
            "Batch masih diproses: sistem menampilkan status dan mencegah unduhan sampai selesai.",
        ],
        "pascakondisi": "Admin memperoleh informasi keterlacakan asal data dan penyebab kegagalan.",
        "terkait": "FRK-07",
    },
    "UC-08": {
        "kode": "UC-08",
        "nama": "Tindak Lanjut EWS",
        "aktor": "Dosen",
        "prasyarat": "Dosen telah login, memiliki kelas dalam cakupan, dan hasil analitik tersedia.",
        "pemicu": "Dosen membuka rincian mahasiswa pada tab EWS.",
        "utama": [
            "Dosen membuka tab EWS.",
            "Sistem menampilkan mahasiswa beserta engagement, skor risiko, status EWS, dan klaster.",
            "Dosen memilih mahasiswa dan membuka panel rincian.",
            "Sistem menampilkan komponen engagement, profil klaster, dan insight alasan risiko.",
            "Dosen memilih status tindak lanjut dan mengisi catatan.",
            "Sistem menyimpan satu baris per dosen, NIM, dan mata kuliah.",
            "Sistem menampilkan status terbaru pada daftar.",
        ],
        "alternatif": [
            "Catatan dikosongkan: status tetap disimpan tanpa catatan.",
            "Mahasiswa belum dihitung: sistem menampilkan status Belum dihitung dan menonaktifkan pilihan tindak lanjut.",
            "Mahasiswa berada di luar cakupan: sistem menolak akses melalui kebijakan.",
        ],
        "pascakondisi": "Tindak lanjut tercatat dan tampil pada kunjungan berikutnya.",
        "terkait": "FRK-12",
    },
    "UC-10": {
        "kode": "UC-10",
        "nama": "Ubah Password",
        "aktor": "Admin, Dosen, Kaprodi",
        "prasyarat": "Pengguna telah login.",
        "pemicu": "Pengguna membuka menu Pengaturan.",
        "utama": [
            "Pengguna membuka menu Pengaturan.",
            "Sistem menampilkan formulir password lama, password baru, dan konfirmasi.",
            "Pengguna mengisi ketiga kolom dan menekan tombol Simpan.",
            "Sistem memeriksa password lama dan kecocokan konfirmasi.",
            "Sistem menyimpan hash password baru.",
            "Sistem menampilkan notifikasi keberhasilan.",
        ],
        "alternatif": [
            "Password lama salah: sistem menolak dan menampilkan pesan.",
            "Konfirmasi tidak sama: sistem menolak penyimpanan.",
            "Password baru kurang dari 8 karakter: sistem menampilkan aturan panjang minimal.",
            "Ada kolom yang kosong: validasi mencegah pengiriman formulir.",
        ],
        "pascakondisi": "Password tersimpan dalam bentuk hash dan dapat dipakai pada login berikutnya.",
        "terkait": "FRK-01, FRK-02",
    },
    "UC-11": {
        "kode": "UC-11",
        "nama": "Hitung Engagement, Klaster, dan Risiko",
        "aktor": "Layanan Analytics",
        "prasyarat": "Laravel telah mengirim payload agregat untuk satu batch dan periode.",
        "pemicu": "Permintaan POST /analyze dari AnalyticsService.",
        "utama": [
            "Layanan menerima payload berisi meta periode, parameter, dan daftar mahasiswa.",
            "Layanan menghitung empat komponen engagement dan nilai gabungannya.",
            "Layanan menyiapkan matriks fitur dan menentukan jumlah klaster.",
            "Layanan menjalankan K-Means, memberi label, dan menghitung silhouette score.",
            "Layanan menghitung skor risiko dan tingkat keyakinan.",
            "Layanan mengembalikan JSON berisi hasil per mahasiswa dan profil klaster.",
            "Laravel menyimpan hasil ke tabel hasil_analitik.",
        ],
        "alternatif": [
            "Jumlah mahasiswa di bawah batas kalibrasi: layanan tetap memproses dengan peringatan dan menurunkan confidence.",
            "Silhouette rendah: label klaster tetap diberikan, tetapi confidence diturunkan.",
            "Payload tidak valid: layanan mengembalikan HTTP 422 dan Laravel menandai kegagalan.",
            "Waktu proses melebihi timeout: Laravel memakai hasil tersimpan dan menampilkan status layanan.",
        ],
        "pascakondisi": "Hasil analitik tersedia dan dapat ditampilkan pada dashboard serta EWS.",
        "terkait": "FRK-08, FRK-09, FRK-10, FRK-11",
    },
}

UC07 = {
    "kode": "UC-07",
    "nama": "Lihat EWS dan Insight",
    "aktor": "Dosen, Kaprodi",
    "prasyarat": "Hasil analitik tersedia untuk kelas dalam cakupan pengguna.",
    "pemicu": "Pengguna membuka tab EWS.",
    "utama": [
        "Sistem menampilkan daftar mahasiswa beserta engagement, skor risiko, status EWS, dan klaster.",
        "Sistem mengurutkan mahasiswa paling berisiko pada urutan teratas.",
        "Pengguna menerapkan filter mata kuliah, jenis kelas, atau status.",
        "Pengguna membuka panel rincian mahasiswa.",
        "Sistem menampilkan komponen engagement, profil klaster, dan insight alasan risiko.",
        "Pengguna menutup panel dan melanjutkan peninjauan.",
    ],
    "alternatif": [
        "Mahasiswa belum dianalisis: sistem menampilkan status Belum dihitung dan tidak menganggapnya aman.",
        "Layanan analytics tidak tersedia: daftar memakai hasil tersimpan dan menyatakan waktu hitung terakhir.",
        "Tidak ada mahasiswa yang cocok dengan filter: sistem menampilkan keadaan kosong.",
    ],
    "pascakondisi": "Pengguna memahami alasan risiko dan dapat memutuskan tindak lanjut.",
    "terkait": "FRK-11, FRK-14",
}

SCEN_ALL = {s["kode"]: s for s in D.SCENARIOS}
SCEN_ALL.update(SCEN_EXTRA)
SCEN_ALL["UC-07"] = UC07

INTERAKSI = {
    "UC-01": [
        "AuthController memanggil Auth::attempt() dengan email dan password.",
        "User mengembalikan data peran dan status aktif kepada pengendali.",
        "Middleware role memeriksa peran sebelum dashboard dirender.",
        "Sesi Laravel menyimpan identitas pengguna dan token CSRF untuk permintaan berikutnya.",
    ],
    "UC-02": [
        "Admin memanggil AkunController@store atau AkunController@update.",
        "User memvalidasi keunikan email dan nomor induk sebelum menyimpan.",
        "Relasi dosen_mata_kuliah disinkronkan sesuai pilihan Admin.",
        "Password awal di-hash sebelum disimpan ke kolom password.",
    ],
    "UC-03": [
        "Admin memanggil PenugasanController untuk memilih kelas dan dosen.",
        "Kelas dan MataKuliah menyediakan daftar kelas serta mata kuliah yang tersedia.",
        "Baris kelas_dosen menyimpan peran pengampu atau pembantu beserta waktunya.",
        "Kelas::scopeUntukPengguna() membaca penugasan tersebut pada setiap permintaan.",
    ],
    "UC-04": [
        "Admin memanggil LogImportController@store dengan berkas CSV/XLSX.",
        "LogCsvImporter memanggil parser untuk membaca header, pemisah, dan baris.",
        "ImportBatch mencatat statistik; LogImportError mencatat baris atau kolom yang ditolak.",
        "LogAktivitas menyimpan baris valid dengan sidik_jari unik sebagai penjaga duplikasi.",
    ],
    "UC-05": [
        "Admin memanggil LogImportController@index.",
        "ImportBatch dibaca dengan relasi admin, diurutkan terbaru, lalu dipaginasi.",
        "ImportBatch::errors() menyediakan rincian baris gagal bagi Admin.",
        "Berkas asli diambil melalui Storage dan dikirim sebagai unduhan.",
    ],
    "UC-06": [
        "DashboardController menentukan cakupan melalui Kelas::scopeUntukPengguna().",
        "StatistikKelas::untukBanyak() menghitung agregat kelas yang tampil.",
        "AnalyticsService menyediakan hasil analitik atau menandai layanan tidak tersedia.",
        "Blade merender kartu ringkasan, grafik, dan tabel sesuai filter yang dipilih.",
    ],
    "UC-07": [
        "PenentuStatusEws membandingkan skor risiko dengan EwsThreshold milik peran.",
        "StatistikKeaktifan menyusun komponen dan alasan risiko per mahasiswa.",
        "EwsTindakLanjut menyediakan status tindak lanjut terakhir bila sudah ada.",
        "AnalyticsService memasok profil klaster dan skor risiko dari hasil tersimpan.",
    ],
    "UC-08": [
        "Dosen memanggil EwsTindakLanjut::updateOrCreate() dengan kunci dosen, NIM, dan kode mata kuliah.",
        "Model menyimpan status dan catatan beserta waktu tindak lanjut.",
        "StatistikKelas menyegarkan daftar setelah penyimpanan berhasil.",
        "Kebijakan akses memastikan mahasiswa berada pada kelas yang diampu Dosen.",
    ],
    "UC-09": [
        "DashboardController membentuk kueri ekspor sesuai filter dan cakupan.",
        "StatistikKelas menyediakan baris yang sama dengan yang tampil di layar.",
        "Ekspor CSV dialirkan sebagai respons unduhan; PDF dirender melalui DomPDF.",
        "Nama berkas memuat periode dan status filter agar mudah ditelusuri.",
    ],
    "UC-10": [
        "ProfilController memanggil Hash::check() untuk memeriksa password lama.",
        "Validator memastikan konfirmasi sama dan panjang password memadai.",
        "Hash::make() menyimpan password baru tanpa menyimpan teks aslinya.",
        "Sesi pengguna tetap aktif setelah perubahan password.",
    ],
    "UC-11": [
        "AnalyticsService::analyze() mengirim payload ke FastAPI.",
        "Modul engagement, clustering, dan risk menghitung hasil secara berurutan.",
        "Respons JSON dipetakan ke kolom-kolom tabel hasil_analitik.",
        "Timeout atau kegagalan koneksi ditangani dengan fallback ke hasil tersimpan.",
    ],
}


def buat_skenario(sken):
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0]
    _cant_split(hdr)
    _header_row(hdr)
    isi_sel(hdr.cells[0], "Aksi Aktor", bold=True, size=9, fill=HEADER_FILL,
            align=WD_ALIGN_PARAGRAPH.CENTER)
    isi_sel(hdr.cells[1], "Reaksi Sistem", bold=True, size=9, fill=HEADER_FILL,
            align=WD_ALIGN_PARAGRAPH.CENTER)

    def baris_penuh(teks):
        row = t.add_row()
        _cant_split(row)
        m = row.cells[0].merge(row.cells[1])
        isi_sel(m, teks, bold=True, size=9, fill=SUBHEAD_FILL)

    baris_penuh("Alur Utama (Normal Flow)")
    utama = sken["utama"]
    for i in range(0, len(utama), 2):
        row = t.add_row()
        _cant_split(row)
        kiri = f"{i + 1}. {utama[i]}"
        kanan = f"{i + 2}. {utama[i + 1]}" if i + 1 < len(utama) else "—"
        isi_sel(row.cells[0], kiri, size=9)
        isi_sel(row.cells[1], kanan, size=9)

    baris_penuh("Alur Alternatif dan Pengecualian")
    for n, alt in enumerate(sken["alternatif"], 1):
        row = t.add_row()
        _cant_split(row)
        if ": " in alt:
            kondisi, respons = alt.split(": ", 1)
            kondisi = kondisi.rstrip(".")
            respons = respons[0].upper() + respons[1:]
            if not respons.endswith("."):
                respons += "."
            isi_sel(row.cells[0], f"{n}a. {kondisi}.", size=9)
            isi_sel(row.cells[1], f"{n}b. {respons}", size=9)
        else:
            m = row.cells[0].merge(row.cells[1])
            isi_sel(m, f"{n}. {alt}", size=9)

    atur_tabel(t, [7.3, 7.7])
    for row in t.rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True


SEQ_NAMES = {
    "UC-01": "seq-uc01.png",
    "UC-02": "seq-uc02.png",
    "UC-03": "seq-uc03.png",
    "UC-04": "seq-uc04.png",
    "UC-05": "seq-uc05.png",
    "UC-06": "seq-uc06.png",
    "UC-07": "seq-uc07.png",
    "UC-08": "seq-uc08.png",
    "UC-09": "seq-uc09.png",
    "UC-10": "seq-uc10.png",
    "UC-11": "seq-uc11.png",
}


def subbab_uc(kode, nomor):
    s = SCEN_ALL[kode]
    judul = next((u[1] for u in D.UC_ROWS if u[0] == kode), s["nama"])
    H(f"3.1.{nomor} {judul} ({kode})", 3)
    P(f"Aktor Utama: {s['aktor']}", bold_lead="Aktor Utama:", after=2, keep=True)
    P(f"Kebutuhan Terkait: {s['terkait']}", bold_lead="Kebutuhan Terkait:", after=2, keep=True)
    P(f"Prakondisi: {s['prasyarat']}", bold_lead="Prakondisi:", after=2, keep=True)
    P(f"Pascakondisi: {s['pascakondisi']}", bold_lead="Pascakondisi:", after=6, keep=True)
    H("Skenario", 4)
    buat_skenario(s)
    spasi(6)
    H("Interaksi Objek", 4)
    BUL(INTERAKSI[kode], size=10, after=2)
    seq = FIGDIR / SEQ_NAMES[kode]
    if seq.exists():
        P("Gambar sequence diagram berikut memperlihatkan urutan pesan antar objek pada "
          f"skenario {kode}.", size=9, after=4)
        gambar(seq, f"Sequence Diagram {judul} ({kode})", width=14.8)


for idx, (kode, nama, aktor, terkait) in enumerate(D.UC_ROWS, start=3):
    subbab_uc(kode, idx)

H("3.2 Deskripsi Kebutuhan Non Fungsional", 2)
P("Kebutuhan non-fungsional berikut menjelaskan kualitas yang harus dipenuhi "
  "sistem. Setiap butir disertai kriteria terukur dan cara verifikasinya.")
tabel(["Kode", "Kategori", "Pernyataan Kebutuhan", "Kriteria Penerimaan", "Verifikasi"],
      D.NFR_ROWS, [1.7, 2.3, 4.2, 4.0, 2.8],
      caption="Daftar kebutuhan non-fungsional", size=8.3, center_cols=(0,),
      bold_col0=True, keep_together=False)


# ===========================================================================
# BAB 4 DESKRIPSI KELAS
# ===========================================================================
H("4  Deskripsi Kelas-Kelas", 1)

H("4.1 Class Diagram", 2)
P("Pemodelan struktur statis sistem diwujudkan melalui dua class diagram. "
  "Gambar 4.1 menampilkan kelas domain akademik, sedangkan Gambar 4.2 "
  "menampilkan kelas impor dan kelas layanan. Diagram memuat kelas yang "
  "menyimpan data akademik, impor, dan hasil analitik, serta kelas layanan "
  "yang mengenkapsulasi perhitungan dan integrasi. Kelas User menjadi pusat "
  "otorisasi, sedangkan Kelas menjadi pusat cakupan data.")
gambar(FIGDIR / "class-domain.png", "Class Diagram domain akademik", width=13.6)
gambar(FIGDIR / "class-import.png", "Class Diagram impor dan kelas layanan", width=13.6)
P("Pada Gambar 4.2, batch impor berhubungan dengan baris log dan rincian "
  "kesalahan, sedangkan AnalyticsService dan StatistikKelas menyediakan hasil "
  "perhitungan bagi dashboard.")
P("Setiap kelas domain diuraikan pada subbab berikut. Atribut ditampilkan "
  "beserta tipe dan keterangannya, sedangkan operasi serta relasi dijelaskan "
  "dalam paragraf setelah tabel.")

for i, k in enumerate(D.CLASSES, start=2):
    H(f"4.{i} Class {k['nama']}", 2)
    P(k["desc"], keep=True)
    tabel(["Atribut", "Tipe", "Keterangan"], k["attrs"], [3.8, 3.0, 8.2],
          caption=f"Atribut kelas {k['nama']}", size=8.8, bold_col0=True)
    spasi(4)
    P(f"Operasi dan relasi: {k['methods']}")

H(f"4.{len(D.CLASSES) + 2} Kelas Layanan", 2)
P("Selain kelas domain, sistem memiliki kelas layanan yang memisahkan logika "
  "perhitungan dan integrasi dari pengendali HTTP. Tabel berikut merangkum "
  "tanggung jawab setiap kelas layanan.")
tabel(["Nama Kelas", "Stereotype", "Tanggung Jawab", "Operasi Utama"],
      [(s[0], s[1], s[2], s[3]) for s in D.SERVICES],
      [3.2, 1.8, 5.4, 4.6],
      caption="Kelas layanan dan tanggung jawabnya", size=8.4,
      center_cols=(1,), bold_col0=True)

nomor_state = len(D.CLASSES) + 3
H(f"4.{nomor_state} State Machine Diagram", 2)
P("State machine diagram menjelaskan siklus hidup objek yang memiliki status "
  "dan transisi terbatas. Objek yang dimodelkan adalah batch import, tindak "
  "lanjut EWS, akun pengguna, dan sesi autentikasi.")

H(f"4.{nomor_state}.1 State Machine ImportBatch", 3)
P("Batch import bergerak dari Menunggu ke Diproses, lalu berakhir pada "
  "Berhasil atau Gagal. Tidak ada transisi keluar dari keadaan akhir; unggahan "
  "ulang selalu membuat batch baru sehingga riwayat tetap utuh.")
gambar(FIGDIR / "state-import.png", "State Machine ImportBatch")
tabel(["Status Asal", "Kondisi", "Status Tujuan", "Pemicu Transisi"],
      D.STATE_IMPORT, [2.6, 5.0, 2.4, 5.0],
      caption="Transisi state ImportBatch", size=8.8, center_cols=(0, 2))

H(f"4.{nomor_state}.2 State Machine EwsTindakLanjut", 3)
P("Tindak lanjut EWS memiliki dua keadaan utama. Status Belum menjadi keadaan "
  "bawaan, dan Dihubungi tercatat setelah Dosen menyimpan status beserta "
  "catatan. Dosen dapat mengembalikan status ke Belum bila pencatatan perlu "
  "dibatalkan.")
gambar(FIGDIR / "state-ews.png", "State Machine EwsTindakLanjut")
tabel(["Status Asal", "Kondisi", "Status Tujuan", "Pemicu Transisi"],
      D.STATE_EWS, [2.6, 5.0, 2.4, 5.0],
      caption="Transisi state EwsTindakLanjut", size=8.8, center_cols=(0, 2))

H(f"4.{nomor_state}.3 State Machine Akun Pengguna", 3)
P("Akun pengguna dibuat dalam keadaan Aktif. Admin dapat menonaktifkan akun "
  "tanpa menghapus riwayatnya, dan akun nonaktif tidak dapat login. Admin dapat "
  "mengaktifkan kembali akun yang sama.")
gambar(FIGDIR / "state-user.png", "State Machine Akun Pengguna")
tabel(["Status Asal", "Kondisi", "Status Tujuan", "Pemicu Transisi"],
      [
          ("-", "Akun baru dibuat oleh Admin.", "Aktif", "Admin menyimpan akun baru dengan status aktif."),
          ("Aktif", "Akun masih boleh digunakan.", "Nonaktif", "Admin menonaktifkan akun pada Kelola Akun."),
          ("Nonaktif", "Akun perlu dipakai kembali.", "Aktif", "Admin mengaktifkan kembali akun."),
      ],
      [2.6, 5.0, 2.4, 5.0],
      caption="Transisi state Akun Pengguna", size=8.8, center_cols=(0, 2))

H(f"4.{nomor_state}.4 State Machine Sesi Autentikasi", 3)
P("Sesi autentikasi menggambarkan keadaan akses pengguna. Pengguna mulai "
  "sebagai Tamu, berubah menjadi Terautentikasi setelah login valid, lalu "
  "kembali menjadi Tamu saat logout atau sesi berakhir. Percobaan login gagal "
  "tidak membuat sesi baru.")
gambar(FIGDIR / "state-sesi.png", "State Machine Sesi Autentikasi")
tabel(["Status Asal", "Kondisi", "Status Tujuan", "Pemicu Transisi"],
      [
          ("Tamu", "Pengguna membuka aplikasi.", "Tamu", "Halaman login ditampilkan."),
          ("Tamu", "Kredensial valid dan akun aktif.", "Terautentikasi", "AuthController membuat sesi dan mengarahkan ke dashboard."),
          ("Tamu", "Kredensial salah atau akun nonaktif.", "Tamu", "Sistem menolak login dan menampilkan pesan umum."),
          ("Terautentikasi", "Pengguna memilih keluar atau sesi kedaluwarsa.", "Tamu", "Sistem menghapus sesi dan mengarahkan ke login."),
      ],
      [2.6, 5.0, 2.4, 5.0],
      caption="Transisi state Sesi Autentikasi", size=8.8, center_cols=(0, 2))


# ===========================================================================
# BAB 5 DESKRIPSI DATA
# ===========================================================================
EWS_TABLE = {
    "nama": "ews_thresholds",
    "desc": "Menyimpan ambang Early Warning System resmi per peran pengguna.",
    "pk": "id",
    "jumlah": "2 baris",
    "cols": [
        ("id", "bigint unsigned", "Tidak", "PK", "—", "Identitas unik ambang."),
        ("role", "varchar(20)", "Tidak", "UNI", "—", "Peran pemilik ambang: dosen atau kaprodi."),
        ("perhatian", "decimal(4,3)", "Tidak", "—", "0.400", "Batas bawah status Perhatian."),
        ("at_risk", "decimal(4,3)", "Tidak", "—", "0.650", "Batas bawah status At-Risk."),
        ("updated_by", "bigint unsigned", "Ya", "FK", "NULL", "Pengguna yang terakhir mengubah ambang."),
        ("created_at", "timestamp", "Ya", "—", "NULL", "Waktu dibuat."),
        ("updated_at", "timestamp", "Ya", "—", "NULL", "Waktu diperbarui."),
    ],
}
DB_TABLES = D.DB_TABLES + [EWS_TABLE]
RELATIONS = D.RELATIONS + [
    ("users", "id", "ews_thresholds", "updated_by", "1 : N", "Fisik",
     "Satu pengguna dapat memperbarui ambang EWS."),
]

H("5  Deskripsi Data", 1)

H("5.1 Entity-Relationship Diagram", 2)
P("Basis data EduTrack dipisahkan menjadi tiga kelompok ERD agar mudah dibaca. "
  "ERD akademik memuat konteks fakultas, prodi, mata kuliah, kelas, pengguna, "
  "dan roster. ERD akses memuat penugasan dosen serta izin mata kuliah. ERD "
  "analitik memuat batch impor, log aktivitas, hasil analitik, tindak lanjut, "
  "dan ambang EWS.")
gambar(FIGDIR / "erd-academic.png", "ERD kelompok data akademik")
P("Kelompok akademik menjadi sumber konteks bagi seluruh analisis. Setiap kelas "
  "berasal dari satu mata kuliah dan satu prodi, sedangkan mahasiswa terhubung "
  "ke kelas melalui NIM pada tabel kelas_mahasiswa.")
gambar(FIGDIR / "erd-access.png", "ERD kelompok data akses dan penugasan")
P("Kelompok akses menentukan siapa yang boleh melihat kelas mana. Relasi "
  "kelas_dosen menyimpan dosen pengampu dan pembantu, sedangkan "
  "dosen_mata_kuliah menyimpan izin mata kuliah tambahan yang diberikan Admin.")
gambar(FIGDIR / "erd-analytics.png", "ERD kelompok data analitik dan EWS")
P("Kelompok analitik menyimpan jejak data mentah hingga keputusan. Satu batch "
  "menghasilkan banyak baris log; hasil analitik dihubungkan secara logis "
  "melalui NIM dan kode mata kuliah. Ambang EWS disimpan terpisah per peran "
  "agar perubahan kebijakan tidak memerlukan perubahan kode.")

H("5.2 Daftar Tabel", 2)
P("Basis data db_analytic memiliki 14 tabel aktif. Tabel 5.1 merangkum fungsi "
  "dan jumlah baris setiap tabel pada data uji Desember 2026.")
tabel(["No", "Nama Tabel", "Deskripsi Fungsi Data", "Jumlah Baris"],
      [(i, t["nama"], t["desc"], t["jumlah"]) for i, t in enumerate(DB_TABLES, 1)],
      [1.0, 3.8, 8.2, 2.0],
      caption="Daftar tabel basis data", size=8.8, center_cols=(0, 3))

for i, t in enumerate(DB_TABLES, start=3):
    H(f"5.{i} Struktur Tabel {t['nama']}", 2)
    P(t["desc"])
    P(f"Kunci utama: {t['pk']}. Jumlah baris pada data uji: {t['jumlah']}.",
      size=9, italic=True, after=4)
    tabel(["Kolom", "Tipe", "Null", "Kunci", "Default", "Keterangan"],
          t["cols"], [3.0, 2.5, 1.25, 1.2, 1.95, 5.1],
          caption=f"Struktur tabel {t['nama']}", size=8.2,
          center_cols=(2, 3, 4), bold_col0=True)

nomor_relasi = len(DB_TABLES) + 3
H(f"5.{nomor_relasi} Skema Relasi Antar Tabel", 2)
P("Relasi fisik dijaga oleh foreign key, sedangkan relasi logis menghubungkan "
  "tabel melalui NIM dan kode mata kuliah tanpa foreign key. Tabel 5.16 "
  "merangkum seluruh relasi yang dipakai sistem.")
tabel(["Entitas Asal", "Kolom", "Entitas Tujuan", "Kolom", "Kardinalitas", "Jenis", "Catatan"],
      RELATIONS, [2.3, 2.2, 2.5, 2.2, 1.9, 1.1, 2.8],
      caption="Skema relasi antar tabel", size=7.4,
      center_cols=(4, 5), pad=60)
P("Relasi logis pada tabel hasil_analitik dan ews_tindak_lanjut sengaja tidak "
  "dijadikan foreign key karena kedua tabel dibangun dari data analitik yang "
  "dapat dihitung ulang. Konsistensinya dijaga oleh layanan aplikasi dan "
  "pengujian integrasi, bukan oleh batasan basis data.")


# ===========================================================================
# BAB 6 PERANCANGAN ANTARMUKA
# ===========================================================================
H("6  Perancangan Antarmuka", 1)
P("Bab ini menampilkan antarmuka utama EduTrack beserta penjelasannya. Seluruh "
  "tulisan antarmuka menggunakan Bahasa Indonesia, dan navigasi dirancang "
  "konsisten menurut peran pengguna.")

ANTARMUKA = [
    ("6.1 Antarmuka Login",
     "Halaman login menampilkan identitas produk, ringkasan manfaat, dan "
     "formulir email serta password. Pesan kesalahan dibuat umum agar tidak "
     "membocorkan status akun. Setelah autentikasi berhasil, pengguna "
     "diarahkan ke dashboard sesuai peran.",
     SHOT / "skppl-login.png", "Antarmuka login"),
    ("6.2 Antarmuka Dashboard Admin",
     "Dashboard Admin menampilkan kartu ringkasan jumlah mata kuliah, kelas, "
     "mahasiswa, dan baris log, tabel mata kuliah terdaftar beserta volume log "
     "per mata kuliah, serta kartu insight. Halaman ini menjadi titik awal "
     "pengelolaan data dan pemantauan kesehatan sistem.",
     SHOT / "skppl-admin-dashboard.png", "Antarmuka dashboard Admin"),
    ("6.3 Antarmuka Kelola Akun",
     "Tab Kelola Akun menampilkan daftar akun beserta peran, status, dan izin "
     "mata kuliah. Admin dapat menambah akun, mengubah data, mengaktifkan atau "
     "menonaktifkan akun, serta mereset password ke nilai bawaan.",
     SHOT / "skppl-admin-akun.png", "Antarmuka Kelola Akun"),
    ("6.4 Antarmuka Penugasan dan Akses",
     "Tab Penugasan menghubungkan kelas dengan dosen pengampu dan pembantu. "
     "Admin memilih mata kuliah, kelas, dan dosen, lalu sistem memperbarui "
     "cakupan akses yang dipakai dashboard dan EWS.",
     SHOT / "skppl-admin-penugasan.png", "Antarmuka Penugasan dan Akses"),
    ("6.5 Antarmuka Upload Log",
     "Tab Upload Log menyediakan area unggah, pilihan tahun ajaran dan semester "
     "yang bersifat opsional, serta pratinjau berkas CSV/XLSX di sisi klien. "
     "Pratinjau menampilkan jumlah baris, kolom yang dikenali, dan daftar "
     "masalah sebelum Admin menyimpan data.",
     SHOT / "skppl-admin-upload.png", "Antarmuka Upload Log"),
    ("6.6 Antarmuka Riwayat Import",
     "Tab Riwayat Import menampilkan batch terbaru beserta status, jumlah "
     "berhasil, duplikat, gagal, dan tautan unduh berkas asli. Admin dapat "
     "membuka rincian baris error untuk menelusuri penyebab kegagalan.",
     SHOT / "skppl-admin-riwayat.png", "Antarmuka Riwayat Import"),
    ("6.7 Antarmuka Dashboard Dosen",
     "Bagian atas dashboard Dosen menampilkan sapaan, filter, serta kartu "
     "jumlah kelas dan mahasiswa. Di bawahnya tersedia rata-rata engagement, "
     "jumlah mahasiswa berisiko, grafik tren login, dan insight singkat. "
     "Filter mata kuliah, waktu, dan kelas asal membatasi tampilan pada kelas "
     "yang diampu.",
     SHOT / "skppl-dosen-dashboard-2026-atas.png", "Antarmuka dashboard Dosen"),
    ("6.8 Antarmuka Early Warning System Dosen",
     "Halaman EWS menampilkan ambang resmi yang berlaku (Perhatian ≥ 40,0% dan "
     "At-Risk ≥ 65,0%), filter mata kuliah, kelas, dan status, serta kartu "
     "jumlah mahasiswa per status. Di bawah kartu, tabel mahasiswa memuat "
     "engagement, skor risiko, dan alasan risiko sehingga Dosen dapat "
     "menentukan tindak lanjut.",
     SHOT / "skppl-dosen-ews-2026-atas.png", "Antarmuka Early Warning System Dosen"),
    ("6.9 Antarmuka Dashboard Kaprodi",
     "Bagian atas dashboard Kaprodi menyajikan kartu ringkasan mata kuliah "
     "diawasi, mahasiswa unik, rata-rata engagement, dan risiko tinggi, serta "
     "ringkasan per kelas beserta grafik aktivitas bulanan. Tampilan ini "
     "membantu Kaprodi memantau kualitas pembelajaran tanpa membuka kelas satu "
     "per satu.",
     SHOT / "skppl-kaprodi-dashboard-atas.png", "Antarmuka dashboard Kaprodi"),
]

for idx, (judul, narasi, path, caption) in enumerate(ANTARMUKA):
    hp = H(judul, 2)
    if idx > 0:
        hp.paragraph_format.page_break_before = True
    P(narasi)
    if path.exists():
        gambar(path, caption)
    else:
        P(f"[Gambar {caption} belum tersedia]", italic=True, size=9)


# ===========================================================================
# BAB 7 MATRIKS KETERUNUTAN
# ===========================================================================
H("7  Matriks Keterunutan", 1)

H("7.1 Matriks Keterunutan Kebutuhan", 2)
P("Matriks pada Tabel 7.1 menghubungkan setiap kebutuhan fungsional dengan use "
  "case, kelas atau pengendali, tabel basis data, dan kasus uji yang "
  "membuktikan pemenuhannya. Kebutuhan yang belum memiliki implementasi "
  "ditandai dengan tanda pisah agar tidak menimbulkan klaim yang berlebihan.")
tabel(["Kode FRK", "Use Case", "Kelas / Pengendali", "Tabel", "Kasus Uji"],
      D.MATRIKS, [1.6, 3.0, 4.6, 3.4, 2.4],
      caption="Matriks keterunutan kebutuhan fungsional", size=8.0,
      center_cols=(0,), bold_col0=True)

H("7.2 Catatan Keterunutan", 2)
P("Sebanyak 13 kebutuhan fungsional berstatus selesai, empat berstatus sebagian "
  "(FRK-14, FRK-15, FRK-16, dan FRK-18), dan dua belum diimplementasikan "
  "(FRK-17 dan FRK-19). FRK-03 berstatus selesai dengan catatan karena fungsi "
  "utama dan penugasan berjalan, tetapi antarmuka CRUD data master akademik "
  "belum lengkap. Keterangan ini konsisten dengan Tabel 3.1 dan tidak mengubah "
  "kriteria penerimaan.")
P("Keterunutan diuji melalui dua lapis. Lapis pertama adalah pengujian otomatis "
  "Laravel dan analytics yang memeriksa autentikasi, otorisasi cakupan, impor, "
  "deduplikasi, perhitungan, dan ekspor. Lapis kedua adalah pengujian manual "
  "melalui antarmuka menggunakan data nyata 2 mata kuliah, 20 kelas, 260 "
  "mahasiswa, dan 131.188 baris log. Setiap temuan manual dicatat sebagai kasus "
  "uji baru sebelum diperbaiki.")
P("Dokumen ini tidak menggantikan dokumen pengujian terpisah. Nomor kasus uji "
  "pada Tabel 7.1 merujuk pada Instrumen Pengujian Produk PBL EduTrack yang "
  "disusun pada berkas terpisah agar rincian langkah dan bukti tangkapan layar "
  "dapat diperbarui tanpa mengubah SKPPL.")

# ---------------------------------------------------------------------------
# Simpan
# ---------------------------------------------------------------------------
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT))
print(f"Tersimpan: {OUT}")
print(f"Paragraf: {len(doc.paragraphs)}, tabel: {len(doc.tables)}, gambar: {len(doc.inline_shapes)}")

