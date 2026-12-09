# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path(r"C:\laragon\www\smart-learning-analytic\temp\pymupdf")))
import fitz

ROOT = Path(r"C:\laragon\www\smart-learning-analytic")
pdf = ROOT / "docs" / "SKPPL-EduTrack.pdf"
out = ROOT / "temp" / "skppl-pages"
out.mkdir(exist_ok=True)
doc = fitz.open(pdf)
print("pages:", doc.page_count)
for i, page in enumerate(doc, 1):
    pix = page.get_pixmap(dpi=90)
    pix.save(out / f"p{i:02d}.png")
    text = page.get_text("text").strip().replace("\n", " ")
    print(f"--- p{i:02d}: {text[:180]}")
