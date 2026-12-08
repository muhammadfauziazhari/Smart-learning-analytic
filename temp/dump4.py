import zipfile, re
z=zipfile.ZipFile(r'temp/format-skppl-2026.docx')
xml=z.read('word/styles.xml').decode('utf-8')
for sid in ['Bodytext1','Bodytext4','Normal','Heading1','Heading2','Heading3','Heading4','ListParagraph']:
    m=re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>'%sid, xml, re.S)
    print('====',sid,'====')
    print(m.group(0)[:900] if m else 'NOT FOUND')
num=z.read('word/numbering.xml').decode('utf-8')
# find abstractNum referenced by numId 10
m=re.search(r'<w:num w:numId="10"[^>]*>.*?</w:num>', num, re.S)
print('NUM10:', m.group(0) if m else 'none')
aid=re.search(r'abstractNumId w:val="(\d+)"', m.group(0)).group(1)
am=re.search(r'<w:abstractNum w:abstractNumId="%s".*?</w:abstractNum>'%aid, num, re.S)
print('ABSTRACT', aid)
print(am.group(0)[:3000] if am else 'none')
doc=z.read('word/document.xml').decode('utf-8')
sect=re.search(r'<w:sectPr.*?</w:sectPr>', doc, re.S).group(0)
for tag in ['pgSz','pgMar']:
    mm=re.search(r'<w:%s[^/]*/>'%tag, sect)
    print(tag, mm.group(0) if mm else '?')
