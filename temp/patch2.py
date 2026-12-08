from pathlib import Path
p=Path('temp/buat-diagram-skppl2.py')
s=p.read_text(encoding='utf-8')
s=s.replace('label(ax, 8.92, 6.18, "mengirim agregat", 6.3, color=AMBER, ha="right")',
            'label(ax, 8.68, 6.55, "mengirim\\nagregat", 6.2, color=AMBER, ha="center")')
s=s.replace('polyline(ax, [(user["l"] + 2.15, user["b"]), (user["l"] + 2.15, 6.40), (10.45, 6.40), (10.45, dmk["t"])],\n             color=BLUE, ls=(0, (4, 3)))',
            'polyline(ax, [(user["l"] + 2.15, user["b"]), (user["l"] + 2.15, 6.40), (10.45, 6.40), (10.45, dmk["t"])],\n             color=BLUE, ls="-")')
s=s.replace('label(ax, 8.30, 6.54, "user_id (logis)", 6.8, color=GRAY, style="italic")',
            'label(ax, 8.30, 6.54, "user_id (FK)", 6.8, color=GRAY, style="italic")')
s=s.replace('relation(ax, (log["r"] - 0.9, log["b"]), (hasil["l"] + 2.2, hasil["t"]), "1", "N", dashed=True, text="nim +\\nkode_mk", tx=0.42, ty=0.28)',
            'relation(ax, (log["r"] - 0.9, log["b"]), (hasil["l"] + 2.2, hasil["t"]), "1", "N", dashed=True)')
s=s.replace('relation(ax, (hasil["r"], 4.80), (ews["l"], 4.80), "1", "N", dashed=True, text="nim +\\nkode_mk", tx=0.18, ty=0.30)',
            'relation(ax, (hasil["r"], 4.80), (ews["l"], 4.80), "1", "N", dashed=True)')
s=s.replace('"hasil_analitik menyimpan satu baris per mahasiswa per mata kuliah per periode. batch_id menunjuk batch sumber,\\ntetapi bukan foreign key fisik."',
            '"Garis putus-putus menunjukkan relasi logis tanpa foreign key fisik. batch_id menunjuk batch sumber;\\nnim dan kode_mata_kuliah menghubungkan hasil ke mahasiswa dan mata kuliah."')
p.write_text(s, encoding='utf-8')
print('ok')
