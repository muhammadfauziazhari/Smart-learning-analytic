# -*- coding: utf-8 -*-
"""Diagram SKPPL EduTrack digambar pada ukuran cetak sebenarnya.

Kanvas 5,9 inci (= 15 cm) sehingga saat disisipkan pada lebar 15 cm tidak
terjadi penskalaan; ukuran font tetap seperti yang dirancang. Rincian lengkap
tetap berada pada tabel; diagram hanya memuat inti agar terbaca.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Ellipse, Rectangle

OUT = Path(__file__).parent / "diagram"
OUT.mkdir(exist_ok=True)

NAVY = "#1F3864"
BLUE = "#2F5597"
LIGHT = "#DCE6F2"
PALE = "#F4F7FC"
AMBER = "#B7790A"
AMBER_BG = "#FDF1D6"
GRAY = "#595959"
BORDER = "#8EA9C9"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6, "text.color": "#1A1A1A"})

W = 5.9  # lebar cetak (inci) = 15 cm


def canvas(h, y0=0.0):
    fig = plt.figure(figsize=(W, h - y0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(y0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=BORDER, lw=0.9, r=0.05, z=2, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.01,rounding_size={r}",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=z, linestyle=ls))


def label(ax, x, y, s, size=6, weight="normal", color="#1A1A1A", ha="center", va="center",
          style="normal", z=6, rotation=0):
    ax.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va,
            style=style, zorder=z, rotation=rotation, linespacing=1.05)


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=0.9, style="-|>", ls="-", rad=0.0, z=3, mutation=6):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=mutation,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=z,
                                 shrinkA=0.5, shrinkB=0.5))


def orth(ax, pts, color=BLUE, lw=0.7, dashed=False, head=True):
    """Gambar jalur ortogonal; panah hanya pada ujung akhir."""
    ls = (0, (3, 2)) if dashed else "-"
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=3, solid_capstyle="round")
    if head:
        arrow(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, lw=lw,
              style="-|>", ls=ls, mutation=5)


def card(ax, x, y, s):
    label(ax, x, y, s, 4.9, "bold", BLUE)


# ---------------------------------------------------------------------------
def usecase_diagram():
    H = 3.68
    fig, ax = canvas(H, 0.30)
    ax.add_patch(Rectangle((1.02, 0.42), 3.86, 3.16, fill=False, ec=BORDER, lw=0.8,
                           ls=(0, (3, 2)), zorder=1))
    label(ax, 1.08, 3.46, "Batas sistem", 5.0, color=GRAY, ha="left", style="italic")

    def actor(x, y, name, note=None):
        ax.add_patch(Circle((x, y + 0.30), 0.075, fill=False, lw=1.0, ec=NAVY, zorder=5))
        ax.plot([x, x], [y + 0.225, y + 0.02], color=NAVY, lw=1.0, zorder=5)
        ax.plot([x - 0.13, x + 0.13], [y + 0.16, y + 0.16], color=NAVY, lw=1.0, zorder=5)
        ax.plot([x - 0.11, x, x + 0.11], [y - 0.13, y + 0.02, y - 0.13], color=NAVY, lw=1.0, zorder=5)
        label(ax, x, y - 0.245, name, 6.2, "bold", NAVY)
        if note:
            label(ax, x, y - 0.365, note, 5.0, color=GRAY)

    actor(0.40, 3.05, "Admin")
    actor(0.40, 1.40, "Pengguna", "aktor umum")
    actor(5.50, 3.10, "Dosen")
    actor(5.50, 1.95, "Kaprodi")
    actor(5.12, 0.78, "Layanan\nAnalitik", "aktor sistem")

    L, R = 1.97, 4.02
    U = {
        "akun": (L, 3.20, "Kelola Akun\n(UC-02)"),
        "akses": (L, 2.72, "Atur Penugasan\n(UC-03)"),
        "impor": (L, 2.24, "Impor Log\n(UC-04)"),
        "riwayat": (L, 1.76, "Riwayat Import\n(UC-05)"),
        "login": (L, 1.28, "Autentikasi\n(UC-01)"),
        "sandi": (L, 0.78, "Ubah Password\n(UC-10)"),
        "dash": (R, 3.20, "Dashboard &\nStatistik (UC-06)"),
        "ews": (R, 2.72, "EWS & Insight\n(UC-07)"),
        "tindak": (R, 2.24, "Tindak Lanjut\nEWS (UC-08)"),
        "ekspor": (R, 1.76, "Ekspor Laporan\nEWS (UC-09)"),
        "hitung": (R, 0.95, "Hitung Analitik\n(UC-11)"),
    }
    for x, y, txt in U.values():
        ax.add_patch(Ellipse((x, y), 1.44, 0.40, facecolor=PALE, edgecolor=BLUE, lw=0.9, zorder=4))
        label(ax, x, y, txt, 5.6, z=6)

    def connect(ax0, ay0, cx, cy):
        dx, dy = cx - ax0, cy - ay0
        t = 1.0 / ((dx / 0.72) ** 2 + (dy / 0.20) ** 2) ** 0.5
        ax.plot([ax0, ax0 + dx * t], [ay0, ay0 + dy * t], color="#6E86A8", lw=0.7, zorder=2)

    for k in ["akun", "akses", "impor", "riwayat"]:
        connect(0.40, 3.05, U[k][0], U[k][1])
    connect(0.40, 1.40, U["login"][0], U["login"][1])
    connect(0.40, 1.40, U["sandi"][0], U["sandi"][1])
    for k in ["dash", "ews", "tindak", "ekspor"]:
        connect(5.50, 3.10, U[k][0], U[k][1])
    for k in ["dash", "ews", "ekspor"]:
        connect(5.50, 1.95, U[k][0], U[k][1])
    connect(5.12, 0.78, U["hitung"][0], U["hitung"][1])

    fig.savefig(OUT / "usecase.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


# ---------------------------------------------------------------------------
def architecture():
    H = 1.90
    fig, ax = canvas(H, 0.22)

    def comp(x, y, w, h, title, sub, fc):
        box(ax, x, y, w, h, fc=fc, ec=NAVY, lw=1.0, r=0.06)
        label(ax, x + w / 2, y + h * 0.63, title, 6.2, "bold", NAVY)
        label(ax, x + w / 2, y + h * 0.26, sub, 5.0, color=GRAY)

    comp(0.10, 1.20, 0.95, 0.60, "Pengguna", "Admin · Dosen\n· Kaprodi", "#FFFFFF")
    comp(1.28, 1.20, 1.05, 0.60, "Antarmuka Web", "Blade · Tailwind\n· Vite", "#EEF4FD")
    comp(2.55, 1.10, 1.20, 0.72, "Aplikasi Laravel", "Auth, impor,\naturan bisnis,\ndashboard, ekspor", "#DCE6F2")
    comp(3.98, 1.20, 0.80, 0.60, "MySQL", "db_analytic", "#FFFFFF")
    comp(2.55, 0.28, 1.20, 0.55, "Layanan Analytics", "Python · FastAPI\n· K-Means", AMBER_BG)

    arrow(ax, 1.06, 1.50, 1.26, 1.50)
    arrow(ax, 2.34, 1.50, 2.53, 1.50)
    arrow(ax, 3.76, 1.50, 3.96, 1.50)
    arrow(ax, 3.05, 1.08, 3.05, 0.85, color=AMBER)
    arrow(ax, 3.26, 0.85, 3.26, 1.08, color=AMBER)
    label(ax, 1.23, 1.62, "HTTPS", 4.8, color=GRAY)
    label(ax, 2.45, 1.62, "HTTP", 4.8, color=GRAY)
    label(ax, 3.86, 1.62, "SQL", 4.8, color=GRAY)
    label(ax, 3.36, 0.96, "JSON v3.1", 4.8, color=AMBER, ha="left")

    fig.savefig(OUT / "arsitektur.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


# ---------------------------------------------------------------------------
def business_flow():
    H = 1.22
    fig, ax = canvas(H, 0.18)
    steps = [
        ("Admin", "Unggah log\nCSV/XLSX"),
        ("Sistem", "Validasi header,\nnormalisasi"),
        ("Sistem", "Simpan log,\ndeteksi duplikat"),
        ("Sistem", "Kirim agregat,\nhitung analitik"),
        ("Sistem", "Simpan hasil\nanalitik"),
        ("Dosen/Kaprodi", "Dashboard, EWS,\nekspor"),
    ]
    bw, gap, x0 = 0.855, 0.13, 0.09
    for i, (lane, txt) in enumerate(steps):
        x = x0 + i * (bw + gap)
        fc = AMBER_BG if i == 0 else ("#EEF4FD" if i == 5 else PALE)
        ec = NAVY if i in (0, 5) else BLUE
        box(ax, x, 0.24, bw, 0.70, fc=fc, ec=ec, lw=0.9, r=0.06)
        label(ax, x + bw / 2, 0.59, txt, 5.2)
        label(ax, x + bw / 2, 1.10, lane, 4.9, "bold", GRAY)
        if i < len(steps) - 1:
            arrow(ax, x + bw + 0.012, 0.59, x + bw + gap - 0.012, 0.59, mutation=5)

    fig.savefig(OUT / "alur-bisnis.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


# ---------------------------------------------------------------------------
def class_box(ax, x, top, w, name, stereotype, attrs, methods):
    head = 0.20
    line_h = 0.122
    h = head + 0.05 + len(attrs) * line_h + 0.04 + (len(methods) * line_h if methods else 0)
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=0.9, r=0.03)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=NAVY, edgecolor=NAVY, zorder=3))
    label(ax, x + w / 2, top - 0.09, name, 6.6, "bold", "white")
    if stereotype:
        label(ax, x + w / 2, top - 0.165, stereotype, 4.4, color="#D9E2F3", style="italic")
    cy = top - head - 0.05
    for a in attrs:
        label(ax, x + 0.06, cy, a, 5.4, ha="left", va="center")
        cy -= line_h
    if methods:
        ax.plot([x, x + w], [cy + 0.03, cy + 0.03], color=BORDER, lw=0.6, zorder=4)
        cy -= 0.03
        for m in methods:
            label(ax, x + 0.06, cy, m, 5.2, ha="left", va="center", color="#233B63")
            cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": bottom, "w": w, "h": h}


def class_domain():
    H = 4.25
    fig, ax = canvas(H, 0.38)
    X = [0.08, 2.06, 4.04]
    w = 1.72

    class_box(ax, X[0], 4.18, w, "Prodi", "entity",
              ["id : bigint", "kode : varchar", "nama : varchar", "fakultas_id : FK"],
              ["fakultas()", "mataKuliah()", "kelas()"])
    class_box(ax, X[1], 4.18, w, "MataKuliah", "entity",
              ["id : bigint", "kode : varchar", "nama : varchar", "sks : tinyint", "prodi_id : FK"],
              ["kelas()", "aksesDosen()"])
    class_box(ax, X[2], 4.18, w, "User", "entity",
              ["id : bigint", "nama : varchar", "nomor_induk : varchar", "email : varchar", "role : enum", "is_active : bool"],
              ["kelasDiampu()", "mataKuliahAkses()", "adakahDosen()"])
    class_box(ax, X[0], 1.95, w, "Enrollment", "entity",
              ["id : bigint", "kelas_id : FK", "nim : varchar", "nama : varchar", "terdaftar_pada : ts"],
              ["namaTampil()", "inisial()"])
    class_box(ax, X[1], 1.95, w, "Kelas", "entity",
              ["id : bigint", "kode : varchar", "nama : varchar", "asal_kelas : varchar", "jenis_kelas : varchar", "mata_kuliah_id : FK", "semester : tinyint"],
              ["scopeUntukPengguna()", "punyaMahasiswa()", "label()"])
    class_box(ax, X[2], 1.95, w, "EwsTindakLanjut", "entity",
              ["id : bigint", "dosen_id : FK", "nim : varchar", "kode_mata_kuliah : varchar", "status : varchar", "catatan : text"],
              ["ditindaklanjuti_at : ts"])

    orth(ax, [(1.80, 3.75), (2.06, 3.75)], head=False)
    card(ax, 1.86, 3.82, "1"); card(ax, 2.00, 3.82, "N")
    orth(ax, [(3.78, 3.55), (4.04, 3.55)], dashed=True, head=False)
    card(ax, 3.84, 3.62, "M"); card(ax, 3.98, 3.62, "N")
    orth(ax, [(2.92, 3.03), (2.92, 1.95)], head=False)
    card(ax, 2.98, 2.90, "1"); card(ax, 2.98, 2.10, "N")
    orth(ax, [(1.80, 1.55), (2.06, 1.55)], head=False)
    card(ax, 1.86, 1.62, "1"); card(ax, 2.00, 1.62, "N")
    orth(ax, [(3.78, 1.55), (4.04, 1.55)], dashed=True, head=False)
    card(ax, 3.84, 1.62, "1"); card(ax, 3.98, 1.62, "N")
    orth(ax, [(4.90, 2.79), (4.90, 1.95)], dashed=True, head=False)
    card(ax, 4.98, 2.68, "1"); card(ax, 4.98, 2.06, "N")
    label(ax, 5.03, 2.40, "dosen", 4.4, color=GRAY, style="italic", ha="left")

    fig.savefig(OUT / "class-domain.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


def class_import():
    H = 3.50
    fig, ax = canvas(H, 0.25)

    class_box(ax, 0.08, 3.45, 1.62, "ImportBatch", "entity",
              ["id : bigint", "admin_id : FK", "nama_file", "kode_mata_kuliah", "jumlah_baris", "status : enum"],
              ["aktivitas()", "errors()", "persenBerhasil()"])
    class_box(ax, 2.12, 3.45, 1.66, "LogAktivitas", "entity",
              ["id : bigint", "import_batch_id : FK", "occurred_at", "actor_identifier", "actor_role : enum", "event_name", "sidik_jari : char"],
              ["batch()", "user()"])
    class_box(ax, 4.20, 3.45, 1.62, "AnalyticsService", "service",
              ["url : string", "timeout : int"],
              ["ping()", "analyze()", "isUnavailable()"])
    class_box(ax, 0.08, 1.45, 1.62, "LogImportError", "entity",
              ["id : bigint", "import_batch_id : FK", "nomor_baris", "kolom", "kode_error", "pesan : text"],
              ["batch()"])
    class_box(ax, 4.20, 1.60, 1.62, "StatistikKelas", "service",
              ["filter : array", "periode : string"],
              ["untuk()", "rekap()"])

    orth(ax, [(1.70, 2.85), (2.12, 2.85)], head=False)
    card(ax, 1.80, 2.93, "1"); card(ax, 2.02, 2.93, "N")
    orth(ax, [(0.89, 2.22), (0.89, 1.45)], head=False)
    card(ax, 0.97, 2.12, "1"); card(ax, 0.97, 1.56, "N")
    orth(ax, [(5.01, 1.60), (5.01, 2.55)], color=AMBER, dashed=True)
    label(ax, 5.09, 2.05, "memanggil", 4.6, color=AMBER, ha="left")

    fig.savefig(OUT / "class-import.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


# ---------------------------------------------------------------------------
def state_import():
    H = 1.88
    fig, ax = canvas(H, 0.34)

    def state(x, y, name, sub, fc=PALE):
        box(ax, x, y, 1.18, 0.56, fc=fc, ec=BLUE, lw=0.9, r=0.12)
        label(ax, x + 0.59, y + 0.34, name, 6.3, "bold", NAVY)
        label(ax, x + 0.59, y + 0.16, sub, 4.6, color=GRAY)

    ax.add_patch(Circle((0.52, 1.02), 0.07, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(1.10, 0.74, "Menunggu", "batch dibuat")
    state(2.75, 0.74, "Diproses", "header valid")
    state(4.42, 1.25, "Berhasil", "semua baris diproses", "#E7F2E7")
    state(4.42, 0.40, "Gagal", "error fatal / kosong", "#FBE9E7")

    arrow(ax, 0.60, 1.02, 1.08, 1.02, mutation=5)
    label(ax, 0.84, 1.14, "unggah", 4.4, color=GRAY)
    arrow(ax, 2.29, 1.02, 2.73, 1.02, mutation=5)
    label(ax, 2.51, 1.14, "mulai", 4.4, color=GRAY)
    arrow(ax, 3.94, 1.14, 4.40, 1.43, rad=-0.10, mutation=5)
    label(ax, 4.14, 1.40, "selesai", 4.4, color=GRAY)
    arrow(ax, 3.94, 0.90, 4.40, 0.62, rad=0.10, mutation=5)
    label(ax, 4.14, 0.66, "gagal", 4.4, color=GRAY)

    fig.savefig(OUT / "state-import.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


def state_ews():
    H = 1.72
    fig, ax = canvas(H, 0.30)

    def state(x, y, w, name, sub, fc=PALE):
        box(ax, x, y, w, 0.58, fc=fc, ec=BLUE, lw=0.9, r=0.12)
        label(ax, x + w / 2, y + 0.35, name, 6.3, "bold", NAVY)
        label(ax, x + w / 2, y + 0.17, sub, 4.6, color=GRAY)

    ax.add_patch(Circle((0.42, 1.00), 0.07, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(0.90, 0.72, 1.15, "Belum", "status bawaan")
    state(2.48, 0.72, 1.25, "Dihubungi", "catatan tersimpan", "#E7F2E7")

    arrow(ax, 0.50, 1.00, 0.88, 1.00, mutation=5)
    label(ax, 0.69, 1.12, "pilih", 4.4, color=GRAY)
    arrow(ax, 2.05, 1.12, 2.46, 1.12, rad=-0.10, mutation=5)
    label(ax, 2.26, 1.32, "simpan", 4.4, color=GRAY)
    arrow(ax, 2.46, 0.88, 2.07, 0.88, rad=-0.10, mutation=5)
    label(ax, 2.26, 0.68, "ubah", 4.4, color=GRAY)

    box(ax, 4.05, 0.35, 1.72, 1.30, fc=AMBER_BG, ec=AMBER, lw=0.8, ls=(0, (3, 2)))
    label(ax, 4.91, 1.43, "Status EWS (turunan)", 5.8, "bold", "#7A5200")
    label(ax, 4.91, 1.02, "Belum dihitung\nAman · Perhatian\nAt-Risk", 5.4, color="#5C4300")
    label(ax, 4.91, 0.55, "dari risk_level;\nbukan status tersimpan", 4.4, color=GRAY, style="italic")

    fig.savefig(OUT / "state-ews.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


# ---------------------------------------------------------------------------
def entity(ax, x, top, w, name, rows):
    head = 0.19
    line_h = 0.115
    h = head + 0.05 + len(rows) * line_h + 0.05
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=0.85, r=0.02)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=LIGHT, edgecolor=NAVY, zorder=3))
    label(ax, x + w / 2, top - head / 2, name, 6.1, "bold", NAVY)
    cy = top - head - 0.055
    for row in rows:
        key, text = (row[0], row[1]) if isinstance(row, tuple) else ("", row)
        if key in ("PK", "FK"):
            label(ax, x + 0.05, cy, key, 4.4, "bold", "#B3261E" if key == "PK" else BLUE, ha="left")
        label(ax, x + 0.22, cy, text, 5.3, ha="left", va="center")
        cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": bottom}


def erd_academic():
    H = 3.80
    fig, ax = canvas(H, 0.03)

    fak = entity(ax, 0.08, 3.75, 2.50, "fakultas",
                 [("PK", "id : bigint"), "kode : varchar(16)", "nama : varchar(255)"])
    prodi = entity(ax, 0.08, 2.62, 2.50, "prodis",
                   [("PK", "id : bigint"), "kode : varchar(16)", "nama : varchar(255)", ("FK", "fakultas_id : bigint")])
    user = entity(ax, 0.08, 1.30, 2.50, "users",
                  [("PK", "id : bigint"), "nama : varchar(255)", "nomor_induk : varchar(32)", "email : varchar(255)", "password : varchar(255)", "role : enum", ("FK", "prodi_id : bigint"), "is_active : tinyint"])
    mk = entity(ax, 3.20, 3.75, 2.50, "mata_kuliahs",
                [("PK", "id : bigint"), "kode : varchar(32)", "nama : varchar(255)", "sks : tinyint", "semester : tinyint", ("FK", "prodi_id : bigint")])
    kelas = entity(ax, 3.20, 2.45, 2.50, "kelas",
                   [("PK", "id : bigint"), "kode : varchar(32)", "nama : varchar(255)", "asal_kelas : varchar(32)", "jenis_kelas : varchar(16)", ("FK", "mata_kuliah_id : bigint"), ("FK", "prodi_id : bigint"), "tahun_akademik : varchar(16)", "semester : tinyint"])

    orth(ax, [(1.28, fak["b"]), (1.28, prodi["t"])], head=False)
    card(ax, 1.35, fak["b"] - 0.10, "1"); card(ax, 1.35, prodi["t"] + 0.09, "N")
    orth(ax, [(prodi["r"], 2.55), (3.38, mk["b"])], head=False)
    card(ax, 2.68, 2.66, "1"); card(ax, 3.30, 2.83, "N")
    orth(ax, [(prodi["r"], 2.02), (kelas["l"], 1.98)], head=False)
    card(ax, 2.66, 2.10, "1"); card(ax, 3.04, 2.06, "N")
    label(ax, 2.85, 2.22, "prodi", 4.5, color=GRAY, style="italic")
    orth(ax, [(1.28, prodi["b"]), (1.28, user["t"])], head=False)
    card(ax, 1.35, prodi["b"] - 0.10, "1"); card(ax, 1.35, user["t"] + 0.09, "N")
    orth(ax, [(4.42, mk["b"]), (4.42, kelas["t"])], head=False)
    card(ax, 4.49, mk["b"] - 0.10, "1"); card(ax, 4.49, kelas["t"] + 0.09, "N")

    fig.savefig(OUT / "erd-academic.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


def erd_access():
    H = 3.60
    fig, ax = canvas(H, 0.50)
    X = [0.08, 2.10, 4.12]
    w = 1.70

    entity(ax, X[0], 3.55, w, "users",
           [("PK", "id : bigint"), "nama : varchar", "nomor_induk", "email : varchar", "role : enum", "is_active"])
    entity(ax, X[1], 3.55, w, "kelas",
           [("PK", "id : bigint"), "kode : varchar", "nama : varchar", "asal_kelas", "jenis_kelas", "tahun_akademik"])
    entity(ax, X[2], 3.55, w, "kelas_mahasiswa",
           [("PK", "id : bigint"), ("FK", "kelas_id : bigint"), "nim : varchar(32)", "nama : varchar(255)", "terdaftar_pada"])
    entity(ax, X[0], 1.55, w, "ews_tindak_lanjut",
           [("PK", "id : bigint"), ("FK", "dosen_id : bigint"), "nim : varchar(32)", "kode_mata_kuliah", "status : varchar", "catatan : text"])
    entity(ax, X[1], 1.55, w, "kelas_dosen",
           [("PK", "id : bigint"), ("FK", "kelas_id : bigint"), ("FK", "user_id : bigint"), "peran : enum"])
    entity(ax, X[2], 1.55, w, "dosen_mata_kuliah",
           [("PK", "id : bigint"), ("FK", "user_id : bigint"), ("FK", "mata_kuliah_id")])

    orth(ax, [(0.95, 2.67), (0.95, 1.55)], head=False)
    card(ax, 1.02, 2.55, "1"); card(ax, 1.02, 1.68, "N")
    orth(ax, [(2.95, 2.67), (2.95, 1.55)], head=False)
    card(ax, 3.02, 2.55, "1"); card(ax, 3.02, 1.68, "N")
    orth(ax, [(3.80, 3.15), (4.12, 3.15)], head=False)
    card(ax, 3.86, 3.23, "1"); card(ax, 4.06, 3.23, "N")

    # users -> kelas_dosen
    orth(ax, [(1.78, 2.55), (1.88, 2.55), (1.88, 1.25), (2.10, 1.25)])
    card(ax, 1.94, 2.46, "1"); card(ax, 2.02, 1.32, "N")
    # users -> dosen_mata_kuliah
    orth(ax, [(1.78, 2.95), (2.00, 2.95), (2.00, 2.30), (4.97, 2.30), (4.97, 1.55)])
    card(ax, 1.82, 3.02, "1"); card(ax, 5.04, 1.68, "N")
    label(ax, 3.30, 2.37, "user_id (FK)", 4.4, color=GRAY, style="italic")

    fig.savefig(OUT / "erd-access.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


def erd_analytics():
    H = 3.80
    fig, ax = canvas(H, 0.34)

    batch = entity(ax, 0.08, 3.75, 1.70, "import_batches",
                   [("PK", "id : bigint"), ("FK", "admin_id : bigint"), "nama_file", "kode_mata_kuliah", "periode : varchar", "jumlah_baris", "jumlah_berhasil", "status : enum"])
    log = entity(ax, 2.10, 3.75, 1.70, "log_aktivitas",
                 [("PK", "id : bigint"), ("FK", "import_batch_id"), "occurred_at", "actor_name", "actor_identifier", "actor_role", "event_name", "kode_mata_kuliah", "sidik_jari : char"])
    ews = entity(ax, 4.12, 3.75, 1.70, "ews_tindak_lanjut",
                 [("PK", "id : bigint"), ("FK", "dosen_id : bigint"), "nim : varchar(32)", "kode_mata_kuliah", "status : varchar", "catatan : text"])
    err = entity(ax, 0.08, 1.95, 1.70, "log_import_errors",
                 [("PK", "id : bigint"), ("FK", "import_batch_id"), "nomor_baris", "kolom : varchar", "kode_error", "pesan : text"])
    hasil = entity(ax, 2.10, 1.95, 1.70, "hasil_analitik",
                   [("PK", "id : bigint"), "kode_mata_kuliah", "periode_awal", "periode_akhir", "nim : varchar(32)", "engagement_rate", "komponen : json", "cluster_label", "risk_score", "risk_level", "batch_id : logis"])

    orth(ax, [(batch["r"], 3.02), (log["l"], 3.02)], head=False)
    card(ax, 1.80, 3.10, "1"); card(ax, 2.02, 3.10, "N")
    orth(ax, [(0.93, batch["b"]), (0.93, err["t"])], head=False)
    card(ax, 1.00, batch["b"] - 0.10, "1"); card(ax, 1.00, err["t"] + 0.09, "N")
    orth(ax, [(1.50, batch["b"]), (1.50, 2.08), (2.95, 2.08), (2.95, hasil["t"])],
         dashed=True)
    label(ax, 2.18, 2.15, "batch_id (logis)", 4.4, color=GRAY, style="italic")
    orth(ax, [(3.40, log["b"]), (3.40, hasil["t"])], dashed=True)
    card(ax, 3.47, log["b"] - 0.10, "1"); card(ax, 3.47, hasil["t"] + 0.09, "N")
    orth(ax, [(3.55, hasil["t"]), (3.55, 2.30), (4.70, 2.30), (4.70, ews["b"])],
         dashed=True)
    label(ax, 4.05, 2.37, "nim + kode_mk", 4.4, color=GRAY, style="italic")

    fig.savefig(OUT / "erd-analytics.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)


if __name__ == "__main__":
    usecase_diagram()
    architecture()
    business_flow()
    class_domain()
    class_import()
    state_import()
    state_ews()
    erd_academic()
    erd_access()
    erd_analytics()
    print("selesai:", *[p.name for p in sorted(OUT.glob("*.png"))], sep="\n  ")
