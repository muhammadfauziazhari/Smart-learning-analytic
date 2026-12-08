import docx
from docx.oxml.ns import qn
d = docx.Document(r'C:\laragon\www\smart-learning-analytic\temp\format-skppl-2026.docx')
for i, p in enumerate(d.paragraphs):
    t = p.text.strip()
    if t:
        pPr = p._p.pPr
        num = None
        if pPr is not None and pPr.numPr is not None:
            num = (pPr.numPr.numId.val if pPr.numPr.numId is not None else None,
                   pPr.numPr.ilvl.val if pPr.numPr.ilvl is not None else None)
        print(i, repr(t[:80]), '| style=', p.style.name, '| num=', num,
              '| align=', p.alignment, '| bold=', p.runs[0].bold if p.runs else None,
              '| size=', p.runs[0].font.size.pt if p.runs and p.runs[0].font.size else None,
              '| font=', p.runs[0].font.name if p.runs else None)
