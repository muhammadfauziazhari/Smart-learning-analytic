import zipfile, re
p=r'temp/format-skppl-2026.docx'
z=zipfile.ZipFile(p)
xml=z.read('word/styles.xml').decode('utf-8')
for sid in ['Heading1','Heading2','Heading3','Heading4','Bodytext1','Bodytext4','Bodytext5','Normal','Caption']:
    m=re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>'%sid, xml, re.S)
    print('====',sid,'====')
    print(m.group(0)[:1200] if m else 'NOT FOUND')
num=z.read('word/numbering.xml').decode('utf-8')
print('numbering length',len(num))
print(num[:3000])
