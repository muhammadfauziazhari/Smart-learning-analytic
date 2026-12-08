# -*- coding: utf-8 -*-
from pathlib import Path

src = Path("temp/buat-diagram-skppl2.py")
dst = Path("temp/buat-diagram-skppl4.py")
s = src.read_text(encoding="utf-8")
s = s.replace('BORDER = "#8EA9C9"\n', 'BORDER = "#8EA9C9"\nFS = 1.6\n')
s = s.replace("fontsize=size, fontweight=weight", "fontsize=size * FS, fontweight=weight")
dst.write_text(s, encoding="utf-8")
print("ditulis", dst)
