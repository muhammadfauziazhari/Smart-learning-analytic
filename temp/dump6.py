import zipfile, re
z=zipfile.ZipFile(r'temp/format-skppl-2026.docx')
xml=z.read('word/styles.xml').decode('utf-8')
for sid in ['Bodytext10','Bodytext5','Bodytext50','Bodytext40','Bodytext2','Bodytext20']:
    m=re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>'%sid, xml, re.S)
    print('====',sid,'====')
    print(m.group(0)[:700] if m else 'NOT FOUND')
