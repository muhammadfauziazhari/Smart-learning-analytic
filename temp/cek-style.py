import docx
from docx.oxml.ns import qn
p=r'C:\laragon\www\smart-learning-analytic\temp\format-skppl-2026.docx'
d=docx.Document(p)
for name in ['Heading 1','Heading 2','Heading 3','Heading 4','Body text|1','Body text|4','Body text|5','Normal','Caption']:
    try:
        s=d.styles[name]
    except KeyError:
        print('MISSING', name); continue
    sp=s.element
    ppr=sp.find(qn('w:pPr'))
    num=None
    if ppr is not None:
        n=ppr.find(qn('w:numPr'))
        if n is not None:
            num=(n.find(qn('w:numId')).get(qn('w:val')) if n.find(qn('w:numId')) is not None else None,
                 n.find(qn('w:ilvl')).get(qn('w:val')) if n.find(qn('w:ilvl')) is not None else None)
    fonts=[]
    for rf in sp.findall('.//'+qn('w:rFonts')):
        fonts.append({k.split('}')[-1]:v for k,v in rf.attrib.items()})
    print(name, '| num=',num,'| fonts=',fonts[:2], '| basedOn=', s.base_style.name if s.base_style else None)
print('--- numbering refs in styles')
import re
xml=sp.part.package.part_related_by  # noop
