import re
from pathlib import Path
p = Path("temp/buat-diagram-skppl5.py")
s = p.read_text(encoding="utf-8")
repl = {
 "def usecase_diagram():\n    H = 3.9\n    fig, ax = canvas(H)": "def usecase_diagram():\n    H = 3.68\n    fig, ax = canvas(H, 0.30)",
 "def architecture():\n    H = 2.15\n    fig, ax = canvas(H)": "def architecture():\n    H = 1.90\n    fig, ax = canvas(H, 0.22)",
 "def business_flow():\n    H = 1.42\n    fig, ax = canvas(H)": "def business_flow():\n    H = 1.22\n    fig, ax = canvas(H, 0.18)",
 "def class_domain():\n    H = 4.30\n    fig, ax = canvas(H)": "def class_domain():\n    H = 4.25\n    fig, ax = canvas(H, 0.38)",
 "def class_import():\n    H = 3.55\n    fig, ax = canvas(H)": "def class_import():\n    H = 3.50\n    fig, ax = canvas(H, 0.25)",
 "def state_import():\n    H = 2.05\n    fig, ax = canvas(H)": "def state_import():\n    H = 1.88\n    fig, ax = canvas(H, 0.34)",
 "def state_ews():\n    H = 1.95\n    fig, ax = canvas(H)": "def state_ews():\n    H = 1.72\n    fig, ax = canvas(H, 0.30)",
 "def erd_academic():\n    H = 3.90\n    fig, ax = canvas(H)": "def erd_academic():\n    H = 3.80\n    fig, ax = canvas(H, 0.14)",
 "def erd_access():\n    H = 3.60\n    fig, ax = canvas(H)": "def erd_access():\n    H = 3.60\n    fig, ax = canvas(H, 0.74)",
 "def erd_analytics():\n    H = 3.85\n    fig, ax = canvas(H)": "def erd_analytics():\n    H = 3.80\n    fig, ax = canvas(H, 0.34)",
}
for a,b in repl.items():
    assert a in s, a
    s = s.replace(a,b)
# perbaiki relasi prodi -> mata_kuliah yang menggantung
old = '    orth(ax, [(prodi["r"], 2.38), (mk["l"], 2.52)], head=False)\n    card(ax, 2.66, 2.46, "1"); card(ax, 3.04, 2.54, "N")'
new = '    orth(ax, [(prodi["r"], 2.55), (3.38, mk["b"])], head=False)\n    card(ax, 2.68, 2.66, "1"); card(ax, 3.30, 2.83, "N")'
assert old in s
s = s.replace(old,new)
p.write_text(s, encoding="utf-8")
print("patched")
