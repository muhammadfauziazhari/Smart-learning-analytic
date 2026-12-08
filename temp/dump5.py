import zipfile, re
z=zipfile.ZipFile(r'temp/format-skppl-2026.docx')
for n in z.namelist():
    if n.startswith('word/footer'):
        print('====',n)
        x=z.read(n).decode('utf-8')
        print(re.sub(r'<[^>]+>', '|', x)[:600])
        for m in re.finditer(r'<w:instrText[^>]*>(.*?)</w:instrText>', x):
            print('INSTR:', m.group(1))
