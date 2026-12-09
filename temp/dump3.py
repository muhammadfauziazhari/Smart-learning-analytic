import docx
from docx.oxml.ns import qn
d=docx.Document(r'temp/format-skppl-2026.docx')
body=d.element.body
for i,ch in enumerate(body):
    if i < 40: continue
    tag=ch.tag.split('}')[-1]
    if tag=='p':
        txt=''.join(n.text or '' for n in ch.findall('.//'+qn('w:t')))
        brs=[b.get(qn('w:type')) for b in ch.findall('.//'+qn('w:br'))]
        pg = ch.findall('.//'+qn('w:lastRenderedPageBreak'))
        print(i,'P',repr(txt[:70]),'br=',brs,'pb=',len(pg))
    elif tag=='sdt':
        txt=''.join(n.text or '' for n in ch.findall('.//'+qn('w:t')))
        instr=[n.text for n in ch.findall('.//'+qn('w:instrText'))]
        print(i,'SDT',repr(txt[:80]),'instr=',instr[:1])
    else:
        print(i,tag)
print('--- sectPr ---')
sect=body.find(qn('w:sectPr'))
from lxml import etree
print(etree.tostring(sect, pretty_print=True).decode()[:2000])
print('--- styles present ---')
for s in d.styles:
    print(repr(s.name), s.type)
