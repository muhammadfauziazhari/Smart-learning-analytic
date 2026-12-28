# -*- coding: utf-8 -*-
"""Buat ERD dan Class Diagram proyek EduTrack sebagai file JPG.

Keluaran:
  docs/ERD-EduTrack.jpg
  docs/ClassDiagram-EduTrack.jpg
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
OUT.mkdir(exist_ok=True)

NAVY = "#1F3864"
BLUE = "#2F5597"
LIGHT = "#DCE6F2"
PALE = "#F4F7FC"
AMBER_BG = "#FDF1D6"
AMBER = "#B7790A"
GRAY = "#595959"
BORDER = "#8EA9C9"
GREEN = "#E7F2E7"
RED = "#FBE9E7"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.2, "text.color": "#1A1A1A"})


def canvas(w, h, title=None):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    if title:
        ax.text(w / 2, h - 0.28, title, fontsize=13, fontweight="bold", color=NAVY,
                ha="center", va="top")
        ax.text(w / 2, h - 0.52, "EduTrack — Smart Learning Analytics", fontsize=8,
                color=GRAY, ha="center", va="top")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=BORDER, lw=0.9, r=0.04, z=2, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.01,rounding_size={r}",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=z, linestyle=ls))


def label(ax, x, y, s, size=6.2, weight="normal", color="#1A1A1A", ha="center", va="center",
          style="normal", z=6):
    ax.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va,
            style=style, zorder=z, linespacing=1.05)


def arrow(ax, x1, y1, x2, y2, color=BLUE, lw=0.8, style="-|>", ls="-", rad=0.0, z=3, mutation=5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=mutation,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=z,
                                 shrinkA=0.5, shrinkB=0.5))


def orth(ax, pts, color=BLUE, lw=0.75, dashed=False, head=False):
    ls = (0, (3, 2)) if dashed else "-"
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=3, solid_capstyle="round")
    if head:
        arrow(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, lw=lw, ls=ls, mutation=5)


def card(ax, x, y, s):
    label(ax, x, y, s, 5.2, "bold", BLUE)


def entity(ax, x, top, w, name, rows):
    head = 0.28
    line_h = 0.17
    h = head + 0.06 + len(rows) * line_h + 0.06
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=0.9, r=0.02)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=LIGHT, edgecolor=NAVY, lw=0.9, zorder=3))
    label(ax, x + w / 2, top - head / 2, name, 7.0, "bold", NAVY)
    cy = top - head - 0.09
    for row in rows:
        key, text = (row[0], row[1]) if isinstance(row, tuple) else ("", row)
        if key in ("PK", "FK", "UQ"):
            col = "#B3261E" if key == "PK" else (AMBER if key == "UQ" else BLUE)
            label(ax, x + 0.08, cy, key, 4.8, "bold", col, ha="left")
        label(ax, x + 0.34, cy, text, 5.8, ha="left")
        cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": bottom, "cx": x + w / 2, "cy": (top + bottom) / 2, "w": w, "h": h}


def class_box(ax, x, top, w, name, stereotype, attrs, methods=None):
    head = 0.30
    line_h = 0.17
    methods = methods or []
    h = head + 0.08 + len(attrs) * line_h + (0.05 + len(methods) * line_h if methods else 0.06)
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=0.9, r=0.03)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=NAVY, edgecolor=NAVY, lw=0.9, zorder=3))
    label(ax, x + w / 2, top - 0.10, name, 7.2, "bold", "white")
    if stereotype:
        label(ax, x + w / 2, top - 0.24, f"<<{stereotype}>>", 4.6, color="#D9E2F3", style="italic")
    cy = top - head - 0.10
    for a in attrs:
        label(ax, x + 0.08, cy, a, 5.6, ha="left")
        cy -= line_h
    if methods:
        ax.plot([x, x + w], [cy + 0.05, cy + 0.05], color=BORDER, lw=0.7, zorder=4)
        cy -= 0.05
        for m in methods:
            label(ax, x + 0.08, cy, m, 5.2, ha="left", color="#233B63")
            cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": bottom, "cx": x + w / 2, "cy": (top + bottom) / 2, "w": w, "h": h}


def note(ax, x, y, w, h, title, text):
    box(ax, x, y, w, h, fc=AMBER_BG, ec=AMBER, lw=0.8, ls=(0, (3, 2)))
    label(ax, x + w / 2, y + h - 0.16, title, 6.2, "bold", "#7A5200")
    label(ax, x + w / 2, y + h / 2 - 0.08, text, 5.2, color="#5C4300")


def save(fig, name):
    path = OUT / name
    fig.savefig(path, format="jpg", dpi=220, bbox_inches="tight", pad_inches=0.25,
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print("ok", path, path.stat().st_size, "bytes")


# ---------------------------------------------------------------------------
# ERD
# ---------------------------------------------------------------------------
def build_erd():
    W, H = 18.5, 11.5
    fig, ax = canvas(W, H, "Entity Relationship Diagram (ERD) — EduTrack")

    # kolom x
    c1, c2, c3, c4 = 0.35, 4.95, 9.55, 14.15
    w = 3.9

    # baris atas (top y)
    r1, r2, r3 = 10.2, 7.1, 3.7

    fak = entity(ax, c1, r1, w, "fakultas", [
        ("PK", "id : bigint"),
        ("", "kode : varchar(16)"),
        ("", "nama : varchar(255)"),
        ("", "timestamps"),
    ])
    prodi = entity(ax, c1, r2, w, "prodis", [
        ("PK", "id : bigint"),
        ("FK", "fakultas_id : bigint"),
        ("", "kode : varchar(16)"),
        ("", "nama : varchar(255)"),
        ("", "timestamps"),
    ])
    user = entity(ax, c1, r3, w, "users", [
        ("PK", "id : bigint"),
        ("FK", "prodi_id : bigint"),
        ("", "nama : varchar(255)"),
        ("UQ", "nomor_induk : varchar(32)"),
        ("UQ", "email : varchar(255)"),
        ("", "password : varchar(255)"),
        ("", "role : enum"),
        ("", "is_active : boolean"),
        ("", "timestamps"),
    ])

    mk = entity(ax, c2, r1, w, "mata_kuliahs", [
        ("PK", "id : bigint"),
        ("FK", "prodi_id : bigint"),
        ("", "kode : varchar(32)"),
        ("", "nama : varchar(255)"),
        ("", "sks : tinyint"),
        ("", "semester : tinyint"),
        ("", "timestamps"),
    ])
    kelas = entity(ax, c2, r2 + 0.15, w, "kelas", [
        ("PK", "id : bigint"),
        ("FK", "mata_kuliah_id : bigint"),
        ("FK", "prodi_id : bigint"),
        ("", "kode : varchar(32)"),
        ("", "nama : varchar(255)"),
        ("", "asal_kelas : varchar(32)"),
        ("", "jenis_kelas : varchar(16)"),
        ("", "tahun_akademik : varchar(16)"),
        ("", "semester : tinyint"),
        ("", "timestamps"),
    ])
    kelas_dosen = entity(ax, c2, 3.25, w, "kelas_dosen", [
        ("PK", "id : bigint"),
        ("FK", "kelas_id : bigint"),
        ("FK", "user_id : bigint"),
        ("", "peran : enum(pengampu/pembantu)"),
        ("", "ditugaskan_pada : timestamp"),
        ("UQ", "kelas_id + user_id"),
    ])

    km = entity(ax, c3, r1, w, "kelas_mahasiswa", [
        ("PK", "id : bigint"),
        ("FK", "kelas_id : bigint"),
        ("", "nim : varchar(32)"),
        ("", "nama : varchar(255)"),
        ("", "terdaftar_pada : timestamp"),
        ("UQ", "kelas_id + nim"),
    ])
    dmk = entity(ax, c3, r2 - 0.25, w, "dosen_mata_kuliah", [
        ("PK", "id : bigint"),
        ("FK", "user_id : bigint"),
        ("FK", "mata_kuliah_id : bigint"),
        ("UQ", "user_id + mata_kuliah_id"),
        ("", "timestamps"),
    ])
    ews = entity(ax, c3, 4.15, w, "ews_tindak_lanjut", [
        ("PK", "id : bigint"),
        ("FK", "dosen_id : bigint"),
        ("", "nim : varchar(32)"),
        ("", "kode_mata_kuliah : varchar(32)"),
        ("", "status : varchar(20)"),
        ("", "catatan : text"),
        ("", "ditindaklanjuti_at : timestamp"),
        ("UQ", "dosen_id + nim + kode_mk"),
    ])
    thr = entity(ax, c3, 1.55, w, "ews_thresholds", [
        ("PK", "id : bigint"),
        ("UQ", "role : varchar(20)"),
        ("", "perhatian : decimal(4,3)"),
        ("", "at_risk : decimal(4,3)"),
        ("FK", "updated_by : bigint"),
        ("", "timestamps"),
    ])

    batch = entity(ax, c4, r1, w, "import_batches", [
        ("PK", "id : bigint"),
        ("FK", "admin_id : bigint"),
        ("", "nama_file : varchar(255)"),
        ("", "kode_mata_kuliah : varchar(32)"),
        ("", "periode : varchar(16)"),
        ("", "jumlah_baris : int"),
        ("", "jumlah_berhasil : int"),
        ("", "jumlah_duplikat : int"),
        ("", "jumlah_gagal : int"),
        ("", "status : enum"),
        ("", "timestamps"),
    ])
    log = entity(ax, c4, 6.55, w, "log_aktivitas", [
        ("PK", "id : bigint"),
        ("FK", "import_batch_id : bigint"),
        ("", "occurred_at : timestamp"),
        ("", "actor_name : varchar(255)"),
        ("", "actor_identifier : varchar(64)"),
        ("", "actor_role : enum"),
        ("", "event_name : varchar(255)"),
        ("", "kode_mata_kuliah : varchar(32)"),
        ("UQ", "sidik_jari : char(64)"),
        ("", "timestamps"),
    ])
    err = entity(ax, c4, 3.35, w, "log_import_errors", [
        ("PK", "id : bigint"),
        ("FK", "import_batch_id : bigint"),
        ("", "nomor_baris : int"),
        ("", "kolom : varchar(64)"),
        ("", "kode_error : varchar(64)"),
        ("", "pesan : text"),
    ])
    hasil = entity(ax, c4, 1.75, w, "hasil_analitik", [
        ("PK", "id : bigint"),
        ("", "kode_mata_kuliah : varchar(32)"),
        ("", "periode_awal/akhir : varchar(7)"),
        ("", "nim : varchar(32)"),
        ("", "engagement_rate : decimal(8,6)"),
        ("", "komponen : json"),
        ("", "cluster_label : varchar(255)"),
        ("", "risk_score : decimal(8,6)"),
        ("", "risk_level : varchar(16)"),
        ("", "batch_id : bigint (logis)"),
    ])

    # Relasi fisik
    orth(ax, [(fak["cx"], fak["b"]), (prodi["cx"], prodi["t"])], head=False)
    card(ax, fak["cx"] + 0.08, fak["b"] - 0.10, "1"); card(ax, prodi["cx"] + 0.08, prodi["t"] + 0.10, "N")

    orth(ax, [(prodi["r"], prodi["t"] - 0.45), (mk["l"], mk["b"] + 0.25)], head=False)
    card(ax, prodi["r"] + 0.10, prodi["t"] - 0.35, "1"); card(ax, mk["l"] - 0.12, mk["b"] + 0.35, "N")

    orth(ax, [(prodi["r"], prodi["b"] + 0.35), (c2 - 0.15, prodi["b"] + 0.35), (c2 - 0.15, kelas["t"] - 0.35), (kelas["l"], kelas["t"] - 0.35)], head=False)
    card(ax, prodi["r"] + 0.10, prodi["b"] + 0.45, "1"); card(ax, kelas["l"] - 0.12, kelas["t"] - 0.25, "N")

    orth(ax, [(mk["cx"], mk["b"]), (mk["cx"], kelas["t"])], head=False)
    card(ax, mk["cx"] + 0.08, mk["b"] - 0.10, "1"); card(ax, mk["cx"] + 0.08, kelas["t"] + 0.10, "N")

    orth(ax, [(prodi["cx"], prodi["b"]), (user["cx"], user["t"])], head=False)
    card(ax, prodi["cx"] + 0.08, prodi["b"] - 0.10, "1"); card(ax, user["cx"] + 0.08, user["t"] + 0.10, "N")

    orth(ax, [(kelas["r"], kelas["t"] - 0.35), (km["l"], km["b"] + 0.25)], head=False)
    card(ax, kelas["r"] + 0.10, kelas["t"] - 0.25, "1"); card(ax, km["l"] - 0.12, km["b"] + 0.35, "N")

    orth(ax, [(kelas["cx"], kelas["b"]), (kelas_dosen["cx"], kelas_dosen["t"])], head=False)
    card(ax, kelas["cx"] + 0.08, kelas["b"] - 0.10, "1"); card(ax, kelas_dosen["cx"] + 0.08, kelas_dosen["t"] + 0.10, "N")

    orth(ax, [(user["r"], user["t"] - 0.30), (kelas_dosen["l"], kelas_dosen["b"] + 0.25)], head=False)
    card(ax, user["r"] + 0.10, user["t"] - 0.20, "1"); card(ax, kelas_dosen["l"] - 0.12, kelas_dosen["b"] + 0.35, "N")

    orth(ax, [(user["r"], user["t"] - 0.75), (c2 - 0.25, user["t"] - 0.75), (c2 - 0.25, 4.75), (dmk["l"], 4.75)], head=False)
    card(ax, user["r"] + 0.10, user["t"] - 0.65, "1"); card(ax, dmk["l"] - 0.12, 4.85, "N")

    orth(ax, [(mk["r"], mk["b"] + 0.35), (dmk["l"], dmk["t"] - 0.35)], head=False)
    card(ax, mk["r"] + 0.10, mk["b"] + 0.45, "1"); card(ax, dmk["l"] - 0.12, dmk["t"] - 0.25, "N")

    orth(ax, [(user["r"], user["b"] + 0.45), (c3 - 0.15, user["b"] + 0.45), (c3 - 0.15, ews["b"] + 0.35), (ews["l"], ews["b"] + 0.35)], head=False)
    card(ax, user["r"] + 0.10, user["b"] + 0.55, "1"); card(ax, ews["l"] - 0.12, ews["b"] + 0.45, "N")

    orth(ax, [(user["r"], user["b"] + 0.15), (thr["l"], thr["t"] - 0.35)], head=False)
    card(ax, user["r"] + 0.10, user["b"] + 0.05, "1"); card(ax, thr["l"] - 0.12, thr["t"] - 0.25, "N")

    orth(ax, [(user["r"], user["t"] - 0.15), (c4 - 0.25, user["t"] - 0.15), (c4 - 0.25, batch["b"] + 0.35), (batch["l"], batch["b"] + 0.35)], dashed=False, head=False)
    card(ax, c4 - 0.15, batch["b"] + 0.45, "1"); card(ax, batch["l"] - 0.12, batch["b"] + 0.45, "N")
    label(ax, c4 - 0.20, batch["b"] + 0.70, "admin_id", 4.6, color=GRAY, style="italic", ha="right")

    orth(ax, [(batch["cx"], batch["b"]), (log["cx"], log["t"])], head=False)
    card(ax, batch["cx"] + 0.08, batch["b"] - 0.10, "1"); card(ax, log["cx"] + 0.08, log["t"] + 0.10, "N")

    orth(ax, [(batch["r"] + 0.10, batch["b"] + 0.2), (batch["r"] + 0.10, err["t"] + 0.2), (err["r"], err["t"] + 0.2)], head=False)
    # simpler: batch -> err
    orth(ax, [(log["l"] - 0.15, log["b"] + 0.35), (log["l"] - 0.15, err["t"] - 0.20), (err["r"], err["t"] - 0.20)], head=False)
    card(ax, log["l"] - 0.07, log["b"] + 0.20, "1"); card(ax, err["r"] + 0.10, err["t"] - 0.10, "N")

    # relasi logis (putus-putus)
    orth(ax, [(log["cx"], log["b"]), (hasil["cx"], hasil["t"])], dashed=True, head=False)
    label(ax, log["cx"] + 0.12, (log["b"] + hasil["t"]) / 2, "nim + kode_mk\n(logis)", 4.5, color=GRAY, style="italic", ha="left")

    orth(ax, [(batch["l"], batch["b"] + 0.15), (batch["l"] - 0.2, batch["b"] + 0.15), (batch["l"] - 0.2, hasil["t"] - 0.2), (hasil["l"], hasil["t"] - 0.2)], dashed=True, head=False)
    label(ax, batch["l"] - 0.15, hasil["t"] - 0.05, "batch_id (logis)", 4.5, color=GRAY, style="italic", ha="right")

    orth(ax, [(km["r"], km["b"] + 0.25), (c4 - 0.35, km["b"] + 0.25), (c4 - 0.35, hasil["t"] - 0.55), (hasil["l"], hasil["t"] - 0.55)], dashed=True, head=False)
    label(ax, c4 - 0.30, km["b"] + 0.1, "nim (logis)", 4.5, color=GRAY, style="italic", ha="right")

    orth(ax, [(hasil["l"], hasil["t"] - 0.9), (c3 + w + 0.15, hasil["t"] - 0.9), (c3 + w + 0.15, ews["b"] + 0.1), (ews["r"], ews["b"] + 0.1)], dashed=True, head=False)
    label(ax, c3 + w + 0.2, (hasil["t"] - 0.9 + ews["b"] + 0.1) / 2, "nim + kode_mk\n(logis)", 4.5, color=GRAY, style="italic", ha="left")

    note(ax, 0.35, 0.15, 4.2, 0.75, "Keterangan", "Garis solid = relasi fisik (FK).\nGaris putus-putus = relasi logis aplikasi (nim/kode_mk/batch_id).")
    note(ax, 4.8, 0.15, 4.6, 0.75, "Cakupan data", "14 tabel aktif: akademik, akses, import log, analitik, EWS.\nMahasiswa tidak punya akun; identitasnya lewat NIM di roster/log.")

    save(fig, "ERD-EduTrack.jpg")


def build_class():
    W, H = 18.5, 11.0
    fig, ax = canvas(W, H, "Class Diagram — EduTrack")

    c1, c2, c3, c4 = 0.35, 4.95, 9.55, 14.15
    w = 3.9

    user = class_box(ax, c1, 9.8, w, "User", "entity", [
        "+ id : bigint",
        "+ nama : varchar",
        "+ nomor_induk : varchar",
        "+ email : varchar",
        "+ role : enum",
        "+ prodi_id : FK",
        "+ is_active : bool",
    ], ["+ kelasDiampu()", "+ mataKuliahAkses()", "+ adakahDosen()"])

    prodi = class_box(ax, c1, 6.55, w, "Prodi", "entity", [
        "+ id : bigint",
        "+ kode : varchar",
        "+ nama : varchar",
        "+ fakultas_id : FK",
    ], ["+ fakultas()", "+ mataKuliah()", "+ kelas()"])

    fak = class_box(ax, c1, 4.15, w, "Fakultas", "entity", [
        "+ id : bigint",
        "+ kode : varchar",
        "+ nama : varchar",
    ], ["+ prodis()"])

    mk = class_box(ax, c2, 9.8, w, "MataKuliah", "entity", [
        "+ id : bigint",
        "+ kode : varchar",
        "+ nama : varchar",
        "+ sks : tinyint",
        "+ semester : tinyint",
        "+ prodi_id : FK",
    ], ["+ prodi()", "+ kelas()", "+ dosenAkses()"])

    kelas = class_box(ax, c2, 7.0, w, "Kelas", "entity", [
        "+ id : bigint",
        "+ kode : varchar",
        "+ nama : varchar",
        "+ asal_kelas : varchar",
        "+ jenis_kelas : varchar",
        "+ mata_kuliah_id : FK",
        "+ prodi_id : FK",
        "+ tahun_akademik : varchar",
    ], ["+ scopeUntukPengguna()", "+ dosen()", "+ mahasiswa()"])

    enroll = class_box(ax, c2, 3.8, w, "KelasMahasiswa", "entity", [
        "+ id : bigint",
        "+ kelas_id : FK",
        "+ nim : varchar",
        "+ nama : varchar",
        "+ terdaftar_pada : timestamp",
    ], ["+ kelas()"])

    batch = class_box(ax, c3, 9.8, w, "ImportBatch", "entity", [
        "+ id : bigint",
        "+ admin_id : FK",
        "+ nama_file : varchar",
        "+ kode_mata_kuliah : varchar",
        "+ periode : varchar",
        "+ jumlah_baris/berhasil/gagal : int",
        "+ status : enum",
    ], ["+ admin()", "+ errors()", "+ persenBerhasil()"])

    loga = class_box(ax, c3, 6.75, w, "LogAktivitas", "entity", [
        "+ id : bigint",
        "+ import_batch_id : FK",
        "+ occurred_at : datetime",
        "+ actor_identifier : varchar",
        "+ actor_role : enum",
        "+ event_name : varchar",
        "+ kode_mata_kuliah : varchar",
        "+ sidik_jari : char(64)",
    ], ["+ batch()"])

    err = class_box(ax, c3, 3.65, w, "LogImportError", "entity", [
        "+ id : bigint",
        "+ import_batch_id : FK",
        "+ nomor_baris : int",
        "+ kolom : varchar",
        "+ kode_error : varchar",
        "+ pesan : text",
    ], ["+ batch()"])

    hasil = class_box(ax, c4, 9.8, w, "HasilAnalitik", "entity", [
        "+ id : bigint",
        "+ kode_mata_kuliah : varchar",
        "+ periode_awal/akhir : varchar",
        "+ nim : varchar",
        "+ engagement_rate : decimal",
        "+ komponen : json",
        "+ cluster_label : varchar",
        "+ risk_score : decimal",
        "+ risk_level : varchar",
    ], ["+ (hasil per NIM/periode)"])

    ews = class_box(ax, c4, 6.8, w, "EwsTindakLanjut", "entity", [
        "+ id : bigint",
        "+ dosen_id : FK",
        "+ nim : varchar",
        "+ kode_mata_kuliah : varchar",
        "+ status : varchar",
        "+ catatan : text",
        "+ ditindaklanjuti_at : timestamp",
    ], ["+ dosen()"])

    thr = class_box(ax, c4, 4.45, w, "EwsThreshold", "entity", [
        "+ id : bigint",
        "+ role : varchar",
        "+ perhatian : decimal(4,3)",
        "+ at_risk : decimal(4,3)",
        "+ updated_by : FK",
    ], ["+ untuk(peran)", "+ level(risiko)"])

    svc = class_box(ax, c4, 2.45, w, "AnalyticsService / PenentuStatusEws", "service", [
        "+ baseUrl : string",
        "+ timeout : int",
    ], ["+ analyze(payload)", "+ ping()", "+ status(level, risiko, peran)"])

    # relasi
    orth(ax, [(prodi["cx"], prodi["b"]), (fak["cx"], fak["t"])], head=False)
    card(ax, prodi["cx"] + 0.08, prodi["b"] - 0.1, "N"); card(ax, fak["cx"] + 0.08, fak["t"] + 0.1, "1")

    orth(ax, [(user["cx"], user["b"]), (prodi["cx"], prodi["t"])], head=False)
    card(ax, user["cx"] + 0.08, user["b"] - 0.1, "N"); card(ax, prodi["cx"] + 0.08, prodi["t"] + 0.1, "1")

    orth(ax, [(mk["l"], mk["cy"]), (user["r"], user["cy"])], dashed=True, head=False)
    label(ax, (mk["l"] + user["r"]) / 2, user["cy"] + 0.15, "akses dosen (M:N)", 4.8, color=GRAY, style="italic")

    orth(ax, [(mk["l"], mk["b"] + 0.3), (prodi["r"], prodi["t"] - 0.2)], head=False)
    card(ax, mk["l"] - 0.12, mk["b"] + 0.4, "N"); card(ax, prodi["r"] + 0.1, prodi["t"] - 0.1, "1")

    orth(ax, [(mk["cx"], mk["b"]), (kelas["cx"], kelas["t"])], head=False)
    card(ax, mk["cx"] + 0.08, mk["b"] - 0.1, "1"); card(ax, kelas["cx"] + 0.08, kelas["t"] + 0.1, "N")

    orth(ax, [(kelas["l"], kelas["t"] - 0.3), (user["r"], user["b"] + 0.3)], dashed=True, head=False)
    label(ax, (kelas["l"] + user["r"]) / 2, kelas["t"] - 0.15, "kelas_dosen (M:N)", 4.8, color=GRAY, style="italic")

    orth(ax, [(kelas["cx"], kelas["b"]), (enroll["cx"], enroll["t"])], head=False)
    card(ax, kelas["cx"] + 0.08, kelas["b"] - 0.1, "1"); card(ax, enroll["cx"] + 0.08, enroll["t"] + 0.1, "N")

    orth(ax, [(batch["l"], batch["cy"]), (user["r"], user["t"] - 0.6)], head=False)
    label(ax, (batch["l"] + user["r"]) / 2 + 0.2, user["t"] - 0.4, "admin mengimpor", 4.8, color=GRAY, style="italic")

    orth(ax, [(batch["cx"], batch["b"]), (loga["cx"], loga["t"])], head=False)
    card(ax, batch["cx"] + 0.08, batch["b"] - 0.1, "1"); card(ax, loga["cx"] + 0.08, loga["t"] + 0.1, "N")

    orth(ax, [(loga["cx"], loga["b"]), (err["cx"], err["t"])], head=False)
    card(ax, loga["cx"] + 0.08, loga["b"] - 0.1, "1"); card(ax, err["cx"] + 0.08, err["t"] + 0.1, "N")

    orth(ax, [(hasil["l"], hasil["cy"]), (batch["r"], batch["cy"])], dashed=True, head=False)
    label(ax, (hasil["l"] + batch["r"]) / 2, batch["cy"] + 0.15, "hasil per batch (logis)", 4.8, color=GRAY, style="italic")

    orth(ax, [(ews["l"], ews["t"] - 0.3), (user["r"], user["b"] + 0.7)], dashed=True, head=False)
    label(ax, 7.8, 6.95, "dosen mencatat tindak lanjut", 4.8, color=GRAY, style="italic")

    orth(ax, [(thr["l"], thr["t"] - 0.2), (user["r"], user["b"] + 0.2)], dashed=True, head=False)
    label(ax, 7.9, 3.95, "admin/kaprodi set ambang", 4.8, color=GRAY, style="italic")

    orth(ax, [(svc["l"], svc["t"] - 0.2), (hasil["l"], hasil["b"] + 0.2)], dashed=True, head=False)
    label(ax, 12.1, 2.85, "hitung/sesuaikan status", 4.8, color=GRAY, style="italic")

    note(ax, 0.35, 0.2, 5.2, 0.75, "Keterangan", "Solid = asosiasi/relasi langsung. Putus-putus = relasi logis / penggunaan service.\nClass diagram merangkum entitas utama + service analitik/EWS.")

    save(fig, "ClassDiagram-EduTrack.jpg")


if __name__ == "__main__":
    build_erd()
    build_class()
    print("selesai")