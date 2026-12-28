# -*- coding: utf-8 -*-
"""Membuat sequence diagram UC-01..UC-11 dan state machine tambahan.

Keluaran:
  temp/diagram/seq-uc01.png ... seq-uc11.png
  temp/diagram/state-user.png
  temp/diagram/state-sesi.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

OUT = Path(__file__).parent / "diagram"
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

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6, "text.color": "#1A1A1A"})
W = 5.9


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


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=0.8, style="-|>", ls="-", rad=0.0, z=3, mutation=5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=mutation,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=z,
                                 shrinkA=0.5, shrinkB=0.5))


def sequence(name, lifelines, messages, note=None):
    """lifelines: [(key, label), ...]
    messages: [(from, to, text, kind)] kind: sync|return|self
    """
    n = len(lifelines)
    left, right = 0.55, W - 0.35
    xs = {k: left + i * (right - left) / max(n - 1, 1) for i, (k, _) in enumerate(lifelines)}
    top = 0.55 + len(messages) * 0.42 + 0.55
    fig, ax = canvas(top, 0.0)

    # lifeline headers
    for k, lbl in lifelines:
        x = xs[k]
        w = max(0.88, min(1.25, len(lbl) * 0.075 + 0.25))
        box(ax, x - w / 2, top - 0.42, w, 0.34, fc=LIGHT, ec=NAVY, lw=0.9, r=0.04)
        label(ax, x, top - 0.25, lbl, 5.4, "bold", NAVY)
        ax.plot([x, x], [0.28, top - 0.42], color=BORDER, lw=0.7, ls=(0, (2.5, 2)), zorder=1)

    # messages
    y = top - 0.72
    for frm, to, text, kind in messages:
        x1, x2 = xs[frm], xs[to]
        if kind == "self":
            loop_w = 0.42
            ax.plot([x1, x1 + loop_w, x1 + loop_w, x1 + 0.02], [y, y, y - 0.18, y - 0.18],
                    color=NAVY, lw=0.75, zorder=3)
            arrow(ax, x1 + loop_w, y - 0.18, x1 + 0.02, y - 0.18, color=NAVY, lw=0.75, mutation=4.5)
            label(ax, x1 + loop_w + 0.04, y - 0.05, text, 4.7, color="#1A1A1A", ha="left")
            y -= 0.42
            continue
        dashed = kind == "return"
        color = GRAY if dashed else NAVY
        ls = (0, (2.5, 1.8)) if dashed else "-"
        # activation nudge for short gap
        dirn = 1 if x2 > x1 else -1
        pad = 0.03 * dirn
        arrow(ax, x1 + pad, y, x2 - pad, y, color=color, lw=0.75, ls=ls, mutation=4.8)
        mid = (x1 + x2) / 2
        label(ax, mid, y + 0.08, text, 4.7, color="#333333")
        y -= 0.42

    if note:
        label(ax, W / 2, 0.12, note, 4.3, color=GRAY, style="italic")
    fig.savefig(OUT / name, dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)
    print("ok", name)


# ---------------------------------------------------------------------------
# Sequence diagrams UC-01..UC-11
# ---------------------------------------------------------------------------

sequence("seq-uc01.png",
    [("u", "Pengguna"), ("v", "Halaman Login"), ("c", "AuthController"), ("m", "User/Session")],
    [
        ("u", "v", "isi email & password", "sync"),
        ("v", "c", "POST /login", "sync"),
        ("c", "c", "validasi input", "self"),
        ("c", "m", "Auth::attempt()", "sync"),
        ("m", "c", "user + role/aktif", "return"),
        ("c", "m", "buat sesi", "sync"),
        ("c", "v", "redirect dashboard peran", "return"),
        ("v", "u", "tampilkan dashboard", "return"),
    ])

sequence("seq-uc02.png",
    [("a", "Admin"), ("v", "Halaman Kelola Akun"), ("c", "AkunController"), ("db", "User/DB")],
    [
        ("a", "v", "buka Kelola Akun", "sync"),
        ("v", "c", "GET /admin/akun", "sync"),
        ("c", "db", "ambil daftar akun", "sync"),
        ("db", "c", "data akun", "return"),
        ("c", "v", "tampilkan daftar", "return"),
        ("a", "v", "simpan akun/izin", "sync"),
        ("v", "c", "POST/PUT akun", "sync"),
        ("c", "db", "simpan + hash password", "sync"),
        ("db", "c", "ok", "return"),
        ("c", "v", "notifikasi berhasil", "return"),
    ])

sequence("seq-uc03.png",
    [("a", "Admin"), ("v", "Halaman Penugasan"), ("c", "PenugasanController"), ("db", "Kelas/DB")],
    [
        ("a", "v", "pilih mata kuliah", "sync"),
        ("v", "c", "GET penugasan", "sync"),
        ("c", "db", "ambil kelas & dosen", "sync"),
        ("db", "c", "data penugasan", "return"),
        ("a", "v", "tetapkan pengampu", "sync"),
        ("v", "c", "POST simpan penugasan", "sync"),
        ("c", "c", "validasi 1 pengampu", "self"),
        ("c", "db", "simpan kelas_dosen", "sync"),
        ("db", "c", "ok", "return"),
        ("c", "v", "tampilkan hasil", "return"),
    ])

sequence("seq-uc04.png",
    [("a", "Admin"), ("v", "Halaman Upload Log"), ("c", "LogImportController"), ("imp", "LogCsvImporter/DB")],
    [
        ("a", "v", "unggah CSV/XLSX", "sync"),
        ("v", "c", "POST file + konteks", "sync"),
        ("c", "imp", "pratinjau & validasi", "sync"),
        ("imp", "c", "ringkasan/masalah", "return"),
        ("c", "v", "tampilkan pratinjau", "return"),
        ("a", "v", "konfirmasi simpan", "sync"),
        ("v", "c", "POST simpan", "sync"),
        ("c", "imp", "simpan batch + log valid", "sync"),
        ("imp", "c", "statistik batch", "return"),
        ("c", "v", "status import", "return"),
    ])

sequence("seq-uc05.png",
    [("a", "Admin"), ("v", "Halaman Riwayat Import"), ("c", "LogImportController"), ("db", "ImportBatch/Storage")],
    [
        ("a", "v", "buka Riwayat Import", "sync"),
        ("v", "c", "GET riwayat", "sync"),
        ("c", "db", "ambil batch terbaru", "sync"),
        ("db", "c", "daftar batch", "return"),
        ("c", "v", "tampilkan tabel batch", "return"),
        ("a", "v", "lihat rincian/unduh", "sync"),
        ("v", "c", "GET detail/berkas", "sync"),
        ("c", "db", "ambil error/berkas", "sync"),
        ("db", "c", "rincian/stream", "return"),
        ("c", "v", "tampilkan/unduh", "return"),
    ])

sequence("seq-uc06.png",
    [("d", "Dosen/Kaprodi"), ("v", "Dashboard"), ("c", "DashboardController"), ("svc", "Statistik/Analytics")],
    [
        ("d", "v", "buka dashboard", "sync"),
        ("v", "c", "GET dashboard+filter", "sync"),
        ("c", "c", "cek cakupan akses", "self"),
        ("c", "svc", "hitung agregat kelas", "sync"),
        ("svc", "c", "ringkasan/seri/grafik", "return"),
        ("c", "v", "render Blade+Chart", "return"),
        ("v", "d", "tampilkan dashboard", "return"),
    ])

sequence("seq-uc07.png",
    [("d", "Dosen/Kaprodi"), ("v", "Halaman EWS"), ("c", "DashboardController"), ("svc", "PenentuStatusEws/DB")],
    [
        ("d", "v", "buka tab EWS", "sync"),
        ("v", "c", "GET EWS+filter", "sync"),
        ("c", "svc", "ambil hasil analitik", "sync"),
        ("svc", "c", "skor + profil klaster", "return"),
        ("c", "svc", "hitung status EWS", "sync"),
        ("svc", "c", "Aman/Perhatian/At-Risk", "return"),
        ("c", "v", "tampilkan daftar EWS", "return"),
        ("d", "v", "buka rincian mahasiswa", "sync"),
        ("v", "d", "tampilkan alasan risiko", "return"),
    ])

sequence("seq-uc08.png",
    [("d", "Dosen"), ("v", "Panel EWS"), ("c", "DashboardController"), ("db", "EwsTindakLanjut")],
    [
        ("d", "v", "pilih mahasiswa", "sync"),
        ("v", "c", "GET rincian", "sync"),
        ("c", "v", "tampilkan detail", "return"),
        ("d", "v", "isi status+catatan", "sync"),
        ("v", "c", "POST tindak-lanjut", "sync"),
        ("c", "c", "validasi akses/cakupan", "self"),
        ("c", "db", "updateOrCreate()", "sync"),
        ("db", "c", "tersimpan", "return"),
        ("c", "v", "notifikasi & muat ulang", "return"),
    ])

sequence("seq-uc09.png",
    [("d", "Dosen/Kaprodi"), ("v", "Halaman Laporan"), ("c", "DashboardController"), ("svc", "Statistik/Ekspor")],
    [
        ("d", "v", "atur filter laporan", "sync"),
        ("v", "c", "GET export CSV/PDF", "sync"),
        ("c", "c", "cek cakupan akses", "self"),
        ("c", "svc", "ambil data sesuai filter", "sync"),
        ("svc", "c", "baris laporan", "return"),
        ("c", "svc", "bangun CSV/PDF", "sync"),
        ("svc", "c", "berkas siap", "return"),
        ("c", "v", "respons unduhan", "return"),
    ])

sequence("seq-uc10.png",
    [("u", "Pengguna"), ("v", "Halaman Pengaturan"), ("c", "ProfilController"), ("db", "User/Hash")],
    [
        ("u", "v", "buka pengaturan", "sync"),
        ("v", "c", "GET pengaturan", "sync"),
        ("c", "v", "form password", "return"),
        ("u", "v", "isi password lama/baru", "sync"),
        ("v", "c", "POST ubah password", "sync"),
        ("c", "db", "cek password lama", "sync"),
        ("db", "c", "cocok", "return"),
        ("c", "db", "simpan hash baru", "sync"),
        ("db", "c", "ok", "return"),
        ("c", "v", "notifikasi berhasil", "return"),
    ])

sequence("seq-uc11.png",
    [("lar", "AnalyticsService"), ("api", "FastAPI /analyze"), ("eng", "Engagement/Cluster/Risk"), ("db", "HasilAnalitik DB")],
    [
        ("lar", "api", "POST payload agregat", "sync"),
        ("api", "eng", "hitung engagement", "sync"),
        ("eng", "api", "nilai engagement", "return"),
        ("api", "eng", "jalankan K-Means", "sync"),
        ("eng", "api", "cluster + profil", "return"),
        ("api", "eng", "hitung risiko", "sync"),
        ("eng", "api", "risk score/level", "return"),
        ("api", "lar", "respons JSON hasil", "return"),
        ("lar", "db", "simpan hasil_analitik", "sync"),
        ("db", "lar", "tersimpan", "return"),
    ])


# ---------------------------------------------------------------------------
# State machine tambahan
# ---------------------------------------------------------------------------

def state_user():
    H = 1.72
    fig, ax = canvas(H, 0.30)

    def state(x, y, w, name, sub, fc=PALE):
        box(ax, x, y, w, 0.58, fc=fc, ec=BLUE, lw=0.9, r=0.12)
        label(ax, x + w / 2, y + 0.35, name, 6.3, "bold", NAVY)
        label(ax, x + w / 2, y + 0.17, sub, 4.6, color=GRAY)

    ax.add_patch(Circle((0.42, 1.00), 0.07, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(0.90, 0.72, 1.10, "Aktif", "is_active = true", GREEN)
    state(2.55, 0.72, 1.20, "Nonaktif", "is_active = false", RED)

    arrow(ax, 0.50, 1.00, 0.88, 1.00, mutation=5)
    label(ax, 0.69, 1.12, "buat akun", 4.4, color=GRAY)
    arrow(ax, 2.00, 1.12, 2.53, 1.12, rad=-0.10, mutation=5)
    label(ax, 2.27, 1.32, "nonaktifkan", 4.4, color=GRAY)
    arrow(ax, 2.53, 0.88, 2.02, 0.88, rad=-0.10, mutation=5)
    label(ax, 2.27, 0.68, "aktifkan", 4.4, color=GRAY)

    box(ax, 4.05, 0.45, 1.72, 1.10, fc=AMBER_BG, ec=AMBER, lw=0.8, ls=(0, (3, 2)))
    label(ax, 4.91, 1.33, "Dampak", 5.8, "bold", "#7A5200")
    label(ax, 4.91, 0.92, "Nonaktif:\nlogin ditolak\nsesi tidak dibuat", 5.2, color="#5C4300")

    fig.savefig(OUT / "state-user.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)
    print("ok state-user.png")


def state_sesi():
    H = 1.72
    fig, ax = canvas(H, 0.30)

    def state(x, y, w, name, sub, fc=PALE):
        box(ax, x, y, w, 0.58, fc=fc, ec=BLUE, lw=0.9, r=0.12)
        label(ax, x + w / 2, y + 0.35, name, 6.3, "bold", NAVY)
        label(ax, x + w / 2, y + 0.17, sub, 4.6, color=GRAY)

    ax.add_patch(Circle((0.38, 1.00), 0.07, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    state(0.82, 0.72, 1.10, "Tamu", "belum login", PALE)
    state(2.48, 0.72, 1.45, "Terautentikasi", "sesi aktif", GREEN)

    arrow(ax, 0.46, 1.00, 0.80, 1.00, mutation=5)
    label(ax, 0.63, 1.12, "buka", 4.4, color=GRAY)
    arrow(ax, 1.92, 1.12, 2.46, 1.12, rad=-0.10, mutation=5)
    label(ax, 2.20, 1.34, "login valid", 4.4, color=GRAY)
    arrow(ax, 2.46, 0.88, 1.94, 0.88, rad=-0.10, mutation=5)
    label(ax, 2.20, 0.66, "logout / sesi habis", 4.4, color=GRAY)

    # gagal login loop
    arrow(ax, 1.25, 0.72, 1.25, 0.44, color=GRAY, lw=0.7, mutation=4)
    arrow(ax, 1.25, 0.44, 1.05, 0.44, color=GRAY, lw=0.7, mutation=4)
    arrow(ax, 1.05, 0.44, 1.05, 0.72, color=GRAY, lw=0.7, mutation=4)
    label(ax, 1.48, 0.44, "login gagal", 4.2, color=GRAY, ha="left")

    box(ax, 4.18, 0.45, 1.60, 1.10, fc=AMBER_BG, ec=AMBER, lw=0.8, ls=(0, (3, 2)))
    label(ax, 4.98, 1.33, "Guard", 5.8, "bold", "#7A5200")
    label(ax, 4.98, 0.92, "peran + cakupan\ndicek tiap request", 5.2, color="#5C4300")

    fig.savefig(OUT / "state-sesi.png", dpi=300, bbox_inches=None, pad_inches=0)
    plt.close(fig)
    print("ok state-sesi.png")


state_user()
state_sesi()
print("selesai")
