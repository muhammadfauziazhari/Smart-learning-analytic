# -*- coding: utf-8 -*-
from pathlib import Path
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
OUT_DOCX = ROOT / 'docs' / 'Praktikum 9 CRUDE Matrices_3312501066.docx'
OUT_PDF = ROOT / 'docs' / 'Praktikum 9 CRUDE Matrices_3312501066.pdf'
FIG = ROOT / 'temp' / 'diagram'
DOCS = ROOT / 'docs'
FONT = 'Arial'

def set_font(run, size=11, bold=False, italic=False, color=None):
    run.font.name = FONT; run.font.size = Pt(size); run.bold = bold; run.italic = italic
    if color: run.font.color.rgb = color

def style_para(p, after=6, before=0, align=None, indent=None, hanging=None):
    pf = p.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after); pf.line_spacing = 1.15
    if align: pf.alignment = align
    if indent is not None: pf.left_indent = Cm(indent)
    if hanging is not None: pf.hanging_indent = Cm(hanging)

def para(text='', size=11, bold=False, italic=False, align=None, after=6, before=0, indent=None, hanging=None, style='Normal', color=None):
    p = doc.add_paragraph(style=style)
    style_para(p, after, before, align, indent, hanging)
    r = p.add_run(text); set_font(r, size, bold, italic, color); return p

def add_run(p, text, size=11, bold=False, italic=False):
    r = p.add_run(text); set_font(r, size, bold, italic); return r

def heading(text, level=1):
    p = doc.add_paragraph(); p.style = doc.styles['Normal']
    style_para(p, after=4, before=8)
    r = p.add_run(text); set_font(r, 12 if level==1 else 11, True); return p

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'),'clear'); shd.set(qn('w:color'),'auto'); shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def set_cell_text(cell, text, size=9, bold=False, align=None, shading=None):
    cell.text = ''
    p = cell.paragraphs[0]; style_para(p, after=1, before=1, align=align)
    r = p.add_run(text); set_font(r, size, bold)
    if shading: set_cell_shading(cell, shading)

def set_borders(table):
    tblPr = table._tbl.tblPr if table._tbl.tblPr is not None else table._tbl.add_tblPr()
    borders = OxmlElement('w:tblBorders')
    for name in ('top','left','bottom','right','insideH','insideV'):
        b = OxmlElement(f'w:{name}')
        b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'4'); b.set(qn('w:space'),'0'); b.set(qn('w:color'),'000000')
        borders.append(b)
    tblPr.append(borders)

def add_table(headers, rows, fontsize=8.5, header_shading='D9E2F3', center_from=1):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders(t)
    for i,h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i], h, size=fontsize, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, shading=header_shading)
    for row in rows:
        rc = t.add_row().cells
        for i,val in enumerate(row):
            set_cell_text(rc[i], val, size=fontsize, align=WD_ALIGN_PARAGRAPH.CENTER if i>=center_from else WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_paragraph(); return t

def add_picture(path, width_cm=15.5, caption=None):
    if not Path(path).exists():
        para(f'[Gambar tidak ditemukan: {path}]', italic=True, color=RGBColor(0x99,0x00,0x00)); return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; style_para(p, after=2, before=2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    if caption: para(caption, size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.54); sec.right_margin = Cm(2.54); sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)

para('Praktikum 9 CRUDE Matrices', size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para('Mata Kuliah: Rekayasa Perangkat Lunak / PBL', size=10, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

ident = [
    ['Kode Tim PBL', ':', 'PBLIF3-PD02'],
    ['Judul PBL', ':', 'Smart Learning Analytics (Platform Analisis Aktivitas Pembelajaran Mahasiswa berdasarkan Log LMS)'],
    ['Nama/NIM ketua tim', ':', 'M. Fauzi Azhari / 3312501066'],
    ['Nama/NIM anggota tim', ':', 'Della Reska Damayanti / 3312501011'],
]
t = doc.add_table(rows=4, cols=3); t.alignment = WD_TABLE_ALIGNMENT.LEFT
for i,(k,c,v) in enumerate(ident):
    set_cell_text(t.rows[i].cells[0], k, size=10, bold=True)
    set_cell_text(t.rows[i].cells[1], c, size=10)
    set_cell_text(t.rows[i].cells[2], v, size=10)
    t.rows[i].cells[0].width = Cm(4.5); t.rows[i].cells[1].width = Cm(0.5); t.rows[i].cells[2].width = Cm(11)
doc.add_paragraph()

heading('1. Use Case PBL')
para('Use case Smart Learning Analytics (EduTrack) terdiri dari 11 use case utama dengan 3 aktor manusia (Admin, Dosen, Kaprodi) dan 1 aktor sistem (Layanan Analytics).', after=4)
usecases = [
    ('UC-01','Autentikasi','Admin, Dosen, Kaprodi','Login/logout dan pembatasan akses berdasarkan peran.'),
    ('UC-02','Kelola Akun','Admin','Tambah, ubah, nonaktifkan, dan reset password akun.'),
    ('UC-03','Atur Penugasan dan Akses','Admin','Tetapkan dosen pengampu/pembantu dan izin mata kuliah.'),
    ('UC-04','Impor dan Validasi Log','Admin','Unggah CSV/XLSX log LMS, validasi, simpan batch/log valid.'),
    ('UC-05','Lihat Riwayat Import','Admin','Lihat batch, status, rincian error, dan unduh berkas.'),
    ('UC-06','Lihat Dashboard dan Statistik','Dosen, Kaprodi','Lihat ringkasan engagement, tren, dan performa kelas.'),
    ('UC-07','Lihat EWS dan Insight','Dosen, Kaprodi','Lihat status risiko, alasan, dan detail mahasiswa.'),
    ('UC-08','Tindak Lanjut EWS','Dosen','Catat status/catatan tindak lanjut mahasiswa berisiko.'),
    ('UC-09','Ekspor Laporan EWS','Dosen, Kaprodi','Unduh laporan EWS sesuai filter (CSV/PDF).'),
    ('UC-10','Ubah Password','Admin, Dosen, Kaprodi','Ubah password akun sendiri.'),
    ('UC-11','Hitung Engagement, Klaster, Risiko','Layanan Analytics','Hitung engagement, K-Means, skor risiko via FastAPI.'),
]
add_table(['Kode','Nama Use Case','Aktor','Deskripsi Singkat'], usecases, fontsize=8.5)
add_picture(FIG / 'usecase.png', width_cm=15.5, caption='Gambar 1. Use Case Diagram EduTrack')

heading('2. ER Diagram PBL')
para('ERD berikut menampilkan 14 tabel aktif project EduTrack beserta relasi fisik (FK) dan relasi logis (nim/kode_mk/batch_id).', after=4)
add_picture(DOCS / 'ERD-EduTrack.jpg', width_cm=16.5, caption='Gambar 2. ER Diagram EduTrack')

heading('3. Class Diagram PBL')
para('Class diagram berikut merangkum entitas domain utama dan service pendukung (AnalyticsService/PenentuStatusEws) yang dipakai pada alur analitik dan EWS.', after=4)
add_picture(DOCS / 'ClassDiagram-EduTrack.jpg', width_cm=16.5, caption='Gambar 3. Class Diagram EduTrack')

heading('4. CRUDE Matrices')
para('Keterangan: C = Create, R = Read, U = Update, D = Delete, E = Execute (proses/eksekusi). Kolom adalah class/tabel utama project dan proses sistem.', after=4)

headers = ['Use Case \\ Class/Tabel', 'User', 'MataKuliah/Prodi', 'Kelas', 'Penugasan+Akses', 'Enrollment (KelasMhs)', 'ImportBatch', 'LogAktivitas', 'LogImportError', 'HasilAnalitik', 'EwsTindakLanjut', 'EwsThreshold', 'Proses Sistem']
matrix = [
    ['UC-01 Autentikasi',               'R', '',  '',  '',  '',  '',  '',  '',  '',  '',  '', 'E'],
    ['UC-02 Kelola Akun',               'C,R,U', 'R', '', 'R,U', '', '', '', '', '', '', '', ''],
    ['UC-03 Atur Penugasan & Akses',    'R', 'R', 'R', 'C,R,U,D', '', '', '', '', '', '', '', ''],
    ['UC-04 Impor & Validasi Log',      'R', 'R', 'R', '', 'R', 'C,R,U', 'C,R', 'C,R', '', '', '', 'E'],
    ['UC-05 Lihat Riwayat Import',      'R', '',  '',  '',  '',  'R', '',  'R', '',  '',  '', ''],
    ['UC-06 Lihat Dashboard & Statistik','R', 'R', 'R', 'R', 'R', 'R', 'R', '',  'R', 'R', 'R', ''],
    ['UC-07 Lihat EWS & Insight',       'R', 'R', 'R', 'R', 'R', '',  '',  '',  'R', 'R', 'R', ''],
    ['UC-08 Tindak Lanjut EWS',         'R', '',  'R', 'R', 'R', '',  '',  '',  'R', 'C,R,U', 'R', ''],
    ['UC-09 Ekspor Laporan EWS',        'R', 'R', 'R', 'R', 'R', '',  '',  '',  'R', 'R', 'R', 'E'],
    ['UC-10 Ubah Password',             'R,U', '', '', '', '', '', '', '', '', '', '', ''],
    ['UC-11 Hitung Engagement/Klaster/Risiko', 'R', 'R', 'R', '', 'R', 'R,U', 'R', '', 'C,R,U', '', 'R', 'E'],
]
mt = doc.add_table(rows=1, cols=len(headers)); mt.alignment = WD_TABLE_ALIGNMENT.CENTER; set_borders(mt)
for i,h in enumerate(headers):
    set_cell_text(mt.rows[0].cells[i], h, size=7.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, shading='D9E2F3')
for row in matrix:
    rc = mt.add_row().cells
    for i,val in enumerate(row):
        set_cell_text(rc[i], val, size=7.0, bold=(i==0), align=WD_ALIGN_PARAGRAPH.LEFT if i==0 else WD_ALIGN_PARAGRAPH.CENTER)
widths = [3.4,0.9,1.2,0.75,1.1,1.1,1.0,1.0,1.0,1.0,1.1,0.9,0.9]
for row in mt.rows:
    for i,w in enumerate(widths):
        row.cells[i].width = Cm(w)
doc.add_paragraph()
para('Catatan: "Penugasan+Akses" mewakili kelas_dosen + dosen_mata_kuliah. "Proses Sistem" mencakup proses autentikasi, validasi/impor, ekspor laporan, dan pemanggilan layanan analytics (UC-11).', size=8.5, italic=True, after=6)

heading('5. Interpretasi Hasil CRUDE Matrices')
para("Dari matriks ini, pembagian tugas datanya sudah jelas. Admin paling banyak mengelola data awal seperti akun, penugasan, dan impor log. Saat impor (UC-04), sistem sekaligus membuat data batch, log aktivitas, dan catatan error; setelah itu data itu lebih banyak dibaca untuk riwayat dan pemantauan.", after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
para("Layanan Analytics bertugas menghitung dan menyimpan hasil analitik (UC-11). Hasil ini kemudian dipakai oleh Dosen/Kaprodi untuk melihat dashboard, EWS, ekspor laporan, dan mencatat tindak lanjut. Data tindak lanjut diperbarui, bukan dihapus, supaya riwayatnya tetap ada. Ambang EWS juga bisa diatur, dan perubahannya langsung memengaruhi status risiko yang tampil.", after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

heading('Refleksi')
para('1. Apa saja yang Anda pelajari di praktikum ini untuk digunakan di materi selanjutnya?', bold=True, after=2)
para("Saya mempelajari cara memetakan use case ke class/tabel menggunakan CRUDE Matrix sehingga terlihat jelas operasi apa saja yang terjadi pada setiap data. Dari matriks ini saya bisa mengecek konsistensi rancangan: apakah data yang dibuat benar-benar dipakai (dibaca), siapa yang berhak mengubahnya, dan apakah ada proses yang terlalu menumpuk pada satu class. Materi ini berguna untuk tahap selanjutnya seperti perancangan sequence/detail proses, pengujian (menentukan skenario uji berdasarkan operasi C/R/U/D/E), serta evaluasi keamanan hak akses per peran.", after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
para('2. Apa pertanyaan yang masih Anda miliki?', bold=True, after=2)
para("Pertanyaan saya: bagaimana batas terbaik menentukan granularity class/tabel pada CRUDE Matrix ketika satu use case menyentuh banyak tabel sekaligus (misalnya impor log), dan bagaimana merepresentasikan operasi 'soft delete' atau sinkronisasi data (upsert/sync) agar tetap jelas dibedakan dari Update/Delete biasa? Selain itu, saya ingin memastikan apakah service/aktor sistem seperti layanan analytics sebaiknya tetap dimasukkan sebagai kolom/entitas dalam matriks atau cukup dijelaskan sebagai Execute.", after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

# save - try normal name, fallback to v3
out = OUT_DOCX
try:
    doc.save(out)
except PermissionError:
    out = ROOT / 'docs' / 'Praktikum 9 CRUDE Matrices_3312501066-v3.docx'
    doc.save(out)
print('saved', out)
