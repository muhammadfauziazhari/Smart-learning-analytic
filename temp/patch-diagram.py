from pathlib import Path
p=Path('temp/buat-diagram-skppl2.py')
s=p.read_text(encoding='utf-8')

# use case border & title
s=s.replace('label(ax, W / 2, H - 0.25, "Use Case Diagram EduTrack", 13, "bold", NAVY)',
            'label(ax, W / 2, H - 0.18, "Use Case Diagram EduTrack", 13, "bold", NAVY)')
s=s.replace('ax.add_patch(Rectangle((2.55, 0.75), 8.15, 7.55, fill=False, ec=BORDER, lw=1.0,',
            'ax.add_patch(Rectangle((2.55, 0.75), 8.15, 7.92, fill=False, ec=BORDER, lw=1.0,')
s=s.replace('label(ax, 2.78, 8.10, "Batas sistem", 7.6, color=GRAY, ha="left", style="italic")',
            'label(ax, 2.78, 8.48, "Batas sistem", 7.6, color=GRAY, ha="left", style="italic")')
s=s.replace('    # include analitik, dirutekan di luar elips\n    polyline(ax, [(10.15, 7.95), (10.75, 7.95), (10.75, 1.70), (10.13, 1.70)],\n             color=AMBER, ls=(0, (3, 2)))\n    arrow(ax, 10.40, 1.70, 10.13, 1.70, color=AMBER, lw=1.0, mutation=8)\n    label(ax, 10.90, 4.80, "«include»", 7.2, color=AMBER, rotation=90)\n\n', '')

# class domain relations
s=s.replace('relation(ax, (mk["r"], 7.10), (user["l"], 7.10), "M", "N", dashed=True, text="kelas_dosen / dosen_mata_kuliah", ty=0.16)',
            'relation(ax, (mk["r"], 7.10), (user["l"], 7.10), "M", "N", dashed=True, text="akses M:N", ty=0.14)')
s=s.replace('    relation(ax, (prodi["l"] + 1.5, prodi["b"]), (kelas["l"], kelas["t"] - 0.4), "1", "N", text="prodi", tx=-0.1, ty=0.10)\n', '')
s=s.replace('relation(ax, (kelas["r"], 3.85), (ews["l"], 3.85), "1", "N", dashed=True, text="nim + kode_mk", ty=0.16)',
            'relation(ax, (kelas["r"], 3.85), (ews["l"], 3.85), "1", "N", dashed=True, text="nim +\\nkode_mk", ty=0.18)')

# class import label
s=s.replace('label(ax, 8.95, 7.38, "mengirim agregat", 6.6, color=AMBER, ha="right")',
            'label(ax, 8.92, 6.18, "mengirim agregat", 6.3, color=AMBER, ha="right")')

# erd academic endpoint
s=s.replace('relation(ax, (prodi["r"], 6.55), (kelas["l"], 6.65), "1", "N", text="prodi", ty=0.14)',
            'relation(ax, (prodi["r"], 6.55), (kelas["l"], 6.05), "1", "N", text="prodi", tx=-0.15, ty=0.10)')

# erd access route
s=s.replace('polyline(ax, [(user["l"] + 1.9, user["b"]), (user["l"] + 1.9, 5.70), (10.45, 5.70), (10.45, dmk["t"])],\n             color=BLUE, ls=(0, (4, 3)))\n    label(ax, 0.30 + 1.9, 5.85, "1", 7.2, "bold", BLUE)\n    label(ax, 10.45, 5.22, "N", 7.2, "bold", BLUE)\n    label(ax, 7.80, 5.84, "user_id (logis)", 6.8, color=GRAY, style="italic")',
            'polyline(ax, [(user["l"] + 2.15, user["b"]), (user["l"] + 2.15, 6.40), (10.45, 6.40), (10.45, dmk["t"])],\n             color=BLUE, ls=(0, (4, 3)))\n    label(ax, 0.30 + 2.15, 6.55, "1", 7.2, "bold", BLUE)\n    label(ax, 10.45, 5.22, "N", 7.2, "bold", BLUE)\n    label(ax, 8.30, 6.54, "user_id (logis)", 6.8, color=GRAY, style="italic")')
s=s.replace('relation(ax, (user["l"] + 1.5, user["b"]), (ews["l"] + 1.5, ews["t"]), "1", "N", text="dosen", tx=0.20)',
            'relation(ax, (user["l"] + 1.5, user["b"]), (ews["l"] + 1.5, ews["t"]), "1", "N")')
s=s.replace('label(ax, 6.2, 3.50,', 'label(ax, 6.2, 2.55,')

# erd analytics spacing & labels
s=s.replace('W, H = 13.2, 7.4', 'W, H = 13.2, 7.9')
s=s.replace('label(ax, W / 2, H - 0.20, "ERD impor log, hasil analitik, dan tindak lanjut", 12, "bold", NAVY)',
            'label(ax, W / 2, H - 0.18, "ERD impor log, hasil analitik, dan tindak lanjut", 12, "bold", NAVY)')
s=s.replace('relation(ax, (batch["r"], 3.95), (hasil["l"], 4.10), "1", "N", dashed=True, text="batch_id (logis)", tx=-0.15, ty=0.15)',
            'relation(ax, (batch["r"], 3.95), (hasil["l"], 4.10), "1", "N", dashed=True, text="batch_id\\n(logis)", tx=-0.30, ty=0.22)')
s=s.replace('relation(ax, (log["r"] - 0.9, log["b"]), (hasil["l"] + 2.2, hasil["t"]), "1", "N", dashed=True, text="nim + kode_mk", tx=0.30, ty=0.15)',
            'relation(ax, (log["r"] - 0.9, log["b"]), (hasil["l"] + 2.2, hasil["t"]), "1", "N", dashed=True, text="nim +\\nkode_mk", tx=0.42, ty=0.28)')
s=s.replace('relation(ax, (hasil["r"], 5.60), (ews["l"], 5.60), "1", "N", dashed=True, text="nim + kode_mk", tx=0.05, ty=0.16)',
            'relation(ax, (hasil["r"], 4.80), (ews["l"], 4.80), "1", "N", dashed=True, text="nim +\\nkode_mk", tx=0.18, ty=0.30)')

# state import remove bad dashed arrows
s=s.replace('    arrow(ax, 8.35, 3.08, 8.35, 2.02, color=GRAY, lw=1.0, ls=(0, (3, 2)), style="-|>", mutation=8)\n    label(ax, 8.55, 2.55, "unggah ulang\\n(batch baru)", 6.6, color=GRAY, ha="left")\n    arrow(ax, 8.35, 1.05, 8.35, 1.95, color=GRAY, lw=1.0, ls=(0, (3, 2)), style="-", mutation=8)\n    arrow(ax, 8.33, 2.02, 3.00, 2.05, color=GRAY, lw=0.9, ls=(0, (3, 2)), style="-|>", mutation=7, rad=0.18)\n', '')

p.write_text(s, encoding='utf-8')
print('patched')
