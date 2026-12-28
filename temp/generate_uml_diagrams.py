# -*- coding: utf-8 -*-
"""Generator UML Sequence Diagram dan State Machine Diagram untuk SKPPL EduTrack.

Menghasilkan:
- 11 Sequence Diagram UML (seq-uc01.png .. seq-uc11.png) dengan frame `sd`,
  stick figure aktor, activation bar, dan combined fragment (`alt`, `opt`, `loop`).
- 6 State Machine Diagram UML (state-import.png, state-ews.png,
  state-ews-status.png, state-user.png, state-sesi.png, state-analytics.png)
  dengan initial state, state rounded, transition `[guard] / action`, dan final state.

Output disimpan ke:
- temp/diagram/
- docs/diagrams/sequence/
- docs/diagrams/state-machine/
"""
from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (
    Circle,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)

ROOT = Path(__file__).resolve().parent.parent
OUT_TEMP = ROOT / "temp" / "diagram"
OUT_SEQ = ROOT / "docs" / "diagrams" / "sequence"
OUT_STATE = ROOT / "docs" / "diagrams" / "state-machine"

for d in (OUT_TEMP, OUT_SEQ, OUT_STATE):
    d.mkdir(parents=True, exist_ok=True)

# Palet warna UML profesional (selaras template & identitas akademik)
NAVY = "#1B365D"
BLUE = "#2B579A"
SLATE = "#4A5568"
TEXT = "#1A202C"
PALE_BLUE = "#EDF2FA"
HEADER_BLUE = "#DCE6F2"
GREEN_BG = "#EBF7ED"
GREEN_EC = "#2E7D32"
RED_BG = "#FDEDEC"
RED_EC = "#C0392B"
AMBER_BG = "#FEF7E0"
AMBER_EC = "#B7791F"
FRAME_BORDER = "#4A607A"
LIFELINE_COLOR = "#7A8CA5"
ACT_FILL = "#FFFFFF"
ACT_EDGE = "#1B365D"
FRAG_BG = "#F8FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "text.color": TEXT,
})


def save_both(fig, filename: str, copy_dir: Path) -> None:
    p1 = OUT_TEMP / filename
    fig.savefig(p1, dpi=300, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    shutil.copy2(p1, copy_dir / filename)
    print(f"OK: {filename} -> {p1} & {copy_dir / filename}")


# ===========================================================================
# 1. RENDERER SEQUENCE DIAGRAM UML
# ===========================================================================

def _draw_pentagon_tag(ax, x: float, y_top: float, text: str, h: float = 0.28,
                       pad_x: float = 0.14, fc: str = "#EBF1F8", ec: str = FRAME_BORDER,
                       fontsize: float = 7.8, bold: bool = True) -> float:
    w = max(0.70, len(text) * 0.082 + pad_x * 2)
    cut = 0.10
    pts = [
        (x, y_top),
        (x + w, y_top),
        (x + w, y_top - h + cut),
        (x + w - cut, y_top - h),
        (x, y_top - h),
    ]
    poly = Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=8)
    ax.add_patch(poly)
    ax.text(
        x + (w - cut * 0.3) / 2, y_top - h / 2, text,
        fontsize=fontsize, fontweight="bold" if bold else "normal",
        color=NAVY, ha="center", va="center", zorder=9,
    )
    return w


def _draw_actor(ax, x: float, y_center: float, name: str) -> None:
    # Stick figure UML standar
    head_r = 0.10
    ax.add_patch(Circle((x, y_center + 0.23), head_r, facecolor="white",
                        edgecolor=NAVY, linewidth=1.3, zorder=6))
    # Badan
    ax.plot([x, x], [y_center + 0.13, y_center - 0.08], color=NAVY, lw=1.3, zorder=6)
    # Tangan
    ax.plot([x - 0.16, x + 0.16], [y_center + 0.06, y_center + 0.06], color=NAVY, lw=1.3, zorder=6)
    # Kaki
    ax.plot([x - 0.13, x, x + 0.13], [y_center - 0.25, y_center - 0.08, y_center - 0.25],
            color=NAVY, lw=1.3, zorder=6)
    # Label di bawah
    ax.text(x, y_center - 0.36, name, fontsize=7.8, fontweight="bold",
            color=NAVY, ha="center", va="top", zorder=6)


def _draw_lifeline_box(ax, x: float, y_center: float, label: str, w: float) -> None:
    h = 0.44
    box = FancyBboxPatch(
        (x - w / 2, y_center - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=HEADER_BLUE, edgecolor=NAVY, linewidth=1.1, zorder=6,
    )
    ax.add_patch(box)
    ax.text(x, y_center, label, fontsize=7.6, fontweight="bold",
            color=NAVY, ha="center", va="center", zorder=7)


def render_sequence_diagram(
    filename: str,
    title: str,
    lifelines: list[tuple[str, str, str]],
    items: list[dict],
) -> None:
    """
    lifelines: [(key, label, kind)] dengan kind in {'actor', 'object'}
    items: daftar elemen berurutan:
      - {'type': 'msg', 'from': k1, 'to': k2, 'text': '...', 'kind': 'sync'|'return'|'self'}
      - {'type': 'frag_start', 'op': 'alt'|'opt'|'loop', 'guard': '[...]'}
      - {'type': 'frag_else', 'guard': '[...]'}
      - {'type': 'frag_end'}
    """
    n = len(lifelines)
    # Hitung lebar kotak tiap lifeline
    box_widths = {}
    for k, lbl, kind in lifelines:
        if kind == "actor":
            box_widths[k] = max(1.05, len(lbl) * 0.09 + 0.2)
        else:
            box_widths[k] = max(1.30, len(lbl) * 0.088 + 0.34)

    # Tentukan posisi X tiap lifeline dengan jarak antar pusat yang lapang
    min_gap = 2.35
    xs: dict[str, float] = {}
    cur_x = 1.05 + box_widths[lifelines[0][0]] / 2
    for idx, (k, lbl, kind) in enumerate(lifelines):
        if idx > 0:
            prev_k = lifelines[idx - 1][0]
            needed = max(min_gap, (box_widths[prev_k] + box_widths[k]) / 2 + 0.75)
            cur_x += needed
        xs[k] = cur_x

    # Pastikan jarak antara pasangan lifeline yang bersebelahan cukup untuk label pesan terpanjang
    key_idx = {k: i for i, (k, _, _) in enumerate(lifelines)}
    for it in items:
        if it["type"] == "msg" and it.get("kind") != "self":
            i1, i2 = key_idx[it["from"]], key_idx[it["to"]]
            if abs(i1 - i2) == 1:
                k_left = lifelines[min(i1, i2)][0]
                k_right = lifelines[max(i1, i2)][0]
                need_w = len(it["text"]) * 0.068 + 0.45
                cur_gap = xs[k_right] - xs[k_left]
                if need_w > cur_gap:
                    shift = need_w - cur_gap
                    for j in range(max(i1, i2), len(lifelines)):
                        xs[lifelines[j][0]] += shift

    # Cek apakah lifeline paling kanan punya self-call agar frame kanan tidak mepet
    extra_right = 0.75
    last_k = lifelines[-1][0]
    for it in items:
        if it["type"] == "msg" and it.get("kind") == "self" and it["from"] == last_k:
            txt_w = len(it["text"]) * 0.072 + 0.75
            extra_right = max(extra_right, txt_w)

    frame_left = 0.20
    frame_right = xs[last_k] + max(box_widths[last_k] / 2 + 0.50, extra_right)
    fig_w = frame_right + 0.25

    # Hitung tinggi berdasarkan item
    step_msg = 0.46
    step_self = 0.56
    step_frag_hdr = 0.40
    step_frag_else = 0.36
    step_frag_end = 0.24

    total_body_h = 0.48
    for it in items:
        t = it["type"]
        if t == "msg":
            total_body_h += step_self if it.get("kind") == "self" else step_msg
        elif t == "frag_start":
            total_body_h += step_frag_hdr
        elif t == "frag_else":
            total_body_h += step_frag_else
        elif t == "frag_end":
            total_body_h += step_frag_end

    header_h = 1.42
    bottom_pad = 0.45
    fig_h = header_h + total_body_h + bottom_pad

    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    frame_top = fig_h - 0.12
    frame_bottom = 0.14

    # Frame utama sd
    frame_rect = Rectangle(
        (frame_left, frame_bottom),
        frame_right - frame_left,
        frame_top - frame_bottom,
        facecolor="white",
        edgecolor=FRAME_BORDER,
        linewidth=1.1,
        zorder=1,
    )
    ax.add_patch(frame_rect)
    _draw_pentagon_tag(ax, frame_left, frame_top, f"sd {title}", h=0.30, fontsize=8.0)

    # Posisi header lifeline
    y_header = frame_top - 0.78
    y_lifeline_top = y_header - 0.56
    y_lifeline_bot = frame_bottom + 0.16

    for k, lbl, kind in lifelines:
        x = xs[k]
        if kind == "actor":
            _draw_actor(ax, x, y_header + 0.04, lbl)
            y_start = y_header - 0.48
        else:
            _draw_lifeline_box(ax, x, y_header, lbl, box_widths[k])
            y_start = y_header - 0.24
        ax.plot([x, x], [y_lifeline_bot, y_start], color=LIFELINE_COLOR,
                lw=0.95, ls=(0, (4, 3)), zorder=2)

    # Render messages dan combined fragments
    y = y_lifeline_top - 0.24
    frag_stack: list[dict] = []
    # Track activation spans sederhana per lifeline (bar tipis saat menerima/mengirim)
    act_spans: dict[str, list[tuple[float, float]]] = {k: [] for k, _, _ in lifelines}
    msg_coords: list[tuple[dict, float]] = []

    # Pass 1: tentukan koordinat y setiap item dan fragmen
    y_cursor = y
    frag_boxes: list[dict] = []
    for it in items:
        t = it["type"]
        if t == "frag_start":
            frag_stack.append({
                "op": it["op"],
                "guard": it.get("guard", ""),
                "y_top": y_cursor + 0.10,
                "else_ys": [],
                "else_guards": [],
                "depth": len(frag_stack),
            })
            y_cursor -= step_frag_hdr
        elif t == "frag_else":
            if frag_stack:
                frag_stack[-1]["else_ys"].append(y_cursor + 0.12)
                frag_stack[-1]["else_guards"].append(it.get("guard", ""))
            y_cursor -= step_frag_else
        elif t == "frag_end":
            if frag_stack:
                fb = frag_stack.pop()
                fb["y_bot"] = y_cursor + 0.04
                frag_boxes.append(fb)
            y_cursor -= step_frag_end
        elif t == "msg":
            msg_coords.append((it, y_cursor))
            y_cursor -= step_self if it.get("kind") == "self" else step_msg

    # Gambar combined fragments di belakang pesan
    for fb in frag_boxes:
        pad_d = fb["depth"] * 0.12
        fx1 = frame_left + 0.24 + pad_d
        fx2 = frame_right - 0.24 - pad_d
        fy1 = fb["y_bot"]
        fy2 = fb["y_top"]
        ax.add_patch(Rectangle(
            (fx1, fy1), fx2 - fx1, fy2 - fy1,
            facecolor=FRAG_BG, edgecolor="#64748B", linewidth=0.95, alpha=0.55, zorder=2,
        ))
        tag_w = _draw_pentagon_tag(ax, fx1, fy2, fb["op"], h=0.24, pad_x=0.10,
                                   fc="#E2E8F0", ec="#64748B", fontsize=7.3)
        if fb["guard"]:
            ax.text(fx1 + tag_w + 0.10, fy2 - 0.12, fb["guard"],
                    fontsize=7.2, fontweight="bold", color=SLATE,
                    ha="left", va="center", zorder=9,
                    bbox=dict(boxstyle="square,pad=0.05", facecolor="white", edgecolor="none", alpha=0.92))
        for ey, eg in zip(fb["else_ys"], fb["else_guards"]):
            ax.plot([fx1, fx2], [ey, ey], color="#64748B", lw=0.85, ls=(0, (4, 3)), zorder=3)
            if eg:
                ax.text(fx1 + 0.12, ey - 0.14, eg, fontsize=7.1, fontweight="bold",
                        color=SLATE, ha="left", va="center", zorder=9,
                        bbox=dict(boxstyle="square,pad=0.05", facecolor="white", edgecolor="none", alpha=0.92))

    # Hitung activation bar sederhana: setiap lifeline punya bar dari pesan pertama hingga terakhir
    lifeline_ys: dict[str, list[float]] = {k: [] for k, _, _ in lifelines}
    for it, my in msg_coords:
        lifeline_ys[it["from"]].append(my)
        lifeline_ys[it["to"]].append(my)
        if it.get("kind") == "self":
            lifeline_ys[it["from"]].append(my - 0.24)

    act_w = 0.12
    for k, ys_list in lifeline_ys.items():
        if len(ys_list) >= 2:
            y_max = max(ys_list) + 0.08
            y_min = min(ys_list) - 0.08
            ax.add_patch(Rectangle(
                (xs[k] - act_w / 2, y_min), act_w, y_max - y_min,
                facecolor=ACT_FILL, edgecolor=ACT_EDGE, linewidth=0.85, zorder=4,
            ))

    # Gambar semua pesan
    for it, my in msg_coords:
        frm = it["from"]
        to = it["to"]
        txt = it["text"]
        kind = it.get("kind", "sync")
        x1, x2 = xs[frm], xs[to]

        if kind == "self":
            loop_w = 0.42
            x_edge = x1 + act_w / 2
            ax.plot([x_edge, x_edge + loop_w, x_edge + loop_w],
                    [my, my, my - 0.22], color=NAVY, lw=0.95, zorder=5)
            ax.add_patch(FancyArrowPatch(
                (x_edge + loop_w, my - 0.22), (x_edge, my - 0.22),
                arrowstyle="-|>", mutation_scale=8, linewidth=0.95,
                color=NAVY, zorder=5,
            ))
            ax.text(x_edge + loop_w + 0.08, my - 0.11, txt,
                    fontsize=7.2, color=TEXT, ha="left", va="center", zorder=7,
                    bbox=dict(boxstyle="square,pad=0.04", facecolor="white", edgecolor="none", alpha=0.85))
            continue

        dirn = 1 if x2 > x1 else -1
        sx1 = x1 + dirn * (act_w / 2)
        sx2 = x2 - dirn * (act_w / 2)

        if kind == "return":
            ls = (0, (3.5, 2.2))
            col = SLATE
            arr_style = "->"
        else:
            ls = "-"
            col = NAVY
            arr_style = "-|>"

        ax.add_patch(FancyArrowPatch(
            (sx1, my), (sx2, my),
            arrowstyle=arr_style, mutation_scale=8.5,
            linewidth=0.95, linestyle=ls, color=col, zorder=5,
        ))
        mid_x = (sx1 + sx2) / 2
        ax.text(mid_x, my + 0.07, txt, fontsize=7.2, color=TEXT,
                ha="center", va="bottom", zorder=7,
                bbox=dict(boxstyle="square,pad=0.04", facecolor="white", edgecolor="none", alpha=0.85))

    save_both(fig, filename, OUT_SEQ)


# ===========================================================================
# DEFINISI 11 SEQUENCE DIAGRAM EDU-TRACK
# ===========================================================================

def build_all_sequences() -> None:
    # UC-01
    render_sequence_diagram(
        "seq-uc01.png",
        "Autentikasi Pengguna (UC-01)",
        [
            ("u", "Pengguna", "actor"),
            ("v", ":HalamanLogin", "object"),
            ("c", ":AuthController", "object"),
            ("m", ":User / Session", "object"),
        ],
        [
            {"type": "msg", "from": "u", "to": "v", "text": "isi email & password, klik Masuk", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST /login", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "validasi & cek RateLimiter", "kind": "self"},
            {"type": "frag_start", "op": "alt", "guard": "[percobaan <= 5x dalam 60 detik]"},
            {"type": "msg", "from": "c", "to": "m", "text": "Auth::attempt(kredensial, is_active=true)", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "hasil autentikasi + role", "kind": "return"},
            {"type": "frag_start", "op": "alt", "guard": "[kredensial valid & akun aktif]"},
            {"type": "msg", "from": "c", "to": "m", "text": "session()->regenerate()", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "v", "text": "redirect dashboard peran", "kind": "return"},
            {"type": "msg", "from": "v", "to": "u", "text": "tampilkan dashboard", "kind": "return"},
            {"type": "frag_else", "guard": "[password salah / akun nonaktif]"},
            {"type": "msg", "from": "c", "to": "c", "text": "RateLimiter::hit()", "kind": "self"},
            {"type": "msg", "from": "c", "to": "v", "text": "pesan kesalahan spesifik", "kind": "return"},
            {"type": "frag_end"},
            {"type": "frag_else", "guard": "[melebihi batas percobaan]"},
            {"type": "msg", "from": "c", "to": "v", "text": "tolak login (tunggu detik tersisa)", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-02
    render_sequence_diagram(
        "seq-uc02.png",
        "Kelola Akun Pengguna (UC-02)",
        [
            ("a", "Admin", "actor"),
            ("v", ":HalamanKelolaAkun", "object"),
            ("c", ":AkunController", "object"),
            ("m", ":User & MataKuliah", "object"),
        ],
        [
            {"type": "msg", "from": "a", "to": "v", "text": "buka tab Kelola Akun", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /admin/akun", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "m", "text": "ambil daftar User & MataKuliah", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "User[] & MataKuliah[]", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "tampilkan daftar akun", "kind": "return"},
            {"type": "msg", "from": "a", "to": "v", "text": "tambah / ubah akun & izin MK", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST / PUT /admin/akun", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "validasi unik email & nomor_induk", "kind": "self"},
            {"type": "frag_start", "op": "alt", "guard": "[data valid]"},
            {"type": "msg", "from": "c", "to": "m", "text": "simpan User (hash password) & sync MK", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "data tersimpan", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "notifikasi berhasil", "kind": "return"},
            {"type": "frag_else", "guard": "[email / nomor_induk duplikat]"},
            {"type": "msg", "from": "c", "to": "v", "text": "pesan error validasi", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-03
    render_sequence_diagram(
        "seq-uc03.png",
        "Atur Penugasan dan Akses (UC-03)",
        [
            ("a", "Admin", "actor"),
            ("v", ":HalamanPenugasan", "object"),
            ("c", ":PenugasanController", "object"),
            ("m", ":Kelas & User", "object"),
        ],
        [
            {"type": "msg", "from": "a", "to": "v", "text": "buka tab Penugasan", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /admin/penugasan", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "m", "text": "ambil daftar kelas, dosen & roster", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "Kelas[] & User[]", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "tampilkan tabel penugasan", "kind": "return"},
            {"type": "msg", "from": "a", "to": "v", "text": "pilih kelas & dosen pengampu/pembantu", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST /admin/penugasan/kelas/{id}/dosen", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "validasi dosen aktif & aturan pengampu", "kind": "self"},
            {"type": "frag_start", "op": "alt", "guard": "[penugasan valid]"},
            {"type": "msg", "from": "c", "to": "m", "text": "simpan pivot kelas_dosen", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "ok", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "notifikasi & perbarui daftar", "kind": "return"},
            {"type": "frag_else", "guard": "[dosen nonaktif / melanggar aturan]"},
            {"type": "msg", "from": "c", "to": "v", "text": "tolak & tampilkan pesan kesalahan", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-04
    render_sequence_diagram(
        "seq-uc04.png",
        "Impor dan Validasi Log LMS (UC-04)",
        [
            ("a", "Admin", "actor"),
            ("v", ":HalamanUploadLog", "object"),
            ("c", ":LogImportController", "object"),
            ("s", ":LogCsvImporter", "object"),
            ("p", ":MoodleLogParser", "object"),
        ],
        [
            {"type": "msg", "from": "a", "to": "v", "text": "unggah berkas CSV/XLSX", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "v", "text": "pratinjau header & jumlah baris", "kind": "self"},
            {"type": "msg", "from": "a", "to": "v", "text": "konfirmasi simpan impor", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST /admin/log-import", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "s", "text": "import(file, admin, tahun, semester)", "kind": "sync"},
            {"type": "msg", "from": "s", "to": "s", "text": "buatBatch(status='menunggu')", "kind": "self"},
            {"type": "msg", "from": "s", "to": "p", "text": "petakanHeader() & kolomWajib()", "kind": "sync"},
            {"type": "msg", "from": "p", "to": "s", "text": "hasil pemetaan header", "kind": "return"},
            {"type": "frag_start", "op": "alt", "guard": "[header wajib lengkap]"},
            {"type": "msg", "from": "s", "to": "s", "text": "ubah status='diproses'", "kind": "self"},
            {"type": "frag_start", "op": "loop", "guard": "[per chunk 1000 baris]"},
            {"type": "msg", "from": "s", "to": "p", "text": "parseBaris() & normalisasi waktu", "kind": "sync"},
            {"type": "msg", "from": "s", "to": "s", "text": "simpan log_aktivitas (sidik_jari) / log_error", "kind": "self"},
            {"type": "frag_end"},
            {"type": "msg", "from": "s", "to": "c", "text": "ImportBatch (status='berhasil')", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "tampilkan ringkasan jumlah baris", "kind": "return"},
            {"type": "frag_else", "guard": "[header tidak valid / file rusak]"},
            {"type": "msg", "from": "s", "to": "c", "text": "ImportBatch (status='gagal')", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "tampilkan pesan gagal impor", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-05
    render_sequence_diagram(
        "seq-uc05.png",
        "Lihat Riwayat Import (UC-05)",
        [
            ("a", "Admin", "actor"),
            ("v", ":HalamanRiwayat", "object"),
            ("c", ":LogImportController", "object"),
            ("m", ":ImportBatch & Error", "object"),
            ("st", ":Storage", "object"),
        ],
        [
            {"type": "msg", "from": "a", "to": "v", "text": "buka tab Riwayat Import", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /admin/log-import", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "m", "text": "latest()->with('admin')->paginate(10)", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "daftar batch & log_import_errors", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "render tabel riwayat & rincian error", "kind": "return"},
            {"type": "frag_start", "op": "opt", "guard": "[Admin mengunduh berkas asli batch]"},
            {"type": "msg", "from": "a", "to": "v", "text": "klik Unduh Berkas", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /admin/log-import/{batch}/unduh", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "st", "text": "Storage::exists(path) & download()", "kind": "sync"},
            {"type": "msg", "from": "st", "to": "c", "text": "stream berkas asli", "kind": "return"},
            {"type": "msg", "from": "c", "to": "a", "text": "respons unduhan CSV/XLSX", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-06
    render_sequence_diagram(
        "seq-uc06.png",
        "Lihat Dashboard dan Statistik (UC-06)",
        [
            ("u", "Dosen / Kaprodi", "actor"),
            ("v", ":DashboardView", "object"),
            ("c", ":DashboardController", "object"),
            ("sk", ":StatistikKelas", "object"),
            ("an", ":AnalyticsService", "object"),
        ],
        [
            {"type": "msg", "from": "u", "to": "v", "text": "buka dashboard / terapkan filter", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /{role}/dashboard?filter", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "sk", "text": "untuk(user, filter)", "kind": "sync"},
            {"type": "msg", "from": "sk", "to": "sk", "text": "Kelas::scopeUntukPengguna(user)", "kind": "self"},
            {"type": "msg", "from": "sk", "to": "an", "text": "ambil hasil_analitik / cek status layanan", "kind": "sync"},
            {"type": "frag_start", "op": "alt", "guard": "[hasil analitik tersedia]"},
            {"type": "msg", "from": "an", "to": "sk", "text": "engagement, klaster & risk_score", "kind": "return"},
            {"type": "frag_else", "guard": "[layanan analytics tidak tersedia]"},
            {"type": "msg", "from": "an", "to": "sk", "text": "data tersimpan + tanda belum dihitung", "kind": "return"},
            {"type": "frag_end"},
            {"type": "msg", "from": "sk", "to": "c", "text": "ringkasan, grafik & tabel kelas", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "render Blade + Chart", "kind": "return"},
            {"type": "msg", "from": "v", "to": "u", "text": "tampilkan dashboard terfilter", "kind": "return"},
        ],
    )

    # UC-07
    render_sequence_diagram(
        "seq-uc07.png",
        "Lihat EWS dan Insight Risiko (UC-07)",
        [
            ("u", "Dosen / Kaprodi", "actor"),
            ("v", ":HalamanEws", "object"),
            ("c", ":DashboardController", "object"),
            ("sk", ":StatistikKeaktifan", "object"),
            ("pe", ":PenentuStatusEws", "object"),
        ],
        [
            {"type": "msg", "from": "u", "to": "v", "text": "buka tab EWS & atur filter", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /{role}/dashboard?tab=ews", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "sk", "text": "untuk(user, filter, petaAnalitik)", "kind": "sync"},
            {"type": "msg", "from": "sk", "to": "pe", "text": "selaraskanKelas(data, role)", "kind": "sync"},
            {"type": "msg", "from": "pe", "to": "pe", "text": "evaluasi risk_score vs EwsThreshold(role)", "kind": "self"},
            {"type": "msg", "from": "pe", "to": "sk", "text": "status EWS (Aman/Perhatian/At-Risk/Belum)", "kind": "return"},
            {"type": "msg", "from": "sk", "to": "c", "text": "daftar mahasiswa terurut risiko tertinggi", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "tampilkan tabel EWS", "kind": "return"},
            {"type": "frag_start", "op": "opt", "guard": "[pengguna membuka rincian mahasiswa]"},
            {"type": "msg", "from": "u", "to": "v", "text": "klik Detail / Insight mahasiswa", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "u", "text": "tampilkan 4 komponen, klaster & alasan risiko", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-08
    render_sequence_diagram(
        "seq-uc08.png",
        "Tindak Lanjut EWS (UC-08)",
        [
            ("d", "Dosen", "actor"),
            ("v", ":PanelEws", "object"),
            ("c", ":DashboardController", "object"),
            ("m", ":EwsTindakLanjut", "object"),
        ],
        [
            {"type": "msg", "from": "d", "to": "v", "text": "pilih mahasiswa pada daftar EWS", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "d", "text": "tampilkan detail & form tindak lanjut", "kind": "return"},
            {"type": "msg", "from": "d", "to": "v", "text": "pilih status (Belum/Dihubungi) & catatan", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST /dosen/ews/tindak-lanjut", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "validasi status, nim & catatan", "kind": "self"},
            {"type": "msg", "from": "c", "to": "m", "text": "updateOrCreate([dosen_id, nim], data)", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "data tindak lanjut tersimpan", "kind": "return"},
            {"type": "msg", "from": "c", "to": "v", "text": "redirect tab=ews + notifikasi sukses", "kind": "return"},
            {"type": "msg", "from": "v", "to": "d", "text": "perbarui status tindak lanjut di daftar", "kind": "return"},
        ],
    )

    # UC-09
    render_sequence_diagram(
        "seq-uc09.png",
        "Ekspor Laporan EWS (UC-09)",
        [
            ("u", "Dosen / Kaprodi", "actor"),
            ("v", ":HalamanLaporanEws", "object"),
            ("c", ":DashboardController", "object"),
            ("sk", ":StatistikKeaktifan", "object"),
            ("ex", ":CSV / DomPDF", "object"),
        ],
        [
            {"type": "msg", "from": "u", "to": "v", "text": "atur filter & klik Ekspor CSV / PDF", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "GET /dosen/ews/export[-pdf]?filter", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "sk", "text": "untuk(user, filter + status_ews)", "kind": "sync"},
            {"type": "msg", "from": "sk", "to": "c", "text": "baris mahasiswa sesuai cakupan", "kind": "return"},
            {"type": "frag_start", "op": "alt", "guard": "[format CSV]"},
            {"type": "msg", "from": "c", "to": "ex", "text": "tulis stream CSV ber-BOM UTF-8", "kind": "sync"},
            {"type": "msg", "from": "ex", "to": "u", "text": "unduh berkas ews-dosen-*.csv", "kind": "return"},
            {"type": "frag_else", "guard": "[format PDF]"},
            {"type": "msg", "from": "c", "to": "ex", "text": "Pdf::loadView('exports.ews-pdf')", "kind": "sync"},
            {"type": "msg", "from": "ex", "to": "u", "text": "unduh berkas ews-dosen-*.pdf", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-10
    render_sequence_diagram(
        "seq-uc10.png",
        "Ubah Password Mandiri (UC-10)",
        [
            ("u", "Pengguna", "actor"),
            ("v", ":TabSettings", "object"),
            ("c", ":ProfilController", "object"),
            ("m", ":UserModel", "object"),
        ],
        [
            {"type": "msg", "from": "u", "to": "v", "text": "buka tab Settings & isi form password", "kind": "sync"},
            {"type": "msg", "from": "v", "to": "c", "text": "POST /akun/password", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "validasi min:8, confirmed, different", "kind": "self"},
            {"type": "msg", "from": "c", "to": "m", "text": "Hash::check(password_lama)", "kind": "sync"},
            {"type": "msg", "from": "m", "to": "c", "text": "hasil kecocokan", "kind": "return"},
            {"type": "frag_start", "op": "alt", "guard": "[password lama cocok]"},
            {"type": "msg", "from": "c", "to": "m", "text": "update(['password' => password_baru])", "kind": "sync"},
            {"type": "msg", "from": "c", "to": "c", "text": "session()->regenerate()", "kind": "self"},
            {"type": "msg", "from": "c", "to": "v", "text": "redirect tab Settings + pesan sukses", "kind": "return"},
            {"type": "frag_else", "guard": "[password lama salah]"},
            {"type": "msg", "from": "c", "to": "v", "text": "redirect + pesan error password_lama", "kind": "return"},
            {"type": "frag_end"},
        ],
    )

    # UC-11
    render_sequence_diagram(
        "seq-uc11.png",
        "Hitung Engagement, Klaster, dan Risiko (UC-11)",
        [
            ("as", ":AnalyticsService", "object"),
            ("api", ":FastAPI (/analyze)", "object"),
            ("eng", ":Engagement", "object"),
            ("cls", ":Clustering", "object"),
            ("rsk", ":RiskScorer", "object"),
        ],
        [
            {"type": "msg", "from": "as", "to": "api", "text": "POST /analyze (batch_id, students[])", "kind": "sync"},
            {"type": "msg", "from": "api", "to": "api", "text": "validasi Pydantic & MAX_STUDENTS", "kind": "self"},
            {"type": "frag_start", "op": "alt", "guard": "[payload valid & layanan aktif]"},
            {"type": "msg", "from": "api", "to": "eng", "text": "hitung_engagement(metrics, batas)", "kind": "sync"},
            {"type": "msg", "from": "eng", "to": "api", "text": "engagement_rate + 4 komponen", "kind": "return"},
            {"type": "msg", "from": "api", "to": "cls", "text": "clusterize(baris, n_clusters)", "kind": "sync"},
            {"type": "msg", "from": "cls", "to": "api", "text": "label klaster, profil & silhouette", "kind": "return"},
            {"type": "msg", "from": "api", "to": "rsk", "text": "hitung_risk(engagement, kuis_ditolak)", "kind": "sync"},
            {"type": "msg", "from": "rsk", "to": "api", "text": "risk_score & confidence", "kind": "return"},
            {"type": "msg", "from": "api", "to": "as", "text": "HTTP 200 AnalyzeResponse (JSON)", "kind": "return"},
            {"type": "msg", "from": "as", "to": "as", "text": "simpan hasil ke tabel hasil_analitik", "kind": "self"},
            {"type": "frag_else", "guard": "[ConnectionException / timeout / 422]"},
            {"type": "msg", "from": "api", "to": "as", "text": "galat koneksi atau status error", "kind": "return"},
            {"type": "msg", "from": "as", "to": "as", "text": "isUnavailable() -> aktifkan fallback", "kind": "self"},
            {"type": "frag_end"},
        ],
    )


# ===========================================================================
# 2. RENDERER STATE MACHINE DIAGRAM UML
# ===========================================================================

def _sm_canvas(w: float, h: float, title: str):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    # Frame tipis + judul UML di atas
    ax.add_patch(Rectangle((0.08, 0.08), w - 0.16, h - 0.16,
                           facecolor="white", edgecolor="#CBD5E1", lw=0.9, zorder=0))
    ax.text(w / 2, h - 0.30, f"State Machine Diagram \u2013 {title}",
            fontsize=9.2, fontweight="bold", color=NAVY, ha="center", va="center", zorder=8)
    ax.plot([0.22, w - 0.22], [h - 0.50, h - 0.50], color="#E2E8F0", lw=0.8, zorder=1)
    return fig, ax


def _sm_initial(ax, x: float, y: float, r: float = 0.12) -> None:
    ax.add_patch(Circle((x, y), r, facecolor="#1A202C", edgecolor="#1A202C", zorder=6))


def _sm_final(ax, x: float, y: float, r: float = 0.14) -> None:
    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#1A202C", lw=1.3, zorder=6))
    ax.add_patch(Circle((x, y), r * 0.58, facecolor="#1A202C", edgecolor="#1A202C", zorder=7))


def _sm_state(ax, x: float, y: float, w: float, h: float, name: str,
              sub: str = "", fc: str = PALE_BLUE, ec: str = BLUE) -> None:
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor=fc, edgecolor=ec, linewidth=1.2, zorder=4,
    ))
    if sub:
        ax.text(x, y + h * 0.18, name, fontsize=8.4, fontweight="bold",
                color=NAVY, ha="center", va="center", zorder=6)
        ax.plot([x - w / 2 + 0.08, x + w / 2 - 0.08], [y - 0.02, y - 0.02],
                color=ec, lw=0.65, alpha=0.55, zorder=5)
        ax.text(x, y - h * 0.24, sub, fontsize=6.9, color=SLATE,
                ha="center", va="center", zorder=6)
    else:
        ax.text(x, y, name, fontsize=8.4, fontweight="bold",
                color=NAVY, ha="center", va="center", zorder=6)


def _sm_arrow(ax, p1: tuple[float, float], p2: tuple[float, float],
              lbl: str = "", lx: float | None = None, ly: float | None = None,
              rad: float = 0.0, ha: str = "center", va: str = "center",
              color: str = NAVY) -> None:
    ax.add_patch(FancyArrowPatch(
        p1, p2, arrowstyle="-|>", mutation_scale=10,
        linewidth=1.1, color=color, connectionstyle=f"arc3,rad={rad}",
        shrinkA=2, shrinkB=2, zorder=5,
    ))
    if lbl:
        tx = (p1[0] + p2[0]) / 2 if lx is None else lx
        ty = (p1[1] + p2[1]) / 2 if ly is None else ly
        ax.text(tx, ty, lbl, fontsize=6.9, color=TEXT, ha=ha, va=va, zorder=8,
                linespacing=1.15,
                bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none", alpha=0.9))


def _sm_self(ax, x: float, y: float, side: str, lbl: str, span: float = 0.44) -> None:
    if side == "top":
        pts = [(x - 0.22, y), (x - 0.22, y + span), (x + 0.22, y + span)]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=NAVY, lw=1.05, zorder=5)
        ax.add_patch(FancyArrowPatch((x + 0.22, y + span), (x + 0.22, y),
                                     arrowstyle="-|>", mutation_scale=9, lw=1.05, color=NAVY, zorder=5))
        ax.text(x, y + span + 0.08, lbl, fontsize=6.8, color=TEXT, ha="center", va="bottom", zorder=8,
                bbox=dict(boxstyle="round,pad=0.06", facecolor="white", edgecolor="none", alpha=0.9))
    elif side == "bottom":
        pts = [(x - 0.22, y), (x - 0.22, y - span), (x + 0.22, y - span)]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=NAVY, lw=1.05, zorder=5)
        ax.add_patch(FancyArrowPatch((x + 0.22, y - span), (x + 0.22, y),
                                     arrowstyle="-|>", mutation_scale=9, lw=1.05, color=NAVY, zorder=5))
        ax.text(x, y - span - 0.08, lbl, fontsize=6.8, color=TEXT, ha="center", va="top", zorder=8,
                bbox=dict(boxstyle="round,pad=0.06", facecolor="white", edgecolor="none", alpha=0.9))


def build_all_states() -> None:
    # 1. State Machine ImportBatch
    fig, ax = _sm_canvas(9.4, 4.3, "ImportBatch (import_batches)")
    _sm_initial(ax, 0.65, 2.15)
    _sm_state(ax, 2.35, 2.15, 1.65, 0.85, "Menunggu", "status = 'menunggu'")
    _sm_state(ax, 5.15, 2.15, 1.65, 0.85, "Diproses", "status = 'diproses'", fc=AMBER_BG, ec=AMBER_EC)
    _sm_state(ax, 7.80, 2.98, 1.55, 0.78, "Berhasil", "status = 'berhasil'", fc=GREEN_BG, ec=GREEN_EC)
    _sm_state(ax, 7.80, 1.32, 1.55, 0.78, "Gagal", "status = 'gagal'", fc=RED_BG, ec=RED_EC)
    _sm_final(ax, 8.95, 2.98)
    _sm_final(ax, 8.95, 1.32)

    _sm_arrow(ax, (0.78, 2.15), (1.50, 2.15), "unggahFile()\n/ buatBatch()", lx=1.14, ly=2.55)
    _sm_arrow(ax, (3.20, 2.15), (4.30, 2.15), "mulaiImpor()\n[header wajib valid]\n/ started_at = now()", lx=3.75, ly=2.66)
    _sm_arrow(ax, (2.85, 1.70), (7.00, 1.18), "headerTidakValid()\n[kolom kurang / XLSX rusak]\n/ catatError()",
              lx=4.85, ly=0.72, rad=0.22, color=RED_EC)
    _sm_arrow(ax, (6.00, 2.38), (7.00, 2.90), "selesai()\n[baris > 0 tersimpan]\n/ finished_at = now()",
              lx=6.32, ly=3.02, rad=-0.08, color=GREEN_EC)
    _sm_arrow(ax, (6.00, 1.92), (7.00, 1.42), "gagalFatal()\n[0 baris / galat fatal]\n/ simpan pesan",
              lx=6.62, ly=1.80, rad=0.08, color=RED_EC)
    _sm_arrow(ax, (8.60, 2.98), (8.80, 2.98))
    _sm_arrow(ax, (8.60, 1.32), (8.80, 1.32))
    save_both(fig, "state-import.png", OUT_STATE)

    # 2. State Machine EwsTindakLanjut
    fig, ax = _sm_canvas(7.8, 3.6, "EwsTindakLanjut (ews_tindak_lanjut)")
    _sm_initial(ax, 0.75, 1.75)
    _sm_state(ax, 2.65, 1.75, 1.85, 0.85, "Belum", "status = 'belum'")
    _sm_state(ax, 6.05, 1.75, 2.00, 0.85, "Dihubungi", "status = 'dihubungi'", fc=GREEN_BG, ec=GREEN_EC)

    _sm_arrow(ax, (0.88, 1.75), (1.70, 1.75), "pilihMahasiswa()\n/ status bawaan", lx=1.28, ly=2.12)
    _sm_arrow(ax, (3.60, 1.98), (5.02, 1.98), "simpanTindakLanjut()\n[status == 'dihubungi']\n/ set ditindaklanjuti_at = now()",
              lx=4.31, ly=2.55, rad=-0.16, color=GREEN_EC)
    _sm_arrow(ax, (5.02, 1.52), (3.60, 1.52), "ubahStatus()\n[status == 'belum']\n/ ditindaklanjuti_at = null",
              lx=4.31, ly=0.95, rad=-0.16)
    _sm_self(ax, 6.05, 1.30, "bottom", "perbaruiCatatan()\n/ update catatan & timestamp", span=0.45)
    save_both(fig, "state-ews.png", OUT_STATE)

    # 3. State Machine StatusEwsMahasiswa (PenentuStatusEws)
    fig, ax = _sm_canvas(9.8, 4.9, "StatusEwsMahasiswa (PenentuStatusEws & EwsThreshold)")
    _sm_initial(ax, 0.65, 2.45)
    _sm_state(ax, 2.65, 2.45, 1.75, 0.88, "BelumDihitung", "kode = 'belum'")
    _sm_state(ax, 6.05, 3.70, 1.75, 0.82, "Aman", "kode = 'low'", fc=GREEN_BG, ec=GREEN_EC)
    _sm_state(ax, 6.05, 2.45, 1.75, 0.82, "Perhatian", "kode = 'medium'", fc=AMBER_BG, ec=AMBER_EC)
    _sm_state(ax, 6.05, 1.20, 1.75, 0.82, "AtRisk", "kode = 'high'", fc=RED_BG, ec=RED_EC)

    _sm_arrow(ax, (0.78, 2.45), (1.75, 2.45), "mahasiswaMasuk()\n/ belum dianalisis", lx=1.20, ly=2.84)
    _sm_arrow(ax, (3.55, 2.75), (5.15, 3.65), "evaluasiSkor()\n[risk < perhatian]", lx=4.15, ly=3.52, rad=-0.10, color=GREEN_EC)
    _sm_arrow(ax, (3.55, 2.45), (5.15, 2.45), "evaluasiSkor()\n[perhatian <= risk < at_risk]", lx=4.35, ly=2.72, color=AMBER_EC)
    _sm_arrow(ax, (3.55, 2.15), (5.15, 1.25), "evaluasiSkor()\n[risk >= at_risk]", lx=4.15, ly=1.40, rad=0.10, color=RED_EC)

    # Transisi hitung ulang di sisi kanan tanpa memotong kotak Perhatian
    _sm_arrow(ax, (6.95, 3.62), (6.95, 2.53), "ubahThreshold()\n[naik ke Perhatian]",
              lx=7.95, ly=3.10, rad=-0.32, color=AMBER_EC)
    _sm_arrow(ax, (6.95, 2.37), (6.95, 1.28), "ubahThreshold()\n[naik ke At-Risk]",
              lx=7.95, ly=1.82, rad=-0.32, color=RED_EC)
    _sm_arrow(ax, (6.95, 1.05), (6.95, 3.85), "hitungUlang()\n[ambang baru / batch baru\n-> status membaik]",
              lx=8.85, ly=2.45, rad=0.58, color=BLUE)
    save_both(fig, "state-ews-status.png", OUT_STATE)

    # 4. State Machine User (users)
    fig, ax = _sm_canvas(8.4, 3.8, "User (users)")
    _sm_initial(ax, 0.70, 1.90)
    _sm_state(ax, 3.10, 1.90, 1.90, 0.88, "Aktif", "is_active = true", fc=GREEN_BG, ec=GREEN_EC)
    _sm_state(ax, 6.55, 1.90, 1.90, 0.88, "Nonaktif", "is_active = false", fc=RED_BG, ec=RED_EC)

    _sm_arrow(ax, (0.83, 1.90), (2.12, 1.90), "store()\n/ hash(PASSWORD_BAWAAN)", lx=1.45, ly=2.34)
    _sm_arrow(ax, (4.08, 2.14), (5.58, 2.14), "toggleAktif()\n[is_active == true]\n/ is_active = false, tolakLogin()",
              lx=4.83, ly=2.72, rad=-0.16, color=RED_EC)
    _sm_arrow(ax, (5.58, 1.66), (4.08, 1.66), "toggleAktif()\n[is_active == false]\n/ is_active = true",
              lx=4.83, ly=1.08, rad=-0.16, color=GREEN_EC)
    _sm_self(ax, 3.10, 1.44, "bottom", "ubahPassword() / resetPassword()\n/ Hash::make(password_baru)", span=0.44)
    save_both(fig, "state-user.png", OUT_STATE)

    # 5. State Machine SesiAutentikasi
    fig, ax = _sm_canvas(9.0, 4.3, "SesiAutentikasi (AuthController)")
    _sm_initial(ax, 0.65, 2.35)
    _sm_state(ax, 2.20, 2.35, 1.65, 0.85, "Tamu", "belum login")
    _sm_state(ax, 5.05, 2.35, 2.05, 0.85, "Memverifikasi", "cek RateLimiter & Hash", fc=AMBER_BG, ec=AMBER_EC)
    _sm_state(ax, 7.80, 2.35, 1.80, 0.85, "Terautentikasi", "sesi & RBAC aktif", fc=GREEN_BG, ec=GREEN_EC)
    _sm_state(ax, 5.05, 0.90, 2.05, 0.78, "DiblokirSementara", "throttle 60 detik", fc=RED_BG, ec=RED_EC)

    _sm_arrow(ax, (0.78, 2.35), (1.35, 2.35), "buka /login", lx=1.06, ly=2.62)
    _sm_arrow(ax, (3.05, 2.55), (4.00, 2.55), "login(email, pass)\n[<= 5x / 60s]", lx=3.52, ly=2.88)
    _sm_arrow(ax, (4.00, 2.15), (3.05, 2.15), "gagalValidasi()\n[salah / nonaktif]\n/ RateLimiter::hit()",
              lx=3.52, ly=1.78, rad=0.14, color=RED_EC)
    _sm_arrow(ax, (6.10, 2.35), (6.88, 2.35), "[valid & aktif]\n/ regenerate()", lx=6.49, ly=2.66, color=GREEN_EC)
    _sm_arrow(ax, (7.80, 2.80), (2.20, 2.80), "logout() / sessionExpired() / session()->invalidate()",
              lx=5.00, ly=3.48, rad=0.20)
    _sm_arrow(ax, (5.05, 1.90), (5.05, 1.32), "[percobaan >= 5]\n/ tolak 60s", lx=5.72, ly=1.60, color=RED_EC)
    _sm_arrow(ax, (4.00, 0.90), (2.20, 1.90), "[setelah 60 detik]\n/ reset limiter", lx=2.55, ly=1.18, rad=-0.15)
    save_both(fig, "state-sesi.png", OUT_STATE)

    # 6. State Machine LayananAnalytics (AnalyticsService + FastAPI)
    fig, ax = _sm_canvas(8.8, 4.3, "LayananAnalytics (AnalyticsService & FastAPI)")
    _sm_initial(ax, 0.65, 2.15)
    _sm_state(ax, 2.25, 2.15, 1.65, 0.85, "Siap", "GET /health -> ok", fc=GREEN_BG, ec=GREEN_EC)
    _sm_state(ax, 5.10, 2.15, 2.05, 0.88, "MemprosesBatch", "Engagement -> K-Means -> Risk", fc=AMBER_BG, ec=AMBER_EC)
    _sm_state(ax, 7.65, 2.95, 1.75, 0.78, "HasilTersimpan", "saved in hasil_analitik", fc=PALE_BLUE, ec=BLUE)
    _sm_state(ax, 7.65, 1.30, 1.75, 0.78, "FallbackAktif", "isUnavailable() = true", fc=RED_BG, ec=RED_EC)

    _sm_arrow(ax, (0.78, 2.15), (1.40, 2.15), "ping()\n/ ok", lx=1.08, ly=2.48)
    _sm_arrow(ax, (3.10, 2.15), (4.05, 2.15), "POST /analyze\n[students > 0]", lx=3.58, ly=2.45)
    _sm_arrow(ax, (6.15, 2.40), (6.75, 2.86), "[HTTP 200 OK]\n/ simpan JSON", lx=6.32, ly=2.92, color=GREEN_EC)
    _sm_arrow(ax, (6.15, 1.90), (6.75, 1.38), "[timeout / 5xx / 422]\n/ tampilkan status", lx=6.32, ly=1.46, color=RED_EC)
    _sm_arrow(ax, (7.65, 3.36), (2.25, 2.60), "selesaiBatch() / siap permintaan berikutnya",
              lx=4.95, ly=3.58, rad=0.18, color=BLUE)
    _sm_arrow(ax, (7.65, 0.88), (2.25, 1.70), "layananPulih() / ping() == ok",
              lx=4.95, ly=0.52, rad=-0.18, color=SLATE)
    save_both(fig, "state-analytics.png", OUT_STATE)


def build_usecase() -> None:
    """Use Case Diagram EduTrack dengan garis koneksi presisi + include/extend."""
    w, h = 8.4, 5.2
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Batas sistem
    ax.add_patch(Rectangle((1.55, 0.25), 5.30, 4.70, facecolor="#FAFCFF",
                           edgecolor=FRAME_BORDER, lw=1.0, ls=(0, (4, 3)), zorder=1))
    ax.text(4.20, 4.78, "Sistem Smart Learning Analytics (EduTrack)",
            fontsize=8.8, fontweight="bold", color=NAVY, ha="center", va="center", zorder=6)

    def draw_uc_actor(x: float, y: float, name: str, note: str = "") -> None:
        ax.add_patch(Circle((x, y + 0.34), 0.11, facecolor="white", edgecolor=NAVY, lw=1.2, zorder=5))
        ax.plot([x, x], [y + 0.23, y + 0.01], color=NAVY, lw=1.2, zorder=5)
        ax.plot([x - 0.16, x + 0.16], [y + 0.16, y + 0.16], color=NAVY, lw=1.2, zorder=5)
        ax.plot([x - 0.14, x, x + 0.14], [y - 0.17, y + 0.01, y - 0.17], color=NAVY, lw=1.2, zorder=5)
        ax.text(x, y - 0.28, name, fontsize=8.0, fontweight="bold", color=NAVY, ha="center", va="top", zorder=6)
        if note:
            note_y = y - (0.58 if "\n" in name else 0.45)
            ax.text(x, note_y, note, fontsize=6.6, color=SLATE, ha="center", va="top", zorder=6)

    from matplotlib.patches import Ellipse

    L_X, R_X = 2.85, 5.55
    rx, ry = 0.96, 0.28
    ucs = {
        "uc02": (L_X, 4.18, "Kelola Akun\n(UC-02)"),
        "uc03": (L_X, 3.44, "Atur Penugasan &\nAkses (UC-03)"),
        "uc04": (L_X, 2.70, "Impor & Validasi\nLog (UC-04)"),
        "uc05": (L_X, 1.96, "Lihat Riwayat\nImport (UC-05)"),
        "uc01": (L_X, 1.22, "Autentikasi\n(UC-01)"),
        "uc10": (L_X, 0.56, "Ubah Password\n(UC-10)"),
        "uc06": (R_X, 4.18, "Dashboard &\nStatistik (UC-06)"),
        "uc07": (R_X, 3.30, "Lihat EWS &\nInsight (UC-07)"),
        "uc08": (R_X, 2.42, "Tindak Lanjut\nEWS (UC-08)"),
        "uc09": (R_X, 1.54, "Ekspor Laporan\nEWS (UC-09)"),
        "uc11": (R_X, 0.66, "Hitung Engagement,\nKlaster & Risiko (UC-11)"),
    }

    for cx, cy, txt in ucs.values():
        ax.add_patch(Ellipse((cx, cy), rx * 2, ry * 2, facecolor=PALE_BLUE,
                             edgecolor=BLUE, lw=1.1, zorder=4))
        ax.text(cx, cy, txt, fontsize=7.1, fontweight="bold", color=NAVY,
                ha="center", va="center", zorder=6, linespacing=1.1)

    actors = {
        "admin": (0.72, 3.40, "Admin", ""),
        "pengguna": (0.72, 1.05, "Pengguna", "(Admin/Dosen/Kaprodi)"),
        "dosen": (7.68, 3.70, "Dosen", ""),
        "kaprodi": (7.68, 2.25, "Kaprodi", ""),
        "analytics": (7.68, 0.72, "Layanan\nAnalytics", "(sistem eksternal)"),
    }
    for ax_x, ax_y, nm, nt in actors.values():
        draw_uc_actor(ax_x, ax_y, nm, nt)

    def connect_actor(actor_key: str, uc_key: str) -> None:
        ax0, ay0 = actors[actor_key][0], actors[actor_key][1] + 0.06
        cx, cy = ucs[uc_key][0], ucs[uc_key][1]
        dx, dy = cx - ax0, cy - ay0
        # Titik potong pada elips (cx, cy) berjari-jari (rx, ry)
        t_el = 1.0 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5
        ex, ey = cx - dx * t_el, cy - dy * t_el
        # Geser sedikit dari pusat stick figure ke arah target
        dist = (dx ** 2 + dy ** 2) ** 0.5
        sx, sy = ax0 + dx / dist * 0.24, ay0 + dy / dist * 0.24
        ax.plot([sx, ex], [sy, ey], color="#4A6FA5", lw=1.0, zorder=2)

    for uk in ("uc02", "uc03", "uc04", "uc05"):
        connect_actor("admin", uk)
    for uk in ("uc01", "uc10"):
        connect_actor("pengguna", uk)
    for uk in ("uc06", "uc07", "uc08", "uc09"):
        connect_actor("dosen", uk)
    for uk in ("uc06", "uc07", "uc09"):
        connect_actor("kaprodi", uk)
    connect_actor("analytics", "uc11")

    # Relasi <<include>> dan <<extend>>
    def rel_uc(u1: str, u2: str, stereo: str, lx: float, ly: float, rad: float = 0.0) -> None:
        x1, y1 = ucs[u1][0], ucs[u1][1]
        x2, y2 = ucs[u2][0], ucs[u2][1]
        dx, dy = x2 - x1, y2 - y1
        t1 = 1.0 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5
        t2 = 1.0 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5
        p1 = (x1 + dx * t1, y1 + dy * t1)
        p2 = (x2 - dx * t2, y2 - dy * t2)
        ax.add_patch(FancyArrowPatch(
            p1, p2, arrowstyle="->", mutation_scale=9, lw=0.95,
            linestyle=(0, (3.5, 2.5)), color=SLATE, connectionstyle=f"arc3,rad={rad}", zorder=3,
        ))
        ax.text(lx, ly, stereo, fontsize=6.4, style="italic", color=SLATE,
                ha="center", va="center", zorder=7,
                bbox=dict(boxstyle="square,pad=0.04", facecolor="white", edgecolor="none", alpha=0.88))

    rel_uc("uc10", "uc01", "<<include>>", L_X + 0.58, 0.89)
    rel_uc("uc04", "uc11", "<<include>>", 4.18, 1.72)
    rel_uc("uc08", "uc07", "<<extend>>", R_X + 0.48, 2.86)
    rel_uc("uc09", "uc07", "<<extend>>", 4.10, 2.42, rad=-0.46)

    p1 = OUT_TEMP / "usecase.png"
    p2 = ROOT / "docs" / "diagrams" / "usecase.png"
    fig.savefig(p1, dpi=300, bbox_inches="tight", pad_inches=0.10)
    plt.close(fig)
    shutil.copy2(p1, p2)
    print(f"OK: usecase.png -> {p1} & {p2}")


if __name__ == "__main__":
    build_all_sequences()
    build_all_states()
    build_usecase()
    print("Semua diagram Sequence, State Machine, dan Use Case selesai dibuat.")
