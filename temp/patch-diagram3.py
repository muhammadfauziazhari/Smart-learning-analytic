# -*- coding: utf-8 -*-
"""Membesarkan ukuran font diagram agar terbaca saat disisipkan 15 cm."""
from pathlib import Path

src = Path("temp/buat-diagram-skppl2.py")
dst = Path("temp/buat-diagram-skppl3.py")
s = src.read_text(encoding="utf-8")

# global scale
s = s.replace('BORDER = "#8EA9C9"\n', 'BORDER = "#8EA9C9"\nFS = 1.9\n')
# label memakai skala
s = s.replace("fontsize=size, fontweight=weight", "fontsize=size * FS, fontweight=weight")

per_func = {
    "usecase_diagram": ("W, H = 13.6, 9.2", 2.0),
    "architecture": ("W, H = 10.4, 4.2", 2.0),
    "business_flow": ("W, H = 13.2, 3.0", 2.0),
    "class_domain": ("W, H = 12.0, 9.0", 2.0),
    "class_import": ("W, H = 11.5, 8.0", 2.0),
    "state_import": ("W, H = 10.6, 4.6", 1.8),
    "state_ews": ("W, H = 10.6, 4.4", 1.9),
    "erd_academic": ("W, H = 9.8, 8.9", 2.1),
    "erd_access": ("W, H = 12.4, 9.0", 2.0),
    "erd_analytics": ("W, H = 13.2, 7.9", 2.0),
}
for fn, (anchor, scale) in per_func.items():
    old = f"def {fn}():\n    {anchor}"
    new = f"def {fn}():\n    global FS\n    FS = {scale}\n    {anchor}"
    if old not in s:
        raise SystemExit(f"anchor not found: {fn}")
    s = s.replace(old, new)

# label hitung dibuat tiga baris agar tidak melebar
s = s.replace('"Hitung Engagement,\\nKlaster, dan Risiko (UC-11)"',
              '"Hitung Engagement,\\nKlaster, dan\\nRisiko (UC-11)"')
# kotak state import sedikit dilebarkan
s = s.replace("box(ax, x, y, 2.0, 0.95, fc=fc, ec=BLUE, lw=1.2, r=0.20)",
              "box(ax, x, y, 2.15, 0.95, fc=fc, ec=BLUE, lw=1.2, r=0.20)")
s = s.replace("label(ax, x + 1.0, y + 0.57, name", "label(ax, x + 1.075, y + 0.57, name")
s = s.replace("label(ax, x + 1.0, y + 0.27, sub", "label(ax, x + 1.075, y + 0.27, sub")

dst.write_text(s, encoding="utf-8")
print("ditulis", dst)
