import docx
from pathlib import Path
p = Path(r'C:\laragon\www\smart-learning-analytic\temp\format-skppl-2026.docx')
d = docx.Document(str(p))
print('sections:', len(d.sections))
print('paragraphs:', len(d.paragraphs))
print('tables:', len(d.tables))
print('inline_shapes:', len(d.inline_shapes))
for i, s in enumerate(d.sections):
    print(f'-- section {i}: page {s.page_width.cm:.1f}x{s.page_height.cm:.1f} margins L{s.left_margin.cm:.1f} R{s.right_margin.cm:.1f} T{s.top_margin.cm:.1f} B{s.bottom_margin.cm:.1f}')
    print('  header:', repr(' | '.join(x.text for x in s.header.paragraphs)))
    print('  footer:', repr(' | '.join(x.text for x in s.footer.paragraphs)))
print('\n=== PARAGRAPHS ===')
for i, para in enumerate(d.paragraphs):
    t = para.text.strip()
    if not t:
        continue
    print(f'{i:03d} [{para.style.name}] {t}')
print('\n=== TABLES ===')
for ti, table in enumerate(d.tables):
    print(f'\n--- TABLE {ti} {len(table.rows)}x{len(table.columns)} style={table.style.name if table.style else None}')
    for ri, row in enumerate(table.rows):
        cells = []
        for cell in row.cells:
            cells.append(' / '.join(p.text.strip() for p in cell.paragraphs if p.text.strip()))
        print(f'{ri:02d}: ' + ' | '.join(cells))
