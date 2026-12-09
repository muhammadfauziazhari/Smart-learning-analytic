from pathlib import Path
p = Path("temp/buat-diagram-skppl5.py")
s = p.read_text(encoding="utf-8")
s = s.replace('H = 3.80\n    fig, ax = canvas(H, 0.14)', 'H = 3.80\n    fig, ax = canvas(H, 0.03)')
s = s.replace('H = 3.60\n    fig, ax = canvas(H, 0.74)', 'H = 3.60\n    fig, ax = canvas(H, 0.50)')
p.write_text(s, encoding="utf-8")
print("ok")
