import docx
from docx.oxml.ns import qn
d=docx.Document(r'temp/format-skppl-2026.docx')
body=d.element.body
for i,ch in enumerate(body):
    tag=ch.tag.split('}')[-1]
    if tag=='p':
        txt=''.join(n.text or '' for n in ch.findall('.//'+qn('w:t')))
        brs=[b.get(qn('w:type')) for b in ch.findall('.//'+qn('w:br'))]
        print(i,'P',repr(txt[:50]),'br=',brs)
    elif tag=='sdt':
        txt=''.join(n.text or '' for n in ch.findall('.//'+qn('w:t')))
        instr=[n.text for n in ch.findall('.//'+qn('w:instrText'))]
        print(i,'SDT',repr(txt[:80]),'instr=',instr[:2],'children=',len(ch.findall('.//'+qn('w:p'))))
    else:
        print(i,tag)
