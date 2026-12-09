import docx
from docx.oxml.ns import qn
d = docx.Document(r'C:\laragon\www\smart-learning-analytic\temp\format-skppl-2026.docx')
body = d.element.body
for i, p in enumerate(d.paragraphs):
    t = p.text.strip()
    pPr = p._p.pPr
    brs = p._p.findall('.//' + qn('w:br'))
    brtypes = [b.get(qn('w:type')) for b in brs]
    fld = 'FLD' if p._p.findall('.//' + qn('w:fldChar')) or p._p.findall('.//' + qn('w:instrText')) else ''
    print(f'{i:03d}|{p.style.name}|{repr(t[:60])}|breaks={brtypes}|{fld}')
