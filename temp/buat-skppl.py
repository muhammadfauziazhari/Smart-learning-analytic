# -*- coding: utf-8 -*-
"""Menyusun SKPPL EduTrack dari template resmi Format SKPPL (2026).

Jalankan dari akar proyek:
    analytics\\.venv\\Scripts\\python.exe temp\\buat-skppl.py
"""

from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

import skppl_data as D

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "temp" / "format-skppl-2026.docx"
OUT = ROOT / "docs" / "SKPPL-EduTrack-Revisi-terbaru.docx"
FIGDIR = ROOT / "temp" / "diagram"
SHOT = ROOT / "temp"
BODY = "Body text|1"
HEADER_FILL = "DCE6F2"
GRID_COLOR = "9DB3D1"

doc = docx.Document(str(TEMPLATE))
tabel_no = 0
gambar_no = 0


# ---------------------------------------------------------------------------
# Utilitas umum
# ---------------------------------------------------------------------------
def clean(text):
    return str(text).replace("`", "")


def H(text, level):
    p = doc.add_paragraph(clean(text), style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    return p


def P(text, justify=True, bold_lead=None, space_after=None, size=None, italic=False,
      keep_together=False):
    p = doc.add_paragraph(style=BODY)
    if keep_together:
        p.paragraph_format.keep_together = True
    if bold_lead:
        r = p.add_run(clean(bold_lead))
        r.bold = True
        if size:
            r.font.size = Pt(size)
    r = p.add_run(clean(text))
    if size:
        r.font.size = Pt(size)
    if italic:
        r.italic = True
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def NOTE(text):
    p = doc.add_paragraph(style=BODY)
    r = p.add_run(clean(text))
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    p.paragraph_format.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def BUL(items, level=0):
    for it in items:
        p = doc.add_paragraph(style=BODY)
        p.paragraph_format.left_indent = Cm(0.7 + 0.6 * level)
        p.paragraph_format.first_line_indent = Cm(-0.42)
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        mark = "•  " if level == 0 else "–  "
        p.add_run(mark)
        p.add_run(clean(it))


def NUM(items):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph(style=BODY)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.add_run(f"{i}. ")
        p.add_run(clean(it))


def _caption(kind, number, text, keep=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = keep
    r1 = p.add_run(f"{kind} {number}. ")
    r1.bold = True
    r1.font.size = Pt(9)
    r1.font.name = "Liberation Serif"
    r2 = p.add_run(clean(text))
    r2.font.size = Pt(9)
    r2.font.name = "Liberation Serif"
    return p


def TBL(number, text):
    return _caption("Tabel", number, text)


def FIG(number, filename, text, width=14.5):
    path = SHOT / filename if not (FIGDIR / filename).exists() else FIGDIR / filename
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    # Diagram digambar tepat 5,9 inci (15 cm); sisipkan 1:1 agar font tetap.
    run.add_picture(str(path), width=Cm(14.99))
    # Caption gambar mengikuti gambar, jadi tidak boleh menempel ke elemen berikutnya.
    _caption("Gambar", number, text, keep=False)


def _set_cell(cell, text, bold=False, size=8.4, align=WD_ALIGN_PARAGRAPH.LEFT,
              color=None, fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = align
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    lines = clean(text).split("\n")
    for i, line in enumerate(lines):
        if i > 0:
            p.add_run().add_break()
        r = p.add_run(line)
        r.bold = bold
        r.font.size = Pt(size)
        r.font.name = "Liberation Serif"
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
    if fill:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)


def _set_widths(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl = table._tbl
    tblPr = tbl.tblPr
    for e in tblPr.findall(qn("w:tblW")):
        tblPr.remove(e)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(sum(widths) * 567)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for i, gc in enumerate(tbl.tblGrid.gridCol_lst):
        gc.set(qn("w:w"), str(int(widths[i] * 567)))
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths[i])


def TABLE(number, caption, headers, rows, widths, size=8.4,
          first_col_bold=False, header_align=WD_ALIGN_PARAGRAPH.CENTER,
          body_align=None, header_size=None):
    TBL(number, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        _set_cell(hdr.cells[i], h, bold=True, size=header_size or size,
                  align=header_align, fill=HEADER_FILL)
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            align = body_align or WD_ALIGN_PARAGRAPH.LEFT
            _set_cell(cells[i], val, bold=(first_col_bold and i == 0), size=size, align=align)
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
    _set_widths(table, widths)
    # jarak sesudah tabel
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(0)
    return table


def SCENARIO(number, sc):
    rows = [
        ("Kode use case", sc["kode"]),
        ("Nama", sc["nama"]),
        ("Aktor", sc["aktor"]),
        ("Tujuan", sc["tujuan"]),
        ("Prasyarat", sc["prasyarat"]),
        ("Pemicu", sc["pemicu"]),
        ("Alur utama", "\n".join(f"{i}. {s}" for i, s in enumerate(sc["utama"], 1))),
    ]
    rows.append(("Alur alternatif", "\n".join(f"• {s}" for s in sc["alternatif"])))
    rows.append(("Pascakondisi", sc["pascakondisi"]))
    rows.append(("Kebutuhan terkait", sc["terkait"]))
    TABLE(number, f"Skenario use case {sc['kode']} — {sc['nama']}",
          ["Atribut", "Keterangan"], rows, [3.6, 11.4], size=8.6,
          first_col_bold=True)


# ---------------------------------------------------------------------------
# Cover dan kerangka awal
# ---------------------------------------------------------------------------
def _replace_par_text(p, parts):
    if not p.runs:
        run = p.add_run()
    else:
        run = p.runs[0]
        for r in p.runs[1:]:
            r.text = ""
        run.text = ""
    run.text = parts[0]
    for part in parts[1:]:
        run.add_break()
        run.add_text(part)


def siapkan_cover():
    for p in doc.paragraphs:
        t = p.text.strip()
        if t == "<Nama Perangkat Lunak>":
            _replace_par_text(p, ["EduTrack — Smart Learning Analytics"])
        elif t == "<NIM & Nama Anggota>":
            _replace_par_text(p, [
                "Muhammad Fauzia Azhari",
                "Kelas IF3D-PAGI",
                "NIM. ................................",
            ])
        elif t == "Program Studi Teknik Informatika":
            _replace_par_text(p, ["Program Studi D-III Teknik Informatika"])


def ganti_toc():
    body = doc.element.body
    sdt = None
    for ch in body:
        if ch.tag == qn("w:sdt"):
            sdt = ch
            break
    if sdt is None:
        return
    new_p = OxmlElement("w:p")
    sdt.addprevious(new_p)
    body.remove(sdt)
    par = Paragraph(new_p, doc._body)

    def _run_with(element):
        run = par.add_run()
        run._r.append(element)
        return run

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    _run_with(fld_begin)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    _run_with(instr)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    _run_with(fld_sep)
    placeholder = OxmlElement("w:t")
    placeholder.text = "Daftar isi akan diperbarui saat dokumen dibuka."
    _run_with(placeholder)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    _run_with(fld_end)


def hapus_isi_lama():
    body = doc.element.body
    children = list(body)
    start = None
    for i, ch in enumerate(children):
        if ch.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in ch.findall(".//" + qn("w:t"))).strip()
            if txt == "Pendahuluan":
                start = i
                break
    if start is None:
        return
    for ch in children[start:]:
        if ch.tag == qn("w:sectPr"):
            break
        body.remove(ch)


def perbarui_field_saat_buka():
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


# ---------------------------------------------------------------------------
# BAB 1 — Pendahuluan
# ---------------------------------------------------------------------------
def bab1():
    H("Pendahuluan", 1)

    H("Tujuan", 2)
    P("Spesifikasi Kebutuhan dan Perancangan Perangkat Lunak (SKPPL) ini disusun untuk "
      "mendokumentasikan kebutuhan fungsional dan non-fungsional, rancangan kelas, rancangan "
      "data, rancangan antarmuka, serta matriks keterunutan pada aplikasi EduTrack — Smart "
      "Learning Analytics. Dokumen ini menjadi acuan bersama bagi tim pengembang, dosen "
      "pembimbing, dan penguji dalam memahami batas sistem, perilaku yang diharapkan, serta "
      "keputusan perancangan yang diambil selama pengembangan.")
    P("Secara khusus, dokumen ini bertujuan untuk:")
    NUM([
        "menetapkan batas dan lingkup perangkat lunak yang dikembangkan sehingga tidak terjadi "
        "salah tafsir antara kebutuhan, implementasi, dan pengujian;",
        "menjelaskan kebutuhan fungsional hasil konsolidasi 27 kebutuhan asli menjadi 19 FRK "
        "beserta aktor, status implementasi, dan keterkaitannya dengan use case;",
        "mendokumentasikan kebutuhan non-fungsional yang mengatur mutu sistem, mulai dari kinerja, "
        "keamanan, integritas data, hingga kompatibilitas peramban;",
        "menyajikan rancangan kelas, struktur basis data, dan antarmuka sebagai dasar pemeliharaan "
        "dan pengembangan lanjutan;",
        "menyediakan matriks keterunutan yang menghubungkan setiap FRK dengan use case, kelas, "
        "tabel basis data, dan kasus uji sehingga setiap kebutuhan dapat ditelusuri;",
        "mencatat status implementasi secara jujur, termasuk fitur yang belum selesai, agar "
        "dokumen tidak menyesatkan pembaca.",
    ])

    H("Lingkup Masalah", 2)
    P("EduTrack adalah aplikasi web analitik pembelajaran yang mengolah log aktivitas LMS Moodle "
      "menjadi informasi keterlibatan, pola belajar, dan risiko akademik. Sistem ini dirancang "
      "untuk membantu Dosen dan Ketua Program Studi (Kaprodi) mengambil keputusan berbasis data "
      "tanpa harus membaca ribuan baris log secara manual. Data nyata yang dipakai pada "
      "pengembangan berasal dari dua mata kuliah, yaitu IF209 Jaringan Komputer dan IF207 "
      "Proyek Pembuatan Prototipe, dengan total 131.188 baris log yang telah dibersihkan.")
    P("Lingkup yang termasuk dalam dokumen dan implementasi adalah:")
    BUL([
        "autentikasi dan otorisasi untuk tiga peran pengguna: Admin, Dosen, dan Kaprodi;",
        "pengelolaan akun Dosen dan Kaprodi oleh Admin, termasuk izin akses per mata kuliah;",
        "impor log LMS berformat CSV/XLSX, validasi header, normalisasi waktu, deduplikasi lintas "
        "batch, dan pencatatan riwayat import;",
        "penyusunan kelas dan roster mahasiswa berdasarkan log serta berkas daftar mahasiswa;",
        "perhitungan engagement empat komponen, klasterisasi K-Means, profil klaster, dan skor "
        "risiko melalui layanan analitik Python;",
        "dashboard Dosen dan Kaprodi, filter statistik, matriks pengumpulan tugas, tabel keaktifan, "
        "tindak lanjut EWS, serta pengaturan ambang dan penghitungan status EWS per peran;",
        "ekspor laporan EWS berformat CSV dan PDF untuk peran Dosen.",
    ])
    P("Lingkup yang secara sadar tidak termasuk dalam versi ini adalah:")
    BUL([
        "akun dan autentikasi mahasiswa; mahasiswa hanya menjadi objek analitik tanpa akun, email, "
        "atau password;",
        "aplikasi seluler native; antarmuka web dibuat responsif, tetapi tidak dibungkus menjadi "
        "aplikasi Android atau iOS;",
        "pencatatan peristiwa login mahasiswa, karena log yang diekspor Moodle tidak memuat "
        "peristiwa tersebut;",
        "penilaian aktivitas forum, karena log yang tersedia tidak memuat peristiwa unggahan forum;",
        "notifikasi email otomatis dan riwayat pengiriman (FRK-17);",
        "antarmuka CRUD penuh untuk data master akademik (FRK-03);",
        "ekspor laporan untuk peran Kaprodi (sebagian FRK-18);",
        "audit log perubahan data master dan ambang (FRK-19).",
    ])
    NOTE("Batas di atas bukan kekurangan yang disembunyikan, melainkan keputusan lingkup yang "
         "dicatat agar pembaca memahami bahwa status “Selesai” pada dokumen ini selalu merujuk "
         "pada lingkup yang dinyatakan.")

    H("Definisi, Akronim dan Singkatan", 2)
    P("Istilah yang dipakai pada dokumen ini dijelaskan pada Tabel 1.1 agar memiliki makna yang "
      "sama bagi seluruh pembaca.")
    TABLE("1.1", "Daftar definisi, akronim, dan singkatan",
          ["Istilah", "Penjelasan"], D.TERMS, [4.2, 10.8], size=8.4, first_col_bold=True)

    H("Aturan Penamaan dan Penomoran", 2)
    P("Dokumen ini memakai aturan penamaan dan penomoran yang konsisten agar setiap elemen dapat "
      "dirujuk tanpa ambiguitas.")
    BUL([
        "Kebutuhan fungsional memakai awalan FRK-xx (FRK-01 sampai FRK-19) untuk membedakannya "
        "dari 27 FR asli pada dokumen skripsi.",
        "Kebutuhan non-fungsional memakai awalan NFR-xx (NFR-01 sampai NFR-12).",
        "Use case memakai awalan UC-xx (UC-01 sampai UC-11).",
        "Kasus uji penerimaan memakai awalan TC-xx dan dirujuk pada matriks keterunutan.",
        "Nama tabel basis data ditulis apa adanya, misalnya import_batches dan log_aktivitas; "
        "nama kelas ditulis dalam PascalCase, misalnya ImportBatch dan LogAktivitas.",
        "Judul bab, subbab, dan subsubbab diberi nomor otomatis oleh gaya Heading 1 sampai "
        "Heading 3 pada template, sehingga penomoran tidak ditulis manual.",
        "Gambar dan tabel diberi nomor bab, misalnya Gambar 2.1 dan Tabel 5.3, serta dirujuk "
        "dalam teks dengan nomor tersebut.",
    ])

    H("Referensi", 2)
    P("Bahan rujukan yang dipakai dalam penyusunan dokumen dan pengembangan sistem adalah:")
    NUM([
        "K. Schwaber dan J. Sutherland, The Scrum Guide: The Definitive Guide to Scrum. "
        "Scrum.org, 2020.",
        "M. Cohn, User Stories Applied: For Agile Software Development. Boston, MA, USA: "
        "Addison-Wesley, 2004.",
        "R. S. Pressman dan B. R. Maxim, Software Engineering: A Practitioner’s Approach, 9th ed. "
        "New York, NY, USA: McGraw-Hill, 2020.",
        "P. J. Rousseeuw, “Silhouettes: a graphical aid to the interpretation and validation of "
        "cluster analysis,” Journal of Computational and Applied Mathematics, vol. 20, hlm. 53–65, 1987.",
        "F. Pedregosa dkk., “Scikit-learn: machine learning in Python,” Journal of Machine "
        "Learning Research, vol. 12, hlm. 2825–2830, 2011.",
        "D. M. W. Powers, “Evaluation: from precision, recall and F-measure to ROC, informedness, "
        "markedness and correlation,” Journal of Machine Learning Technologies, vol. 2, no. 1, "
        "hlm. 37–63, 2011.",
        "Dokumen internal proyek: kebutuhan-fungsional.md, desain-basis-data.md, dan "
        "laporan-sprint2-edutrack.md, 2026.",
        "Dokumentasi Laravel 13, FastAPI, scikit-learn, dan Moodle yang diakses selama "
        "pengembangan.",
    ])

    H("Ikhtisar Dokumen", 2)
    P("Dokumen ini disusun dalam tujuh bab dengan urutan sebagai berikut.")
    BUL([
        "Bab 1 Pendahuluan menjelaskan tujuan, lingkup, definisi, aturan penamaan, referensi, dan "
        "ikhtisar dokumen.",
        "Bab 2 Deskripsi Umum Perangkat Lunak menjelaskan gambaran sistem, proses bisnis, "
        "karakteristik pengguna, batasan, dan lingkungan implementasi.",
        "Bab 3 Deskripsi Rinci Kebutuhan memuat 19 kebutuhan fungsional, use case diagram, enam "
        "skenario use case rinci, use case lain, dan 12 kebutuhan non-fungsional.",
        "Bab 4 Deskripsi Kelas-Kelas memuat class diagram, deskripsi setiap kelas domain dan "
        "layanan, serta state machine diagram untuk batch import dan tindak lanjut EWS.",
        "Bab 5 Deskripsi Data memuat Entity-Relationship Diagram, daftar tabel, struktur 14 tabel "
        "domain, dan skema relasi antar tabel.",
        "Bab 6 Perancangan Antarmuka menampilkan antarmuka utama beserta komponen dan "
        "perilakunya berdasarkan tangkapan layar aplikasi nyata.",
        "Bab 7 Matriks Keterunutan menghubungkan setiap FRK dengan use case, kelas, tabel, dan "
        "kasus uji, disertai ringkasan cakupan.",
    ])


# ---------------------------------------------------------------------------
# BAB 2 — Deskripsi Umum Perangkat Lunak
# ---------------------------------------------------------------------------
def bab2():
    H("Deskripsi Umum Perangkat Lunak", 1)

    H("Deskripsi Umum Sistem", 2)
    P("EduTrack memecahkan masalah keterbatasan informasi yang dihadapi Dosen dan Kaprodi ketika "
      "harus menilai keterlibatan mahasiswa dari log LMS yang besar dan tidak terbaca. Log Moodle "
      "mencatat setiap kejadian, tetapi tidak memberikan ringkasan yang dapat ditindaklanjuti. "
      "EduTrack mengubah log tersebut menjadi tiga lapis informasi: keterlibatan (engagement), "
      "pola belajar (klaster), dan risiko akademik (skor risiko dan EWS).")
    P("Sistem terdiri atas dua layanan runtime yang dipisahkan dengan sengaja. Aplikasi Laravel "
      "menangani autentikasi, otorisasi, impor, aturan bisnis, dashboard, dan ekspor. Layanan "
      "analytics berbasis Python dan FastAPI menangani perhitungan engagement, klasterisasi "
      "K-Means, dan skor risiko. Layanan Python tidak pernah mengakses basis data secara langsung; "
      "Laravel mengirim data teragregasi dan menerima hasil dalam bentuk JSON, lalu menyimpannya. "
      "Pemisahan ini membuat logika analitik dapat diuji dan diganti tanpa mengubah aplikasi web.")
    FIG("2.1", "arsitektur.png", "Arsitektur umum EduTrack dan aliran data antarkomponen", 14.6)
    P("Gambar 2.1 menunjukkan lima komponen utama. Pengguna berinteraksi melalui antarmuka web "
      "berbasis Blade, Tailwind CSS, dan Vite. Antarmuka memanggil aplikasi Laravel melalui HTTP "
      "pada lingkungan lokal dan HTTPS pada lingkungan produksi. "
      "Laravel menyimpan data pada MySQL dan memanggil layanan analytics melalui HTTP dengan "
      "kontrak JSON versi 3.1. Apabila layanan analytics tidak tersedia, Laravel tetap menampilkan "
      "dashboard dan menyatakan bahwa skor belum dihitung, bukan menampilkan status aman palsu.")
    TABLE("2.1", "Aktor sistem dan tanggung jawabnya",
          ["Aktor", "Jenis", "Tanggung jawab utama"],
          [
              ("Admin", "Pengguna", "Mengelola akun, penugasan, impor log, dan riwayat import."),
              ("Dosen", "Pengguna", "Melihat dashboard kelas dalam cakupannya, menindaklanjuti EWS, dan mengekspor laporan."),
              ("Kaprodi", "Pengguna", "Melihat ringkasan kelas, EWS, aktivitas dosen, dan pemantauan unggahan berdasarkan mata kuliah."),
              ("Layanan Analytics", "Aktor sistem", "Menghitung engagement, klaster, dan risiko atas permintaan Laravel."),
              ("Mahasiswa", "Bukan pengguna", "Objek analitik; identitasnya berasal dari log dan roster tanpa akun."),
          ],
          [3.2, 2.8, 9.0], size=8.6, first_col_bold=True)

    H("Proses Bisnis Sistem", 2)
    P("Proses bisnis utama EduTrack berjalan dari unggahan log hingga keputusan tindak lanjut. "
      "Alur ini melibatkan Admin sebagai pemasok data, sistem sebagai pengolah, dan Dosen atau "
      "Kaprodi sebagai pengambil keputusan. Gambar 2.2 merangkum enam tahap tersebut.")
    FIG("2.2", "alur-bisnis.png", "Alur proses bisnis utama EduTrack", 15.0)
    TABLE("2.2", "Tahapan proses bisnis sistem",
          ["Tahap", "Pelaku", "Aktivitas", "Keluaran"],
          [
              ("1", "Admin", "Mengunggah berkas log CSV/XLSX pada tab Upload Log.", "Berkas diterima dan dipratinjau."),
              ("2", "Sistem", "Memvalidasi header, mendeteksi pemisah, dan menormalkan waktu.", "Baris valid atau daftar masalah."),
              ("3", "Sistem", "Menyimpan log, menolak duplikat melalui sidik jari unik, dan mencatat batch.", "log_aktivitas dan import_batches terisi."),
              ("4", "Sistem", "Mengirim agregat ke layanan analytics dan menerima hasil.", "Engagement, klaster, dan risiko."),
              ("5", "Sistem", "Menyimpan hasil analitik per mahasiswa, mata kuliah, dan periode.", "hasil_analitik terisi."),
              ("6", "Dosen/Kaprodi", "Membaca dashboard, menindaklanjuti EWS, dan mengekspor laporan.", "Keputusan akademik dan laporan."),
          ],
          [1.2, 2.4, 7.4, 4.0], size=8.4)
    P("Pada data nyata, proses ini telah dijalankan untuk tiga batch. Batch pertama memuat "
      "131.767 baris dan menyimpan 92.901 baris dengan 38.866 duplikat. Batch kedua memuat 52.491 "
      "baris dan menyimpan 38.287 baris dengan 14.204 duplikat. Batch ketiga memuat berkas yang "
      "sama dengan batch pertama sehingga seluruh 131.767 baris terdeteksi duplikat dan batch "
      "ditandai gagal. Perilaku ini menunjukkan bahwa deduplikasi bekerja lintas batch, bukan "
      "hanya di dalam satu berkas.")

    H("Karakteristik Pengguna", 2)
    P("Pengguna EduTrack memiliki latar belakang dan kebutuhan yang berbeda. Tabel 2.3 merangkum "
      "karakteristik, hak akses, dan tingkat kemampuan teknis yang diasumsikan.")
    TABLE("2.3", "Karakteristik pengguna sistem",
          ["Pengguna", "Deskripsi", "Hak akses", "Tingkat teknis"],
          D.USERS, [2.6, 4.2, 5.6, 2.6], size=8.4, first_col_bold=True)

    H("Batasan", 2)
    P("Batasan berikut memengaruhi keputusan perancangan dan harus dipahami sebelum sistem "
      "dikembangkan lebih lanjut.")
    TABLE("2.4", "Batasan sistem",
          ["Aspek", "Batasan", "Dampak"],
          [
              ("Sumber data", "Log berasal dari ekspor Moodle; tidak ada akses langsung ke basis data LMS.", "Data harus diimpor manual oleh Admin dan bergantung pada kelengkapan ekspor."),
              ("Peristiwa login", "Log Moodle yang dipakai tidak memuat peristiwa login mahasiswa.", "Ukuran login diganti dengan mahasiswa berbeda yang beraktivitas per hari."),
              ("Peristiwa forum", "Log tidak memuat unggahan forum; hanya pembukaan modul forum.", "Kolom forum tidak dipakai menilai mahasiswa dan keterbatasan ditulis terbuka."),
              ("Akun mahasiswa", "Mahasiswa tidak memiliki akun, email, atau password.", "Identitas mahasiswa hanya NIM dan nama pada roster."),
              ("Jendela analisis", "Analisis memakai satu semester penuh, bukan per bulan.", "Analisis per bulan membuat hampir semua mahasiswa terbaca berisiko tinggi."),
              ("Ambang EWS", "Ambang tersimpan dan dapat diubah untuk peran Dosen dan Kaprodi.", "Status dihitung dari skor risiko dan ambang peran; level analytics hanya menjadi cadangan bila skor belum tersedia."),
              ("Layanan analytics", "Layanan Python berjalan terpisah dan dapat mati.", "Dashboard wajib memiliki fallback dan tidak boleh menampilkan status aman palsu."),
              ("Ekstensi ZIP", "Ekstensi zip tidak tersedia pada lingkungan uji tertentu.", "Berkas XLSX dikonversi ke CSV lebih dahulu melalui skrip Python."),
          ],
          [2.6, 6.4, 6.0], size=8.4, first_col_bold=True)

    H("Rancangan Lingkungan Implementasi", 2)
    P("Lingkungan implementasi terdiri atas komponen pengembangan, komponen runtime, dan "
      "komponen pengujian. Tabel 2.5 merangkum versi teknologi yang benar-benar dipakai pada "
      "lingkungan pengembangan per Desember 2026.")
    TABLE("2.5", "Rancangan lingkungan implementasi",
          ["Komponen", "Teknologi/versi", "Keterangan"],
          D.ENV_ROWS, [3.4, 5.6, 6.0], size=8.4, first_col_bold=True)
    P("Seluruh komponen dijalankan pada satu mesin pengembangan dengan dua proses terpisah, yaitu "
      "Laravel pada 127.0.0.1:8000 dan layanan analytics pada 127.0.0.1:8001. Pemisahan port "
      "memudahkan pengujian fallback: layanan analytics dapat dihentikan tanpa menghentikan "
      "aplikasi web. Pada lingkungan produksi, kedua proses dapat ditempatkan pada mesin yang "
      "sama atau dipisahkan sesuai kebutuhan.")


# ---------------------------------------------------------------------------
# BAB 3 — Deskripsi Rinci Kebutuhan
# ---------------------------------------------------------------------------
def bab3():
    H("Deskripsi Rinci Kebutuhan", 1)

    H("Deskripsi Fungsional", 2)
    P("Kebutuhan fungsional pada dokumen ini disajikan dalam bentuk konsolidasi. Dokumen asli "
      "memuat 27 kebutuhan fungsional (FR-01 sampai FR-27). Karena beberapa kebutuhan merupakan "
      "satu alur kerja yang tidak masuk akal dipisahkan, 27 kebutuhan tersebut dipadatkan menjadi "
      "19 Kebutuhan Fungsional Konsolidasi (FRK). Pemadatan tidak menghilangkan kebutuhan asli; "
      "kolom asal pada dokumen kerja tetap mencatat FR mana yang digabung.")
    P("Tabel 3.1 memuat seluruh FRK beserta aktor dan status implementasinya. Status disusun "
      "berdasarkan audit kode, pemeriksaan basis data, dan hasil pengujian, bukan berdasarkan "
      "asumsi.")
    TABLE("3.1", "Kebutuhan fungsional konsolidasi EduTrack",
          ["ID", "Kebutuhan fungsional", "Deskripsi", "Aktor", "Status"],
          D.FRK_ROWS, [1.5, 4.2, 5.5, 2.2, 1.6], size=8.0, first_col_bold=True)
    NOTE(D.FRK_STATUS_NOTE)

    H("Use Case Diagram", 3)
    P("Use case diagram menggambarkan interaksi antara aktor dan fungsi sistem. EduTrack memiliki "
      "tiga aktor manusia (Admin, Dosen, Kaprodi), satu aktor umum (Pengguna) yang mencakup "
      "ketiganya untuk autentikasi dan perubahan password, serta satu aktor sistem berupa Layanan "
      "Analytics. Gambar 3.1 menampilkan sebelas use case utama.")
    FIG("3.1", "usecase.png", "Use case diagram EduTrack", 15.0)
    P("Admin berfokus pada penyiapan data: kelola akun, atur penugasan dan akses, impor log, serta "
      "melihat riwayat import. Dosen dan Kaprodi berbagi use case membaca dashboard, melihat EWS, "
      "dan mengekspor laporan; Dosen memiliki tambahan use case tindak lanjut EWS. Use case "
      "menghitung engagement, klaster, dan risiko dijalankan oleh Layanan Analytics sebagai aktor "
      "sistem dan dipicu secara tidak langsung melalui include dari use case dashboard.")
    TABLE("3.2", "Daftar use case dan keterkaitannya dengan FRK",
          ["Kode", "Nama use case", "Aktor utama", "FRK terkait"],
          D.UC_ROWS, [1.5, 5.6, 4.0, 3.9], size=8.4, first_col_bold=True)

    H("Use Case Autentikasi", 3)
    P("Use case autentikasi adalah pintu masuk seluruh interaksi. Sistem tidak menyediakan "
      "pendaftaran mandiri; akun hanya dibuat oleh Admin. Pendekatan ini menghilangkan risiko "
      "pembuatan akun admin oleh pihak yang tidak berwenang.")
    SCENARIO("3.3", D.SCENARIOS[0])

    H("Use Case Kelola Akun", 3)
    P("Use case kelola akun memungkinkan Admin mengelola akun Dosen dan Kaprodi, termasuk "
      "menetapkan izin akses per mata kuliah. Izin per mata kuliah bersifat dinamis: kelas yang "
      "dibuat setelah izin diberikan otomatis termasuk dalam cakupan Dosen.")
    SCENARIO("3.4", D.SCENARIOS[1])

    H("Use Case Impor dan Validasi Log", 3)
    P("Use case impor adalah alur paling kritis karena menjadi sumber seluruh analitik. "
      "Kesalahan pada tahap ini akan merambat ke dashboard dan laporan. Karena itu, validasi "
      "dilakukan sebelum penyimpanan, deduplikasi dijaga di level basis data, dan setiap kegagalan "
      "dicatat pada batch serta tabel error.")
    SCENARIO("3.5", D.SCENARIOS[2])

    H("Use Case Lihat Dashboard dan Statistik", 3)
    P("Use case ini menyajikan ringkasan aktivitas, engagement, klaster, dan risiko. Cakupan data "
      "ditentukan di server melalui scopeUntukPengguna, sehingga kelas di luar wewenang tidak "
      "pernah ikut dihitung walaupun pengguna mencoba mengubah parameter pada URL.")
    SCENARIO("3.6", D.SCENARIOS[3])

    H("Use Case Lihat EWS dan Tindak Lanjut", 3)
    P("Use case EWS menghubungkan hasil analitik dengan tindakan akademik. Dosen dapat melihat "
      "mahasiswa berisiko, memahami komponen yang menyebabkan risiko, dan mencatat tindak lanjut. "
      "Status EWS dihitung Laravel dari skor risiko dan ambang tersimpan untuk peran pengguna. "
      "Ambang dapat diubah Admin untuk Dosen dan Kaprodi, serta oleh Kaprodi untuk perannya sendiri. "
      "Jika skor risiko belum tersedia, level analytics hanya dipakai sebagai cadangan; tanpa keduanya, "
      "status ditampilkan sebagai Belum dihitung.")
    SCENARIO("3.7", D.SCENARIOS[4])

    H("Use Case Ekspor Laporan EWS", 3)
    P("Use case ekspor memungkinkan Dosen mengunduh laporan sesuai filter dan cakupan yang sedang "
      "aktif. Laporan CSV memakai BOM agar karakter UTF-8 terbaca benar pada Excel, sedangkan "
      "laporan PDF ditujukan untuk arsip dan rapat program studi.")
    SCENARIO("3.8", D.SCENARIOS[5])

    H("Use Case Lain", 3)
    P("Empat use case lain diringkas pada Tabel 3.9 karena alurnya lebih pendek dan tidak "
      "memerlukan penjabaran langkah sebanyak use case utama.")
    TABLE("3.9", "Ringkasan use case lain",
          ["Kode", "Nama", "Ringkasan alur", "FRK"],
          D.UC_OTHER_ROWS, [1.5, 4.0, 7.6, 1.9], size=8.3, first_col_bold=True)

    H("Deskripsi Kebutuhan Non Fungsional", 2)
    P("Kebutuhan non-fungsional menentukan mutu sistem dan menjadi dasar pengujian yang tidak "
      "tercakup oleh kasus uji fungsional. Tabel 3.10 memuat dua belas NFR beserta target dan "
      "cara verifikasinya.")
    TABLE("3.10", "Kebutuhan non-fungsional sistem",
          ["ID", "Kategori", "Uraian", "Target/ukuran", "Verifikasi"],
          D.NFR_ROWS, [1.4, 2.1, 4.7, 4.3, 2.5], size=8.0, first_col_bold=True)
    P("Dua NFR yang paling menentukan arsitektur adalah NFR-04 dan NFR-07. NFR-04 memaksa "
      "adanya fallback ketika layanan analytics mati, sehingga dashboard tidak pernah berbohong "
      "dengan menampilkan status aman. NFR-07 memaksa deduplikasi dilakukan di level basis data "
      "melalui kolom sidik_jari yang unik, bukan hanya di kode aplikasi, sehingga import ulang "
      "tidak dapat menggandakan data walaupun dijalankan dari dua proses berbeda.")


# ---------------------------------------------------------------------------
# BAB 4 — Deskripsi Kelas-Kelas
# ---------------------------------------------------------------------------
def bab4():
    H("Deskripsi Kelas-Kelas", 1)
    P("Bab ini menjelaskan struktur kelas pada aplikasi dari dua sudut pandang. Sudut pandang "
      "pertama adalah kelas domain yang dipetakan langsung ke tabel basis data melalui ORM "
      "Eloquent. Sudut pandang kedua adalah kelas layanan yang memuat logika bisnis dan tidak "
      "memiliki tabel sendiri. Pemisahan ini menjaga model tetap sederhana dan menempatkan "
      "perhitungan pada kelas yang dapat diuji secara terpisah.")

    H("Class Diagram", 2)
    P("Class diagram domain inti ditunjukkan pada Gambar 4.1. Kelas User, Prodi, Fakultas, "
      "MataKuliah, Kelas, dan Enrollment membentuk inti akademik. EwsTindakLanjut berhubungan "
      "secara logis dengan hasil analitik melalui NIM dan kode mata kuliah.")
    FIG("4.1", "class-domain.png", "Class diagram domain inti", 15.0)
    P("Gambar 4.2 menampilkan kelas impor, analitik, dan layanan. ImportBatch, LogAktivitas, dan "
      "LogImportError membentuk rantai keterlacakan data. EwsThreshold menyimpan ambang per peran, "
      "sedangkan PenentuStatusEws menerapkan ambang itu pada skor risiko. AnalyticsService dan "
      "StatistikKelas berada di sisi layanan dan tidak menyimpan data sendiri.")
    FIG("4.2", "class-import.png", "Class diagram impor, analitik, dan layanan", 14.6)
    P("Tabel 4.1 merangkum seluruh kelas beserta stereotip dan tanggung jawab utamanya.")
    kelas_rows = [(c["nama"], c["stereotype"], c["desc"].split(".")[0] + ".") for c in D.CLASSES]
    kelas_rows += [(s[0], s[1], s[2]) for s in D.SERVICES]
    TABLE("4.1", "Daftar kelas dan tanggung jawabnya",
          ["Kelas", "Stereotip", "Tanggung jawab utama"],
          kelas_rows, [3.4, 2.0, 9.6], size=8.2, first_col_bold=True)

    nomor = 2
    for c in D.CLASSES:
        H(f"Class {c['nama']}", 2)
        P(c["desc"])
        TABLE(f"4.{nomor}", f"Atribut kelas {c['nama']}",
              ["Atribut", "Tipe", "Keterangan"],
              c["attrs"], [3.4, 3.0, 8.6], size=8.2, first_col_bold=True)
        P(c["methods"], bold_lead="Metode dan relasi: ")
        nomor += 1

    H("Class Layanan", 2)
    P("Kelas layanan tidak dipetakan ke tabel, tetapi memegang sebagian besar logika bisnis. "
      "Tabel 4.13 merangkum kelas layanan beserta metode utamanya.")
    TABLE("4.13", "Kelas layanan dan metode utama",
          ["Kelas", "Stereotip", "Tanggung jawab", "Metode/konstanta"],
          D.SERVICES, [3.2, 1.6, 5.7, 4.5], size=8.0, first_col_bold=True)

    H("State Machine Diagram", 2)
    P("Dua objek memiliki siklus hidup yang penting untuk dipahami: batch import dan tindak "
      "lanjut EWS. Keduanya memengaruhi apakah data boleh dipercaya dan apakah tindakan akademik "
      "sudah tercatat.")
    P("Gambar 4.3 menunjukkan siklus hidup batch import. Batch dibuat saat berkas diunggah, "
      "berpindah ke status diproses setelah header dinyatakan valid, lalu berakhir pada status "
      "berhasil atau gagal. Tidak ada transisi keluar dari kedua status akhir; unggah ulang selalu "
      "membuat batch baru sehingga riwayat tetap utuh.")
    FIG("4.3", "state-import.png", "State machine diagram batch import", 14.6)
    TABLE("4.14", "Transisi state batch import",
          ["State asal", "Kondisi", "State tujuan", "Pemicu"],
          D.STATE_IMPORT, [2.6, 5.2, 2.6, 4.6], size=8.4, first_col_bold=True)
    P("Gambar 4.4 menunjukkan siklus hidup tindak lanjut EWS. Status tindak lanjut disimpan "
      "terpisah dari status EWS. Status EWS dihitung Laravel dari skor risiko dan ambang peran "
      "yang tersimpan; status tindak lanjut mencatat apakah Dosen sudah menghubungi mahasiswa. "
      "Pemisahan ini mencegah hilangnya catatan ketika hasil analitik atau ambang berubah.")
    FIG("4.4", "state-ews.png", "State machine diagram tindak lanjut EWS", 14.6)
    TABLE("4.15", "Transisi state tindak lanjut EWS",
          ["State asal", "Kondisi", "State tujuan", "Pemicu"],
          D.STATE_EWS, [2.6, 5.2, 2.6, 4.6], size=8.4, first_col_bold=True)


# ---------------------------------------------------------------------------
# BAB 5 — Deskripsi Data
# ---------------------------------------------------------------------------
def bab5():
    H("Deskripsi Data", 1)
    P("Basis data EduTrack bernama db_analytic dan terdiri atas 14 tabel domain. Tabel domain "
      "adalah tabel yang menyimpan data akademik, log, hasil analitik, dan tindak lanjut. Tabel "
      "infrastruktur Laravel seperti cache, jobs, sessions, dan migrations tidak dibahas karena "
      "bukan bagian dari domain masalah.")

    H("Entity-Relationship Diagram", 2)
    P("ERD dipecah menjadi tiga gambar agar tetap terbaca pada ukuran halaman A4. Gambar 5.1 "
      "menampilkan relasi akademik dari fakultas sampai kelas. Gambar 5.2 menampilkan relasi akses "
      "dan mahasiswa. Gambar 5.3 menampilkan relasi impor log, hasil analitik, tindak lanjut, dan ambang EWS.",
      keep_together=True)
    FIG("5.1", "erd-academic.png", "ERD akademik: fakultas sampai kelas", 15.0)
    FIG("5.2", "erd-access.png", "ERD akses dan mahasiswa", 15.0)
    FIG("5.3", "erd-analytics.png", "ERD impor log, hasil analitik, tindak lanjut, dan ambang EWS", 15.0)
    P("Pada Gambar 5.3, garis putus-putus menunjukkan relasi logis tanpa foreign key fisik. "
      "Relasi hasil analitik dan tindak lanjut memakai NIM serta kode mata kuliah, bukan ID tabel. "
      "Tabel ews_thresholds terhubung secara fisik ke users melalui updated_by; nilainya boleh "
      "kosong sebelum ambang diubah. Relasi logis dipertahankan oleh kode aplikasi agar hasil tetap "
      "terbaca ketika roster atau konteks akademik berubah.")

    H("Daftar Tabel", 2)
    P("Tabel 5.1 memuat daftar 14 tabel domain beserta deskripsi singkat, kunci utama, dan jumlah "
      "baris pada basis data per Desember 2026. Jumlah baris disertakan agar pembaca dapat menilai "
      "skala data yang benar-benar diuji, bukan data contoh.")
    TABLE("5.1", "Daftar tabel basis data db_analytic",
          ["No", "Nama tabel", "Deskripsi", "Kunci utama", "Jumlah baris"],
          [(i, t["nama"], t["desc"], t["pk"], t["jumlah"])
           for i, t in enumerate(D.DB_TABLES, 1)],
          [1.0, 3.2, 6.6, 2.0, 2.2], size=8.2,
          body_align=WD_ALIGN_PARAGRAPH.LEFT)
    NOTE("Jumlah baris log_import_errors adalah 0 karena seluruh baris pada tiga batch nyata "
         "berhasil diproses atau terdeteksi sebagai duplikat; tidak ada baris yang ditolak karena "
         "format. Tabel tetap disediakan untuk menampung kesalahan pada impor berikutnya.")

    H("Struktur Tabel", 2)
    P("Subbab ini merinci setiap tabel domain. Kolom “Null” menyatakan apakah kolom boleh berisi "
      "NULL, kolom “Key” menyatakan kunci utama (PK), kunci asing (FK), indeks (MUL), atau unik "
      "(UNI), dan kolom “Default” menyatakan nilai bawaan.")
    for i, t in enumerate(D.DB_TABLES, 2):
        H(f"Struktur Tabel {t['nama']}", 3)
        P(t["desc"])
        TABLE(f"5.{i}", f"Struktur tabel {t['nama']}",
              ["Kolom", "Tipe", "Null", "Key", "Default", "Keterangan"],
              t["cols"], [3.1, 3.2, 1.1, 1.2, 1.9, 4.5], size=7.9)

    H("Skema Relasi Antar Tabel", 2)
    P("Tabel 5.16 merangkum relasi antar tabel, termasuk relasi fisik yang dijaga foreign key dan "
      "relasi logis yang dijaga kode aplikasi. Kardinalitas ditulis dari sudut tabel asal ke tabel "
      "tujuan.")
    TABLE("5.16", "Skema relasi antar tabel",
          ["Tabel asal", "Kolom", "Tabel tujuan", "Kolom", "Kardinalitas", "Jenis", "Keterangan"],
          [(a, b, c, d, e, f, g) for (a, b, c, d, e, f, g) in D.RELATIONS],
          [2.6, 2.2, 2.6, 2.3, 1.95, 1.0, 2.35], size=7.0, first_col_bold=True)
    P("Relasi fisik memastikan bahwa penghapusan data induk tidak meninggalkan data anak yang "
      "menggantung. Relasi logis pada hasil analitik dan tindak lanjut sengaja tidak memakai "
      "foreign key karena kedua tabel tersebut menyimpan salinan identitas akademik (NIM dan kode "
      "mata kuliah) yang harus tetap terbaca walaupun data akademik berubah. Konsistensi relasi "
      "logis dijaga oleh kode aplikasi dan diuji melalui kasus uji keterunutan.")


# ---------------------------------------------------------------------------
# BAB 6 — Perancangan Antarmuka
# ---------------------------------------------------------------------------
def antarmuka(nomor_gambar, nomor_tabel, judul, file, deskripsi, komponen, width=14.6):
    H(judul, 2)
    P(deskripsi)
    FIG(nomor_gambar, file, f"Antarmuka {judul.replace('Antarmuka ', '').lower()}", width)
    TABLE(nomor_tabel, f"Komponen antarmuka {judul.replace('Antarmuka ', '').lower()}",
          ["Komponen", "Fungsi", "Perilaku"],
          komponen, [3.4, 5.2, 6.4], size=8.3, first_col_bold=True)



def antarmuka_tanpa_gambar(nomor_tabel, judul, deskripsi, komponen):
    H(judul, 2)
    P(deskripsi)
    TABLE(nomor_tabel, f"Komponen {judul.lower()}",
          ["Komponen", "Fungsi", "Perilaku"],
          komponen, [3.4, 5.2, 6.4], size=8.3, first_col_bold=True)


def bab6():
    H("Perancangan Antarmuka", 1)
    P("Bab ini menampilkan antarmuka utama EduTrack berdasarkan tangkapan layar aplikasi "
      "yang berjalan pada data nyata. Seluruh antarmuka memakai palet resmi navy, royal, sapphire, "
      "emas, krem, dan putih gading, serta berbahasa Indonesia. Tampilan dirancang responsif: pada "
      "layar desktop 1366x768 dan layar ponsel 390x844 tidak ditemukan overflow horizontal maupun "
      "error konsol. Pada peran Dosen, seluruh menu sidebar dijelaskan agar cakupan halaman per pengguna "
      "terlihat lengkap.")

    antarmuka(
        "6.1", "6.1", "Antarmuka Login", "skppl-login.png",
        "Halaman login memakai dua panel. Panel kiri berisi logo, tagline \"Pantau, pahami, "
        "tingkatkan pembelajaran.\", dan ilustrasi grafik. Panel kanan berisi formulir email dan "
        "password. Peran tidak dipilih pada formulir karena sistem membacanya dari akun, sehingga "
        "pengguna tidak dapat mengaku sebagai peran lain.",
        [
            ("Panel identitas", "Menampilkan merek dan tagline.", "Panel kiri disembunyikan kartu grafiknya pada layar kecil agar formulir tetap terlihat."),
            ("Email", "Menerima alamat email akun.", "Nilai dipertahankan saat login gagal melalui old('email')."),
            ("Password", "Menerima kata sandi.", "Tidak pernah ditampilkan kembali setelah dikirim."),
            ("Ingat saya", "Mempertahankan sesi.", "Mengirim remember=1 dan membuat cookie remember_web_*."),
            ("Tombol Masuk", "Mengirim formulir ke route login.", "Menampilkan pesan kesalahan yang sama untuk password salah dan akun nonaktif."),
            ("Tautan lupa password", "Menjelaskan prosedur reset.", "Menampilkan keterangan bahwa reset dilakukan Admin, bukan tautan yang tampak berfungsi."),
        ])

    antarmuka(
        "6.2", "6.2", "Antarmuka Dashboard Admin", "skppl-admin-dashboard.png",
        "Dashboard Admin menyatukan seluruh menu pengelolaan dalam satu halaman berbentuk tab. "
        "Pendekatan ini mengurangi waktu perpindahan antarhalaman dan menjaga konteks pekerjaan "
        "Admin. Setiap panel dirender sekaligus, sedangkan kelas hidden hanya mengatur tampilan.",
        [
            ("Sidebar", "Berisi Dashboard, Upload Log, Kelola Akun, Penugasan, dan Riwayat Import.", "Berpindah tab/halaman sesuai menu."),
            ("Kartu ringkasan", "Menampilkan jumlah akun, kelas, dan batch.", "Diperbarui dari data basis data."),
            ("Panel aktif", "Menampilkan isi tab yang dipilih.", "Notifikasi flash hanya tampil pada tab aktif."),
            ("Header profil", "Menampilkan identitas pengguna dan tombol keluar.", "Logout memanggil Auth::logout() dan meregenerasi token."),
        ])

    antarmuka(
        "6.3", "6.3", "Antarmuka Upload Log", "skppl-admin-upload.png",
        "Halaman Upload Log digunakan Admin untuk mengunggah berkas log LMS (CSV/XLSX). "
        "Sebelum data disimpan, sistem menampilkan pratinjau header, jumlah baris/kolom, dan "
        "masalah yang terdeteksi. Admin juga dapat mengisi konteks tahun ajaran dan semester "
        "(1 sampai 8) sebagai metadata batch; kolom ini opsional dan tidak dibaca dari isi log.",
        [
            ("Input berkas", "Memilih file log CSV/XLSX.", "Format/ukuran tidak valid ditolak dengan pesan jelas."),
            ("Tahun Ajaran", "Mengisi atau memilih tahun ajaran batch.",             "opsional; bisa pilih daftar atau isi manual (termasuk tahun lampau)."),
                ("Semester", "Memilih semester 1 sampai 8.", "Opsional; disimpan sebagai label konteks batch dan dipakai saat sinkronisasi kelas."),
            ("Tombol pratinjau/unggah", "Memvalidasi header dan menampilkan pratinjau.", "Header tidak cocok menampilkan daftar kolom wajib/opsional yang bermasalah."),
            ("Ringkasan pratinjau", "Menampilkan jumlah baris, kolom, dan masalah.", "Admin memutuskan simpan atau batal sebelum import final."),
            ("Aksi simpan", "Menyimpan data yang lolos validasi.", "Baris duplikat/tidak valid dilewati dan dihitung pada ringkasan batch."),
        ])

    antarmuka(
        "6.4", "6.4", "Antarmuka Kelola Akun", "skppl-admin-akun.png",
        "Halaman Kelola Akun menampilkan daftar akun Dosen dan Kaprodi beserta status dan izin mata "
        "kuliah. Admin dapat menambah akun, mengubah data, mengaktifkan atau menonaktifkan akun, "
        "serta mereset password. Password awal akun baru adalah password123 dan dapat diganti "
        "pemiliknya melalui tab Settings.",
        [
            ("Pencarian", "Menyaring daftar berdasarkan nama atau email.", "Form menuju /admin/akun agar tidak menyaring tab lain."),
            ("Tabel akun", "Menampilkan nama, email, nomor induk, peran, dan status.", "Status nonaktif mencegah login tanpa menghapus riwayat."),
            ("Izin mata kuliah", "Mencentang mata kuliah per Dosen.", "Kelas baru pada mata kuliah tersebut otomatis ikut terlihat."),
            ("Tombol tambah/ubah", "Membuka formulir akun.", "Validasi keunikan email dan nomor induk dilakukan di server."),
            ("Tombol reset password", "Mengembalikan password ke password123.", "Hanya berlaku untuk Dosen dan Kaprodi, bukan Admin."),
        ])

    antarmuka(
        "6.5", "6.5", "Antarmuka Riwayat Import", "skppl-admin-riwayat.png",
        "Halaman Riwayat Import menampilkan seluruh batch yang pernah diunggah, termasuk batch "
        "yang gagal. Setiap baris memuat nama berkas, konteks tahun ajaran/semester (bila diisi), "
        "jumlah baris, jumlah berhasil, duplikat, gagal, dan status. Berkas asli dapat diunduh kembali "
        "untuk keperluan audit.",
        [
            ("Daftar batch", "Menampilkan seluruh riwayat impor.", "Batch gagal tetap ditampilkan dengan alasannya."),
            ("Konteks batch", "Menampilkan Tahun Ajaran dan Semester batch.", "Kolom kosong bila Admin tidak mengisi konteks saat upload."),
            ("Kolom statistik", "Menampilkan jumlah baris, berhasil, duplikat, gagal.", "Angka berasal langsung dari import_batches."),
            ("Status", "Menandai menunggu, diproses, berhasil, atau gagal.", "Warna status konsisten dengan komponen lain."),
            ("Unduh berkas", "Mengambil berkas asli batch.", "Berguna untuk membandingkan hasil impor dengan sumber."),
        ])

    antarmuka(
        "6.6", "6.6", "Antarmuka Dashboard Dosen", "skppl-dosen-dashboard.png",
        "Dashboard Dosen adalah halaman utama setelah Dosen login. Halaman ini menampilkan sapaan "
        "nama dosen, ringkasan kelas yang diampu/diizinkan, filter, kartu aktivitas, blok per kelas, "
        "daftar materi paling sering/jarang diakses, serta daftar pekerjaan \"Perlu perhatian\".",
        [
            ("Sidebar Dosen", "Menu: Dashboard, Pengumpulan Tugas, Keaktifan Mahasiswa, EWS, Tindak Lanjut, Pengaturan.", "Menu aktif ditandai warna amber; navigasi tab mempertahankan konteks halaman Dosen."),
            ("Sapaan & identitas", "Menampilkan nama dosen yang login.", "Nama diambil dari akun pengguna (field nama), bukan email."),
            ("Filter", "Menyaring mata kuliah, kelas asal, jenis, dan rentang tanggal.", "Nilai di luar pilihan diabaikan, bukan mengosongkan halaman."),
            ("Kartu aktivitas", "Menampilkan tiga donat aktivitas dan counter ringkasan.", "Angka/grafik dianimasikan dari 0 saat halaman dimuat; nilai akhir tetap benar."),
            ("Blok kelas", "Menampilkan statistik per kelas.", "Cakupan mengikuti scopeUntukPengguna (dosen melihat kelas mata kuliah yang diampu/diizinkan)."),
            ("Daftar materi", "Menampilkan materi paling sering dan jarang diakses.", "Hanya nama berawalan Modul atau Materi yang dihitung."),
            ("Perlu perhatian", "Menampilkan maksimal 10 mahasiswa paling berisiko.", "Jika skor belum ada, alasan dinyatakan eksplisit."),
        ])

    antarmuka_tanpa_gambar(
        "6.7", "Antarmuka Pengumpulan Tugas Dosen",
        "Halaman Pengumpulan Tugas menampilkan matriks/status pengumpulan tugas mahasiswa per kelas. "
        "Dosen memakai halaman ini untuk melihat siapa yang sudah mengumpulkan, terlambat, atau belum mengumpulkan.",
        [
            ("Filter kelas/mata kuliah", "Membatasi data ke kelas yang relevan.", "Hanya kelas dalam cakupan dosen yang ditampilkan."),
            ("Matriks/tabel tugas", "Menampilkan status pengumpulan per mahasiswa/tugas.", "Status dibaca dari log aktivitas LMS yang sudah diimpor."),
            ("Ringkasan", "Menampilkan jumlah terkumpul/belum/terlambat.", "Angka mengikuti filter aktif."),
        ])

    antarmuka_tanpa_gambar(
        "6.8", "Antarmuka Keaktifan Mahasiswa Dosen",
        "Halaman Keaktifan Mahasiswa menampilkan detail aktivitas mahasiswa: jumlah event, hari aktif, "
        "akses materi, partisipasi, dan indikator keterlibatan lain yang tersedia dari log LMS.",
        [
            ("Filter periode/kelas", "Menyaring data ke periode dan kelas tertentu.", "Data di luar cakupan dosen tidak ditampilkan."),
            ("Tabel keaktifan", "Menampilkan metrik keaktifan per mahasiswa.", "Kolom mengikuti metrik yang tersedia pada data log; nilai kosong ditampilkan apa adanya."),
            ("Keterangan metrik", "Menjelaskan arti metrik/kolom.", "Membantu dosen membaca angka tanpa menebak definisi."),
        ])

    antarmuka(
        "6.9", "6.9", "Antarmuka EWS Dosen", "skppl-dosen-ews.png",
        "Tab EWS menampilkan mahasiswa berisiko beserta engagement, skor risiko, status EWS, "
        "klaster, dan status tindak lanjut. Daftar diurutkan dari risiko tertinggi. Dosen dapat "
        "memfilter status, membuka rincian, dan mencatat tindak lanjut.",
        [
            ("Filter status", "Menyaring prioritas, semua, atau status tertentu.", "Filter dijalankan di server sesuai cakupan."),
            ("Tabel mahasiswa", "Menampilkan NIM, nama, kelas, engagement, risiko, dan status.", "Mahasiswa tanpa skor berstatus Belum dihitung."),
            ("Aksi tindak lanjut", "Membuka formulir status dan catatan.", "Menyimpan ke ews_tindak_lanjut per dosen dan NIM."),
            ("Ekspor", "Mengunduh CSV atau PDF.", "Mengikuti filter dan cakupan yang sedang aktif."),
        ])

    antarmuka_tanpa_gambar(
        "6.10", "Antarmuka Tindak Lanjut Dosen",
        "Halaman Tindak Lanjut menampilkan riwayat dan daftar tindak lanjut mahasiswa berisiko. "
        "Dosen dapat meninjau status tindak lanjut (belum/sudah dihubungi), catatan, dan memperbarui tindak lanjut.",
        [
            ("Daftar tindak lanjut", "Menampilkan mahasiswa yang perlu atau sudah ditindaklanjuti.", "Data dibatasi ke cakupan dosen."),
            ("Status & catatan", "Menampilkan/mengubah status dan catatan tindak lanjut.", "Perubahan disimpan per dosen, NIM, dan mata kuliah."),
            ("Pencarian/filter", "Mempercepat pencarian mahasiswa.", "Filter tidak menampilkan data di luar akses dosen."),
        ])

    antarmuka_tanpa_gambar(
        "6.11", "Antarmuka Pengaturan Dosen",
        "Halaman Pengaturan Dosen dipakai untuk pengaturan akun yang relevan bagi dosen, termasuk perubahan password.",
        [
            ("Informasi akun", "Menampilkan identitas akun yang sedang login.", "Data dibaca dari sesi pengguna."),
            ("Ubah password", "Form password lama, baru, dan konfirmasi.", "Password lama diverifikasi; password baru disimpan sebagai hash."),
            ("Notifikasi", "Menampilkan hasil sukses/gagal.", "Kesalahan validasi ditampilkan spesifik per field."),
        ])

    antarmuka(
        "6.12", "6.12", "Antarmuka Dashboard Kaprodi", "skppl-kaprodi-dashboard.png",
        "Dashboard Kaprodi menampilkan statistik seluruh kelas pada cakupannya. Kaprodi melihat "
        "rekap program studi, sebaran aktivitas bulanan, tabel per mahasiswa, engagement, klaster, "
        "dan skor risiko yang diurutkan dari yang paling berisiko. Tab Dosen menampilkan aktivitas "
        "LMS yang dikenali dari log; pemantauan unggahan tersedia pada tab tersendiri dan tidak "
        "mengubah penugasan resmi.",
        [
            ("Sidebar Kaprodi", "Menu: Dashboard, Mahasiswa, Dosen, Mata Kuliah, Pemantauan Unggahan, EWS, Laporan, Pengaturan.", "Navigasi sesuai peran Kaprodi."),
            ("Rekap prodi", "Menampilkan ringkasan seluruh kelas.", "Perhitungan memakai StatistikKelas yang sama dengan Dosen."),
            ("Tab Dosen", "Menampilkan daftar dosen dan ringkasan aktivitas LMS.", "Aktivitas ditampilkan dalam label aksi yang mudah dibaca (bukan nama event teknis mentah)."),
            ("Sebaran bulanan", "Menampilkan grafik aktivitas per bulan.", "Grafik mengikuti filter yang tersedia."),
            ("Tabel mahasiswa", "Menampilkan event, hari, tugas, dan risiko.", "Diurutkan dari risiko tertinggi."),
            ("Status layanan", "Menampilkan kondisi layanan analytics.", "Jika layanan mati, alasan dinyatakan dan skor tidak dipalsukan."),
        ])

    antarmuka_tanpa_gambar(
        "6.13", "Antarmuka Pemantauan Unggahan Kaprodi",
        "Tab Pemantauan Unggahan merangkum pembuatan tugas dan materi yang dikenali pada log LMS. "
        "Kaprodi harus memilih mata kuliah terlebih dahulu; setelah itu sistem menampilkan dosen "
        "dan kelas yang dapat dikenali serta ringkasan unggahan per minggu. Tanggal pertemuan awal "
        "diatur per kelas untuk menghitung jendela target mingguan. Atribusi dosen dan kelas "
        "merupakan inferensi dari konteks log, bukan perubahan data pengampu resmi.",
        [
            ("Filter mata kuliah", "Memilih satu mata kuliah untuk pemantauan.", "Data tidak ditampilkan sebelum mata kuliah dipilih."),
            ("Daftar dosen dan kelas", "Menampilkan pengunggah, kelas, semester, jumlah log, dan waktu unggahan terakhir.", "Identitas pengampu disimpulkan dari log pembuatan tugas; log tanpa konteks kelas yang dikenali tidak diberi atribusi."),
            ("Jadwal kelas", "Mengisi tanggal pertemuan pertama untuk menghitung minggu perkuliahan.", "Jadwal diterapkan per kelas; target unggah mingguan adalah sehari sebelum sampai hari pertemuan."),
            ("Matriks mingguan", "Merangkum unggahan tugas dan materi per dosen/kelas.", "Status hanya dihitung dari log yang tersedia dan konteks yang dapat dikenali."),
            ("Catatan atribusi", "Menjelaskan keterbatasan inferensi dosen/kelas.", "Tidak mengubah tabel penugasan resmi dan bukan penilaian kinerja dosen."),
        ])

# ---------------------------------------------------------------------------
# BAB 7 — Matriks Keterunutan
# ---------------------------------------------------------------------------
def bab7():
    H("Matriks Keterunutan", 1)
    P("Matriks keterunutan memastikan bahwa setiap kebutuhan fungsional dapat ditelusuri sampai "
      "ke implementasi dan pengujian. Tabel 7.1 menghubungkan FRK dengan use case, kelas yang "
      "mengimplementasikan, tabel basis data yang dipakai, dan kasus uji yang memverifikasi. Tanda "
      "“—” berarti belum ada implementasi atau kasus uji karena fitur belum dikerjakan.")
    TABLE("7.1", "Matriks keterunutan FRK, use case, kelas, tabel, dan kasus uji",
          ["FRK", "Use case", "Kelas", "Tabel", "Kasus uji"],
          D.MATRIKS, [1.4, 2.2, 4.2, 4.6, 2.6], size=8.0, first_col_bold=True)
    P("Pada revisi ini, dari 19 FRK terdapat 13 berstatus selesai (termasuk FRK-03 dengan catatan "
      "antarmuka CRUD data master belum lengkap), 4 berstatus sebagian (FRK-14, FRK-15, FRK-16, "
      "dan FRK-18), serta 2 berstatus belum (FRK-17 dan FRK-19). Angka pengujian Sprint 2 "
      "merupakan potret historis: 21 dari 25 kasus penerimaan dan kompatibilitas lulus (84,0%) "
      "pada saat sprint tersebut, sehingga tidak dipakai sebagai rekap status implementasi terkini.")
    P("Keterunutan menunjukkan area yang masih perlu dilengkapi. Ekspor laporan tersedia pada "
      "sisi Dosen, sedangkan dukungan Kaprodi belum lengkap (FRK-18). Dashboard Dosen dan Kaprodi "
      "sudah memiliki statistik sesuai cakupan; Kaprodi juga dapat memantau unggahan dosen dari "
      "log dengan filter mata kuliah dan ringkasan mingguan. Ringkasan performa dosen yang "
      "menyeluruh belum tersedia, sehingga FRK-15 tetap sebagian. FRK-14 telah memiliki data "
      "komponen dan profil klaster pada hasil analitik, tetapi pop-up penjelasan di antarmuka "
      "belum dibuat. Notifikasi dan audit log penuh juga belum diimplementasikan (FRK-17, FRK-19).")
    P("Kolom tabel pada matriks memakai nama tabel fisik, bukan nama kelas, agar dapat langsung "
      "dicocokkan dengan Bab 5. Kolom kelas memakai nama kelas domain atau layanan, bukan nama "
      "berkas, agar tetap stabil ketika struktur direktori berubah. Dengan demikian, matriks ini "
      "dapat dipakai sebagai peta navigasi dari kebutuhan ke kode, basis data, dan pengujian.")


# ---------------------------------------------------------------------------
# Eksekusi
# ---------------------------------------------------------------------------
def main():
    siapkan_cover()
    ganti_toc()
    hapus_isi_lama()
    perbarui_field_saat_buka()
    bab1()
    bab2()
    bab3()
    bab4()
    bab5()
    bab6()
    bab7()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT))
    print("Tersimpan:", OUT)
    print("Jumlah paragraf:", len(doc.paragraphs))
    print("Jumlah tabel:", len(doc.tables))


if __name__ == "__main__":
    main()
