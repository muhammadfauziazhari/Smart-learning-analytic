import docx, re
from docx.oxml.ns import qn
p = r"docs/SKPPL-EduTrack.docx"
d = docx.Document(p)
texts = [x.text for x in d.paragraphs]
print("paragraf:", len(d.paragraphs))
print("tabel:", len(d.tables))
print("gambar inline:", len(d.inline_shapes))
print("section:", len(d.sections))
for s in d.sections:
    print("  page(cm):", round(s.page_width.cm,2), "x", round(s.page_height.cm,2),
          "margins:", round(s.left_margin.cm,2), round(s.right_margin.cm,2))
joined = "\n".join(texts)
for bad in ["akan diperbarui", "<Nama Perangkat Lunak>", "<NIM & Nama Anggota>"]:
    print("mengandung", repr(bad), ":", bad in joined)
caps = [t for t in texts if re.match(r"^Tabel \d+\.\d+\.", t.strip())]
from collections import Counter
dups = {k:v for k,v in Counter(caps).items() if v>1}
print("caption tabel:", len(caps), "duplikat:", dups)
figs = [t for t in texts if re.match(r"^Gambar \d+\.\d+\.", t.strip())]
print("caption gambar:", len(figs))
print("updateFields:", d.settings.element.find(qn("w:updateFields")) is not None)
xml = d.element.body.xml
print("TOC field:", "TOC \\\\o" in xml or "TOC \\o" in xml)
