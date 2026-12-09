import docx
d = docx.Document(r'docs/laporan-sprint2-edutrack.docx')
print('tabel', len(d.tables), 'paragraf', len(d.paragraphs))
for i, t in enumerate(d.tables, 1):
    print(i, f'{len(t.rows)}x{len(t.columns)}', '|', t.rows[0].cells[0].text)
teks = '\n'.join(p.text for p in d.paragraphs)
for s in ['Subbab 4.2 laporan tugas akhir', '1366×768', 'k=2', 'Menguji Firefox', 'Uji browser']:
    print(s, '->', s in teks or any(s in c.text for t in d.tables for r in t.rows for c in r.cells))
