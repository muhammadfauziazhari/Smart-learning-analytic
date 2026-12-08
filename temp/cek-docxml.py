import zipfile, re
z=zipfile.ZipFile(r'temp/format-skppl-2026.docx')
doc=z.read('word/document.xml').decode('utf-8')
print('TOC field:', 'TOC \\' in doc or 'TOC ' in doc)
for m in re.finditer(r'<w:instrText[^>]*>(.*?)</w:instrText>', doc):
    print('INSTR:', m.group(1))
print('sectPr count', doc.count('<w:sectPr'))
print(doc[doc.find('<w:sectPr'):doc.find('<w:sectPr')+1200])
names=[n for n in z.namelist() if n.startswith('word/footer')]
print(names)
for n in names:
    print('----',n)
    print(z.read(n).decode('utf-8')[:3000])
