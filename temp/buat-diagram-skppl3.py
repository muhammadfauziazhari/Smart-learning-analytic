# -*- coding: utf-8 -*-
"""Membuat diagram SKPPL EduTrack dengan matplotlib (tanpa Graphviz)."""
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
GREEN = "#2E7D32"
RED = "#B3261E"
GRAY = "#595959"
BORDER = "#8EA9C9"
FS = 1.9

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": "#1A1A1A"})


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=BORDER, lw=1.1, r=0.08, z=2, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r}",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=z, linestyle=ls))


def label(ax, x, y, s, size=9, weight="normal", color="#1A1A1A", ha="center", va="center",
          style="normal", z=6, rotation=0):
    ax.text(x, y, s, fontsize=size * FS, fontweight=weight, color=color, ha=ha, va=va,
            style=style, zorder=z, rotation=rotation, linespacing=1.18)


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=1.2, style="-|>", ls="-", rad=0.0, z=3, mutation=10):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=mutation,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=z, shrinkA=1, shrinkB=1))


def polyline(ax, pts, color=BLUE, lw=1.0, ls="-", label_txt=None, lx=0, ly=0, size=6.8):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=3, solid_capstyle="round")
    if label_txt:
        label(ax, lx, ly, label_txt, size, color=color, style="italic")


def actor(ax, x, y, name, note=None):
    ax.add_patch(Circle((x, y + 0.55), 0.13, fill=False, lw=1.5, ec=NAVY, zorder=5))
    ax.plot([x, x], [y + 0.42, y + 0.05], color=NAVY, lw=1.5, zorder=5)
    ax.plot([x - 0.24, x + 0.24], [y + 0.30, y + 0.30], color=NAVY, lw=1.5, zorder=5)
    ax.plot([x - 0.20, x, x + 0.20], [y - 0.28, y + 0.05, y - 0.28], color=NAVY, lw=1.5, zorder=5)
    label(ax, x, y - 0.52, name, 8.6, "bold", NAVY)
    if note:
        label(ax, x, y - 0.75, note, 7.2, color=GRAY)


def usecase(ax, x, y, text, w=2.55, h=0.84, fc=PALE):
    ax.add_patch(Ellipse((x, y), w, h, facecolor=fc, edgecolor=BLUE, lw=1.2, zorder=4))
    label(ax, x, y, text, 8.3, z=6)


def ellipse_edge(cx, cy, rx, ry, tx, ty):
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = 1.0 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5
    return cx + dx * t, cy + dy * t


def connect_uc(ax, ax0, ay0, cx, cy, rx=1.28, ry=0.42):
    ex, ey = ellipse_edge(cx, cy, rx, ry, ax0, ay0)
    ax.plot([ax0, ex], [ay0, ey], color="#6E86A8", lw=1.0, zorder=2)


# ---------------------------------------------------------------------------
def usecase_diagram():
    global FS
    FS = 2.0
    W, H = 13.6, 9.2
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.18, "Use Case Diagram EduTrack", 13, "bold", NAVY)
    ax.add_patch(Rectangle((2.55, 0.75), 8.15, 7.92, fill=False, ec=BORDER, lw=1.0,
                           ls=(0, (4, 3)), zorder=1))
    label(ax, 2.78, 8.48, "Batas sistem", 7.6, color=GRAY, ha="left", style="italic")

    actor(ax, 0.95, 7.55, "Admin")
    actor(ax, 0.95, 3.45, "Pengguna", "aktor umum")
    actor(ax, 12.65, 7.35, "Dosen")
    actor(ax, 12.65, 3.95, "Kaprodi")
    actor(ax, 11.55, 1.10, "Layanan\nAnalitik", "aktor sistem")

    U = {
        "login": (4.35, 4.35, "Autentikasi\n(UC-01)"),
        "akun": (4.35, 8.05, "Kelola Akun\n(UC-02)"),
        "akses": (4.35, 7.15, "Atur Penugasan\ndan Akses (UC-03)"),
        "impor": (4.35, 6.25, "Impor dan Validasi\nLog (UC-04)"),
        "riwayat": (4.35, 5.35, "Lihat Riwayat\nImport (UC-05)"),
        "sandi": (4.35, 3.40, "Ubah Password\n(UC-10)"),
        "dash": (8.85, 7.95, "Lihat Dashboard\ndan Statistik (UC-06)"),
        "ews": (8.85, 7.05, "Lihat EWS dan\nInsight (UC-07)"),
        "tindak": (8.85, 6.15, "Tindak Lanjut\nEWS (UC-08)"),
        "ekspor": (8.85, 5.25, "Ekspor Laporan\nEWS (UC-09)"),
        "hitung": (8.85, 1.70, "Hitung Engagement,\nKlaster, dan\nRisiko (UC-11)"),
    }
    for key, (x, y, txt) in U.items():
        usecase(ax, x, y, txt, w=2.60 if key != "hitung" else 2.45, h=0.86 if key != "hitung" else 0.96)

    for key in ["akun", "akses", "impor", "riwayat"]:
        connect_uc(ax, 0.95, 7.55, U[key][0], U[key][1])
    connect_uc(ax, 0.95, 3.45, U["login"][0], U["login"][1])
    connect_uc(ax, 0.95, 3.45, U["sandi"][0], U["sandi"][1])
    for key in ["dash", "ews", "tindak", "ekspor"]:
        connect_uc(ax, 12.65, 7.35, U[key][0], U[key][1])
    for key in ["dash", "ews", "ekspor"]:
        connect_uc(ax, 12.65, 3.95, U[key][0], U[key][1])
    connect_uc(ax, 11.55, 1.10, U["hitung"][0], U["hitung"][1], rx=1.25, ry=0.48)

    label(ax, 6.6, 0.35,
          "Admin, Dosen, dan Kaprodi adalah aktor yang memakai autentikasi; tanpa login tidak ada use case yang dapat dijalankan.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "usecase.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ---------------------------------------------------------------------------
def architecture():
    global FS
    FS = 2.0
    W, H = 10.4, 4.2
    fig, ax = canvas(W, H)

    def comp(x, y, w, h, title, sub, fc):
        box(ax, x, y, w, h, fc=fc, ec=NAVY, lw=1.3, r=0.10)
        label(ax, x + w / 2, y + h * 0.64, title, 9.2, "bold", NAVY)
        label(ax, x + w / 2, y + h * 0.27, sub, 7.5, color=GRAY)

    comp(0.25, 2.55, 2.15, 1.10, "Pengguna", "Admin · Dosen · Kaprodi", "#FFFFFF")
    comp(2.95, 2.55, 2.35, 1.10, "Antarmuka Web", "Blade · Tailwind · Vite", "#EEF4FD")
    comp(5.85, 2.35, 2.55, 1.50, "Aplikasi Laravel", "Auth, impor, aturan bisnis,\ndashboard, ekspor", "#DCE6F2")
    comp(8.95, 2.55, 1.30, 1.10, "MySQL", "db_analytic", "#FFFFFF")
    comp(5.85, 0.55, 2.55, 1.05, "Layanan Analytics", "Python · FastAPI · K-Means", "#FDF1D6")

    arrow(ax, 2.42, 3.10, 2.93, 3.10)
    label(ax, 2.68, 3.28, "HTTPS", 7.2, color=GRAY)
    arrow(ax, 5.32, 3.10, 5.83, 3.10)
    label(ax, 5.58, 3.28, "HTTP", 7.2, color=GRAY)
    arrow(ax, 8.42, 3.10, 8.93, 3.10)
    label(ax, 8.68, 3.28, "SQL", 7.2, color=GRAY)
    arrow(ax, 7.15, 2.33, 7.15, 1.62, color=AMBER)
    arrow(ax, 7.68, 1.62, 7.68, 2.33, color=AMBER)
    label(ax, 7.42, 1.98, "JSON v3.1", 7.2, color=AMBER)
    label(ax, 7.12, 0.22, "Layanan Python tidak pernah mengakses basis data; hasil dikirim ke Laravel untuk disimpan.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "arsitektur.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ---------------------------------------------------------------------------
def business_flow():
    global FS
    FS = 2.0
    W, H = 13.2, 3.0
    fig, ax = canvas(W, H)
    steps = [
        ("Admin", "Unggah log\nCSV/XLSX"),
        ("Sistem", "Validasi header &\nnormalisasi baris"),
        ("Sistem", "Simpan log &\ndeteksi duplikat"),
        ("Sistem", "Kirim agregat &\nhitung analitik"),
        ("Sistem", "Simpan hasil\nanalitik"),
        ("Dosen/Kaprodi", "Dashboard, EWS,\ntindak lanjut, ekspor"),
    ]
    bw, bh, gap = 1.86, 0.92, 0.24
    x0 = 0.28
    for i, (lane, txt) in enumerate(steps):
        x = x0 + i * (bw + gap)
        fc = "#FDF1D6" if i == 0 else ("#EEF4FD" if i == 5 else PALE)
        box(ax, x, 1.05, bw, bh, fc=fc, ec=BLUE if i not in (0, 5) else NAVY, lw=1.2, r=0.10)
        label(ax, x + bw / 2, 1.05 + bh / 2, txt, 8.2)
        label(ax, x + bw / 2, 2.22, lane, 7.2, "bold", GRAY)
        if i < len(steps) - 1:
            arrow(ax, x + bw + 0.015, 1.51, x + bw + gap - 0.015, 1.51, mutation=9)
    label(ax, W / 2, 0.62,
          "Kegagalan validasi dicatat pada log_import_errors; kegagalan layanan analitik tidak menghentikan dashboard (fallback).",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "alur-bisnis.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ---------------------------------------------------------------------------
def class_box(ax, x, top, w, name, stereotype, attrs, methods):
    head = 0.42
    line_h = 0.205
    h = head + 0.16 + len(attrs) * line_h + 0.12 + (len(methods) * line_h + 0.14 if methods else 0)
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=1.2, r=0.04)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=NAVY, edgecolor=NAVY, zorder=3))
    label(ax, x + w / 2, top - 0.19, name, 9.0, "bold", "white")
    if stereotype:
        label(ax, x + w / 2, top - 0.335, stereotype, 6.6, color="#D9E2F3", style="italic")
    cy = top - head - 0.16
    for a in attrs:
        label(ax, x + 0.10, cy, a, 7.25, ha="left", va="center")
        cy -= line_h
    if methods:
        ax.plot([x, x + w], [cy + 0.09, cy + 0.09], color=BORDER, lw=0.8, zorder=4)
        cy -= 0.09
        for m in methods:
            label(ax, x + 0.10, cy, m, 7.05, ha="left", va="center", color="#233B63")
            cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": top - h, "w": w, "h": h}


def relation(ax, p1, p2, left="1", right="N", dashed=False, text=None, tx=0, ty=0, rad=0.0):
    ls = (0, (4, 3)) if dashed else "-"
    arrow(ax, p1[0], p1[1], p2[0], p2[1], color=BLUE, lw=1.0, style="-", ls=ls, rad=rad)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    d = max((dx * dx + dy * dy) ** 0.5, 0.001)
    ux, uy = dx / d, dy / d
    label(ax, p1[0] + ux * 0.24, p1[1] + uy * 0.24, left, 7.2, "bold", BLUE)
    label(ax, p2[0] - ux * 0.24, p2[1] - uy * 0.24, right, 7.2, "bold", BLUE)
    if text:
        label(ax, (p1[0] + p2[0]) / 2 + tx, (p1[1] + p2[1]) / 2 + ty, text, 6.8,
              color=GRAY, style="italic")


def class_domain():
    global FS
    FS = 2.0
    W, H = 12.0, 9.0
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.20, "Class diagram domain inti", 12, "bold", NAVY)

    prodi = class_box(ax, 0.30, 8.45, 3.00, "Prodi", "entity",
                      ["id : bigint", "kode : varchar(16)", "nama : varchar(255)", "fakultas_id : bigint"],
                      ["fakultas() : BelongsTo", "mataKuliah() : HasMany", "kelas() : HasMany"])
    mk = class_box(ax, 4.20, 8.45, 3.20, "MataKuliah", "entity",
                   ["id : bigint", "kode : varchar(32)", "nama : varchar(255)", "sks : tinyint", "semester : tinyint", "prodi_id : bigint"],
                   ["kelas() : HasMany", "aksesDosen() : BelongsToMany"])
    user = class_box(ax, 8.30, 8.45, 3.40, "User", "entity",
                     ["id : bigint", "nama : varchar(255)", "nomor_induk : varchar(32)", "email : varchar(255)", "role : enum", "is_active : boolean"],
                     ["kelasDiampu() : BelongsToMany", "mataKuliahAkses() : BelongsToMany", "adakahDosen() : bool"])
    enroll = class_box(ax, 0.30, 5.25, 3.00, "Enrollment", "entity",
                       ["id : bigint", "kelas_id : bigint", "nim : varchar(32)", "nama : varchar(255)", "terdaftar_pada : timestamp"],
                       ["namaTampil() : string", "inisial() : string"])
    kelas = class_box(ax, 4.20, 5.35, 3.20, "Kelas", "entity",
                      ["id : bigint", "kode : varchar(32)", "nama : varchar(255)", "asal_kelas : varchar(32)", "jenis_kelas : varchar(16)", "tahun_akademik : varchar(16)", "semester : tinyint"],
                      ["scopeUntukPengguna() : Builder", "punyaMahasiswa() : bool", "label() : string"])
    ews = class_box(ax, 8.30, 5.25, 3.40, "EwsTindakLanjut", "entity",
                    ["id : bigint", "dosen_id : bigint", "nim : varchar(32)", "kode_mata_kuliah : varchar(32)", "status : varchar(20)", "catatan : text"],
                    ["ditindaklanjuti_at : datetime"])

    relation(ax, (prodi["r"], 7.55), (mk["l"], 7.55), "1", "N")
    relation(ax, (mk["r"], 7.10), (user["l"], 7.10), "M", "N", dashed=True, text="akses M:N", ty=0.14)
    relation(ax, (mk["l"] + 1.55, mk["b"]), (kelas["l"] + 1.55, kelas["t"]), "1", "N")
    relation(ax, (kelas["l"], 3.85), (enroll["r"], 3.85), "1", "N")
    relation(ax, (kelas["r"], 3.85), (ews["l"], 3.85), "1", "N", dashed=True, text="nim +\nkode_mk", ty=0.18)
    relation(ax, (user["l"] + 2.55, user["b"]), (ews["l"] + 2.55, ews["t"]), "1", "N", dashed=True, text="dosen", tx=0.18, ty=0)

    label(ax, 6.0, 0.62,
          "Mahasiswa bukan pengguna sistem. Identitasnya hanya disimpan pada Enrollment (NIM + nama),\ntanpa akun, email, atau password.",
          7.4, color=GRAY, style="italic")
    fig.savefig(OUT / "class-domain.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def class_import():
    global FS
    FS = 2.0
    W, H = 11.5, 8.0
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.20, "Class diagram impor, analitik, dan layanan", 12, "bold", NAVY)

    batch = class_box(ax, 0.30, 7.55, 3.80, "ImportBatch", "entity",
                      ["id : bigint", "admin_id : bigint", "nama_file : varchar(255)", "kode_mata_kuliah : varchar(32)", "periode : varchar(16)", "jumlah_baris : int", "jumlah_berhasil : int", "status : enum"],
                      ["aktivitas() : HasMany", "errors() : HasMany", "persenBerhasil() : float", "selesai() : bool"])
    log = class_box(ax, 4.55, 7.55, 3.80, "LogAktivitas", "entity",
                    ["id : bigint", "import_batch_id : bigint", "occurred_at : datetime", "actor_identifier : varchar(32)", "actor_role : enum", "context_type : varchar(64)", "event_name : varchar(255)", "sidik_jari : char(32)"],
                    ["batch() : BelongsTo", "user() : BelongsTo", "sidikJari() : string"])
    err = class_box(ax, 0.30, 4.05, 3.80, "LogImportError", "entity",
                    ["id : bigint", "import_batch_id : bigint", "nomor_baris : int", "kolom : varchar(64)", "kode_error : varchar(64)", "pesan : text"],
                    ["batch() : BelongsTo"])
    svc = class_box(ax, 9.00, 7.55, 2.30, "AnalyticsService", "service",
                    ["url : string", "timeout : int"],
                    ["ping() : array", "analyze() : array", "isUnavailable() : bool"])
    stat = class_box(ax, 9.00, 4.05, 2.30, "StatistikKelas", "service",
                     ["filter : array", "periode : string"],
                     ["untuk() : array", "rekap() : array"])

    relation(ax, (batch["r"], 6.55), (log["l"], 6.55), "1", "N")
    relation(ax, (batch["l"] + 2.0, batch["b"]), (err["l"] + 2.0, err["t"]), "1", "N")
    arrow(ax, 8.98, 6.65, 8.35, 7.10, color=AMBER, lw=1.0, ls=(0, (4, 3)), style="-|>")
    label(ax, 8.68, 6.55, "mengirim\nagregat", 6.2, color=AMBER, ha="center")
    arrow(ax, 10.15, 4.03, 10.15, 5.53, color=AMBER, lw=1.0, ls=(0, (4, 3)), style="-|>")
    label(ax, 10.30, 4.78, "memanggil", 6.6, color=AMBER, ha="left")

    label(ax, 5.6, 0.55,
          "AnalyticsService hanya bertukar JSON dengan FastAPI. Penulisan hasil analitik tetap dilakukan Laravel.",
          7.4, color=GRAY, style="italic")
    fig.savefig(OUT / "class-import.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ---------------------------------------------------------------------------
def state_import():
    global FS
    FS = 1.8
    W, H = 10.6, 4.6
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.16, "Siklus hidup batch import", 11, "bold", NAVY)

    def state(x, y, name, sub, fc=PALE):
        box(ax, x, y, 2.15, 0.95, fc=fc, ec=BLUE, lw=1.2, r=0.20)
        label(ax, x + 1.075, y + 0.57, name, 9.2, "bold", NAVY)
        label(ax, x + 1.075, y + 0.27, sub, 6.9, color=GRAY)

    ax.add_patch(Circle((0.42, 2.55), 0.11, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(1.05, 2.08, "Menunggu", "batch dibuat")
    state(4.00, 2.08, "Diproses", "header valid")
    state(7.35, 3.10, "Berhasil", "semua baris diproses", "#E7F2E7")
    state(7.35, 1.05, "Gagal", "error fatal / tanpa baris", "#FBE9E7")

    arrow(ax, 0.55, 2.55, 1.02, 2.55)
    label(ax, 0.78, 2.75, "unggah", 6.8, color=GRAY)
    arrow(ax, 3.07, 2.55, 3.98, 2.55)
    label(ax, 3.52, 2.76, "mulai proses", 6.8, color=GRAY)
    arrow(ax, 6.02, 2.72, 7.33, 3.40, rad=-0.10)
    label(ax, 6.56, 3.30, "selesai", 6.8, color=GRAY)
    arrow(ax, 6.02, 2.38, 7.33, 1.60, rad=0.10)
    label(ax, 6.56, 1.68, "gagal", 6.8, color=GRAY)

    label(ax, 5.3, 0.45,
          "Status disimpan pada import_batches.status. Batch gagal tetap menyimpan pesan dan baris error.",
          7.3, color=GRAY, style="italic")
    fig.savefig(OUT / "state-import.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def state_ews():
    global FS
    FS = 1.9
    W, H = 10.6, 4.4
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.16, "Siklus hidup tindak lanjut EWS", 11, "bold", NAVY)

    def state(x, y, name, sub, fc=PALE):
        box(ax, x, y, 2.35, 1.00, fc=fc, ec=BLUE, lw=1.2, r=0.20)
        label(ax, x + 1.175, y + 0.60, name, 9.2, "bold", NAVY)
        label(ax, x + 1.175, y + 0.28, sub, 6.9, color=GRAY)

    ax.add_patch(Circle((0.45, 2.55), 0.11, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(1.15, 2.05, "Belum", "status bawaan")
    state(4.55, 2.05, "Dihubungi", "catatan tersimpan", "#E7F2E7")

    arrow(ax, 0.58, 2.55, 1.12, 2.55)
    label(ax, 0.82, 2.75, "pilih", 6.6, color=GRAY)
    arrow(ax, 3.52, 2.72, 4.53, 2.72, rad=-0.08)
    label(ax, 4.03, 3.02, "simpan status =\ndihubungi", 6.6, color=GRAY)
    arrow(ax, 4.53, 2.32, 3.54, 2.32, rad=-0.08)
    label(ax, 4.03, 1.94, "ubah kembali", 6.6, color=GRAY)

    box(ax, 7.55, 1.35, 2.65, 2.40, fc="#FDF1D6", ec=AMBER, lw=1.0, ls=(0, (3, 2)))
    label(ax, 8.87, 3.42, "Status EWS (turunan)", 8.0, "bold", "#7A5200")
    label(ax, 8.87, 2.78, "Belum dihitung\nAman\nPerhatian\nAt-Risk", 7.4, color="#5C4300")
    label(ax, 8.87, 1.70, "dihitung dari risk_level;\ntidak disimpan sebagai status", 6.5, color=GRAY, style="italic")

    label(ax, 5.3, 0.45,
          "Tindak lanjut dicatat per dosen dan NIM pada ews_tindak_lanjut; status EWS berasal dari hasil analitik.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "state-ews.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ---------------------------------------------------------------------------
def entity(ax, x, top, w, name, rows):
    head = 0.34
    line_h = 0.185
    h = head + 0.10 + len(rows) * line_h + 0.08
    bottom = top - h
    box(ax, x, bottom, w, h, fc="white", ec=NAVY, lw=1.1, r=0.03)
    ax.add_patch(Rectangle((x, top - head), w, head, facecolor=LIGHT, edgecolor=NAVY, zorder=3))
    label(ax, x + w / 2, top - head / 2, name, 7.8, "bold", NAVY)
    cy = top - head - 0.13
    for row in rows:
        key, text = (row[0], row[1]) if isinstance(row, tuple) else ("", row)
        if key in ("PK", "FK"):
            label(ax, x + 0.08, cy, key, 5.7, "bold", RED if key == "PK" else BLUE, ha="left")
        label(ax, x + 0.34, cy, text, 6.55, ha="left", va="center")
        cy -= line_h
    return {"l": x, "r": x + w, "t": top, "b": bottom}


def erd_academic():
    global FS
    FS = 2.1
    W, H = 9.8, 8.9
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.20, "ERD akademik: fakultas sampai kelas", 12, "bold", NAVY)

    fak = entity(ax, 0.30, 8.45, 2.85, "fakultas",
                 [("PK", "id : bigint"), "kode : varchar(16)", "nama : varchar(255)"])
    prodi = entity(ax, 0.30, 6.95, 2.85, "prodis",
                   [("PK", "id : bigint"), "kode : varchar(16)", "nama : varchar(255)", ("FK", "fakultas_id : bigint")])
    user = entity(ax, 0.30, 4.05, 2.85, "users",
                  [("PK", "id : bigint"), "nama : varchar(255)", "nomor_induk : varchar(32)", "email : varchar(255)", "password : varchar(255)", "role : enum", ("FK", "prodi_id : bigint"), "is_active : boolean"])
    mk = entity(ax, 4.75, 8.45, 3.05, "mata_kuliahs",
                [("PK", "id : bigint"), "kode : varchar(32)", "nama : varchar(255)", "sks : tinyint", "semester : tinyint", ("FK", "prodi_id : bigint")])
    kelas = entity(ax, 4.75, 6.35, 3.05, "kelas",
                   [("PK", "id : bigint"), "kode : varchar(32)", "nama : varchar(255)", "asal_kelas : varchar(32)", "jenis_kelas : varchar(16)", ("FK", "mata_kuliah_id : bigint"), ("FK", "prodi_id : bigint"), "tahun_akademik : varchar(16)", "semester : tinyint"])

    relation(ax, (fak["l"] + 1.42, fak["b"]), (prodi["l"] + 1.42, prodi["t"]), "1", "N")
    relation(ax, (prodi["r"], 7.75), (mk["l"], 7.85), "1", "N")
    relation(ax, (prodi["r"], 6.55), (kelas["l"], 6.05), "1", "N", text="prodi", tx=-0.15, ty=0.10)
    relation(ax, (prodi["l"] + 1.42, prodi["b"]), (user["l"] + 1.42, user["t"]), "1", "N")
    relation(ax, (mk["l"] + 1.52, mk["b"]), (kelas["l"] + 1.52, kelas["t"]), "1", "N")

    label(ax, 6.3, 0.85,
          "Kelas menyimpan kunci mata kuliah dan prodi. Satu kelas berisi banyak mahasiswa melalui kelas_mahasiswa.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "erd-academic.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def erd_access():
    global FS
    FS = 2.0
    W, H = 12.4, 9.0
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.20, "ERD akses dan mahasiswa", 12, "bold", NAVY)

    user = entity(ax, 0.30, 8.55, 3.00, "users",
                  [("PK", "id : bigint"), "nama : varchar(255)", "nomor_induk : varchar(32)", "email : varchar(255)", "role : enum", "is_active : boolean"])
    kelas = entity(ax, 4.60, 8.55, 3.00, "kelas",
                   [("PK", "id : bigint"), "kode : varchar(32)", "nama : varchar(255)", "asal_kelas : varchar(32)", "jenis_kelas : varchar(16)", "tahun_akademik : varchar(16)"])
    mhs = entity(ax, 8.90, 8.55, 3.10, "kelas_mahasiswa",
                 [("PK", "id : bigint"), ("FK", "kelas_id : bigint"), "nim : varchar(32)", "nama : varchar(255)", "terdaftar_pada : timestamp"])
    ews = entity(ax, 0.30, 5.05, 3.00, "ews_tindak_lanjut",
                 [("PK", "id : bigint"), ("FK", "dosen_id : bigint"), "nim : varchar(32)", "kode_mata_kuliah : varchar(32)", "status : varchar(20)", "catatan : text"])
    kd = entity(ax, 4.60, 5.05, 3.00, "kelas_dosen",
                [("PK", "id : bigint"), ("FK", "kelas_id : bigint"), ("FK", "user_id : bigint"), "peran : enum"])
    dmk = entity(ax, 8.90, 5.05, 3.10, "dosen_mata_kuliah",
                 [("PK", "id : bigint"), ("FK", "user_id : bigint"), ("FK", "mata_kuliah_id : bigint")])

    relation(ax, (user["l"] + 1.5, user["b"]), (ews["l"] + 1.5, ews["t"]), "1", "N")
    relation(ax, (user["l"] + 2.65, user["b"]), (kd["l"], kd["t"] + 0.3), "1", "N")
    relation(ax, (kelas["l"] + 1.5, kelas["b"]), (kd["l"] + 1.5, kd["t"]), "1", "N")
    relation(ax, (kelas["r"], 7.45), (mhs["l"], 7.45), "1", "N")
    # users -> dosen_mata_kuliah, dirutekan di antara dua baris
    polyline(ax, [(user["l"] + 2.15, user["b"]), (user["l"] + 2.15, 6.40), (10.45, 6.40), (10.45, dmk["t"])],
             color=BLUE, ls="-")
    label(ax, 0.30 + 2.15, 6.55, "1", 7.2, "bold", BLUE)
    label(ax, 10.45, 5.22, "N", 7.2, "bold", BLUE)
    label(ax, 8.30, 6.54, "user_id (FK)", 6.8, color=GRAY, style="italic")

    label(ax, 6.2, 2.55,
          "Akses Dosen berasal dari kelas_dosen (pengampu/pembantu) dan dosen_mata_kuliah (izin mata kuliah).\nMahasiswa tidak memiliki akun; NIM pada kelas_mahasiswa menjadi penghubung ke hasil analitik.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "erd-access.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def erd_analytics():
    global FS
    FS = 2.0
    W, H = 13.2, 7.9
    fig, ax = canvas(W, H)
    label(ax, W / 2, H - 0.18, "ERD impor log, hasil analitik, dan tindak lanjut", 12, "bold", NAVY)

    batch = entity(ax, 0.30, 6.85, 4.10, "import_batches",
                   [("PK", "id : bigint"), ("FK", "admin_id : bigint"), "nama_file : varchar(255)", "kode_mata_kuliah : varchar(32)", "periode : varchar(16)", "jumlah_baris : int", "jumlah_berhasil : int", "jumlah_duplikat : int", "status : enum", "pesan : text"])
    log = entity(ax, 5.05, 6.85, 3.95, "log_aktivitas",
                 [("PK", "id : bigint"), ("FK", "import_batch_id : bigint"), "occurred_at : datetime", "actor_name : varchar(255)", "actor_identifier : varchar(32)", "actor_role : enum", "event_name : varchar(255)", "kode_mata_kuliah : varchar(32)", "sidik_jari : char(32)"])
    err = entity(ax, 0.30, 3.85, 4.10, "log_import_errors",
                 [("PK", "id : bigint"), ("FK", "import_batch_id : bigint"), "nomor_baris : int", "kolom : varchar(64)", "kode_error : varchar(64)", "pesan : text"])
    hasil = entity(ax, 5.05, 3.95, 3.95, "hasil_analitik",
                   [("PK", "id : bigint"), "kode_mata_kuliah : varchar(32)", "periode_awal : varchar(7)", "periode_akhir : varchar(7)", "nim : varchar(32)", "engagement_rate : decimal", "komponen : json", "cluster_label : varchar(255)", "risk_score : decimal", "risk_level : varchar(16)", "batch_id : bigint"])
    ews = entity(ax, 9.75, 5.45, 3.10, "ews_tindak_lanjut",
                 [("PK", "id : bigint"), ("FK", "dosen_id : bigint"), "nim : varchar(32)", "kode_mata_kuliah : varchar(32)", "status : varchar(20)", "catatan : text"])

    relation(ax, (batch["l"] + 2.05, batch["b"]), (err["l"] + 2.05, err["t"]), "1", "N")
    relation(ax, (batch["r"], 6.20), (log["l"], 6.20), "1", "N")
    relation(ax, (batch["r"], 3.95), (hasil["l"], 4.10), "1", "N", dashed=True, text="batch_id\n(logis)", tx=-0.30, ty=0.22)
    relation(ax, (log["r"] - 0.9, log["b"]), (hasil["l"] + 2.2, hasil["t"]), "1", "N", dashed=True)
    relation(ax, (hasil["r"], 4.80), (ews["l"], 4.80), "1", "N", dashed=True)

    label(ax, 6.6, 1.15,
          "Garis putus-putus menunjukkan relasi logis tanpa foreign key fisik. batch_id menunjuk batch sumber;\nnim dan kode_mata_kuliah menghubungkan hasil ke mahasiswa dan mata kuliah.",
          7.2, color=GRAY, style="italic")
    fig.savefig(OUT / "erd-analytics.png", dpi=220, bbox_inches="tight", pad_inches=0.06)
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
