from pathlib import Path
p=Path('temp/buat-diagram-skppl.py')
s=p.read_text(encoding='utf-8')
s=s.replace('arrow(ax, (2.10, 3.20), (2.10, 4.52), color=BLUE', 'arrow(ax, 2.10, 3.20, 2.10, 4.52, color=BLUE')
s=s.replace('arrow(ax, (8.33, 5.35), (4.88, 7.00), color=AMBER', 'arrow(ax, 8.33, 5.35, 4.88, 7.00, color=AMBER')
s=s.replace('arrow(ax, (8.33, 2.15), (6.40, 4.33), color=AMBER', 'arrow(ax, 8.33, 2.15, 6.40, 4.33, color=AMBER')
p.write_text(s, encoding='utf-8')
