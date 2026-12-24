<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <title>Laporan EWS - EduTrack</title>
    <style>
        @page { margin: 28px 28px 36px 28px; }
        body { font-family: DejaVu Sans, sans-serif; font-size: 11px; color: #1f2937; margin: 0; }
        .header { border-bottom: 2px solid #0B1B3D; padding-bottom: 12px; margin-bottom: 14px; }
        .brand { font-size: 20px; font-weight: 700; color: #0B1B3D; margin: 0; }
        .brand span { color: #EBA83A; }
        .subtitle { font-size: 12px; color: #475569; margin-top: 2px; }
        .meta { width: 100%; margin-bottom: 14px; }
        .meta td { padding: 3px 0; vertical-align: top; font-size: 10px; color: #475569; }
        .meta .label { width: 120px; color: #64748b; }
        .meta .value { font-weight: 600; color: #0B1B3D; }
        .cards { width: 100%; border-collapse: separate; border-spacing: 8px 0; margin: 0 -8px 14px -8px; }
        .card { border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px; background: #fff; }
        .card-label { font-size: 9px; text-transform: uppercase; letter-spacing: 0.5px; color: #64748b; }
        .card-value { font-size: 20px; font-weight: 700; margin-top: 4px; }
        .rose { color: #e11d48; } .amber { color: #d97706; } .emerald { color: #059669; } .slate { color: #334155; }
        table.data { width: 100%; border-collapse: collapse; }
        table.data th { background: #0B1B3D; color: #fff; font-size: 9px; text-transform: uppercase; letter-spacing: 0.4px; padding: 8px 6px; text-align: left; }
        table.data td { padding: 7px 6px; border-bottom: 1px solid #e2e8f0; font-size: 10px; vertical-align: top; }
        table.data tr:nth-child(even) td { background: #f8fafc; }
        .text-right { text-align: right; }
        .text-center { text-align: center; }
        .badge { display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 9px; font-weight: 700; border: 1px solid #e2e8f0; }
        .b-high { background: #fff1f2; color: #be123c; border-color: #fecdd3; }
        .b-medium { background: #fffbeb; color: #b45309; border-color: #fde68a; }
        .b-low { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
        .b-belum { background: #f1f5f9; color: #475569; border-color: #cbd5e1; }
        .b-dihubungi { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
        .b-belum-tl { background: #f1f5f9; color: #475569; border-color: #cbd5e1; }
        .footer { margin-top: 14px; font-size: 9px; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 8px; }
        .note { margin-top: 10px; padding: 8px 10px; background: #fffbeb; border: 1px solid #fde68a; color: #92400e; font-size: 9px; border-radius: 6px; }
    </style>
</head>
<body>
    <div class="header">
        <p class="brand">Edu<span>Track</span></p>
        <div class="subtitle">Laporan Early Warning System (EWS) — Dosen</div>
    </div>

    <table class="meta">
        <tr>
            <td class="label">Dosen</td>
            <td class="value">{{ $dosen->nama ?? '-' }}</td>
            <td class="label">Tanggal cetak</td>
            <td class="value">{{ $tanggalCetak }}</td>
        </tr>
        <tr>
            <td class="label">Filter status</td>
            <td class="value">{{ $filterLabel }}</td>
            <td class="label">Total ditampilkan</td>
            <td class="value">{{ count($baris) }} mahasiswa</td>
        </tr>
        <tr>
            <td class="label">Filter konteks</td>
            <td class="value" colspan="3">{{ $konteksFilter }}</td>
        </tr>
    </table>

    <table class="cards">
        <tr>
            <td class="card" style="width:25%">
                <div class="card-label">At-Risk</div>
                <div class="card-value rose">{{ $ringkasan['high'] ?? 0 }}</div>
            </td>
            <td class="card" style="width:25%">
                <div class="card-label">Perhatian</div>
                <div class="card-value amber">{{ $ringkasan['medium'] ?? 0 }}</div>
            </td>
            <td class="card" style="width:25%">
                <div class="card-label">Aman</div>
                <div class="card-value emerald">{{ $ringkasan['low'] ?? 0 }}</div>
            </td>
            <td class="card" style="width:25%">
                <div class="card-label">Belum Dihitung</div>
                <div class="card-value slate">{{ $ringkasan['belum'] ?? 0 }}</div>
            </td>
        </tr>
    </table>

    <table class="data">
        <thead>
            <tr>
                <th class="text-center" style="width:28px">No</th>
                <th>Mahasiswa</th>
                <th>Kelas</th>
                <th class="text-right">Eng.</th>
                <th class="text-right">Risiko</th>
                <th>Status EWS</th>
                <th>Tindak Lanjut</th>
                <th>Catatan</th>
            </tr>
        </thead>
        <tbody>
            @forelse ($baris as $i => $mhs)
                @php
                    $kode = $mhs['ews']['kode'] ?? 'belum';
                    $badge = match($kode) { 'high' => 'b-high', 'medium' => 'b-medium', 'low' => 'b-low', default => 'b-belum' };
                    $tl = ($mhs['tindak_lanjut']['status'] ?? 'belum') === 'dihubungi';
                @endphp
                <tr>
                    <td class="text-center">{{ $i + 1 }}</td>
                    <td>
                        <div style="font-weight:600;color:#0B1B3D;">{{ $mhs['nama'] ?? '-' }}</div>
                        <div style="color:#64748b;font-size:9px;">{{ $mhs['nim'] ?? '-' }}</div>
                    </td>
                    <td>{{ $mhs['kelas'] ?? '-' }}</td>
                    <td class="text-right">{{ $mhs['engagement'] === null ? '—' : round($mhs['engagement'] * 100).'%' }}</td>
                    <td class="text-right">{{ $mhs['risk'] === null ? '—' : number_format($mhs['risk'] * 100, 1, ',', '.').'%' }}</td>
                    <td><span class="badge {{ $badge }}">{{ $mhs['ews']['label'] ?? '-' }}</span></td>
                    <td><span class="badge {{ $tl ? 'b-dihubungi' : 'b-belum-tl' }}">{{ $tl ? 'Dihubungi' : 'Belum' }}</span></td>
                    <td style="font-size:9px;color:#475569;">{{ \Illuminate\Support\Str::limit($mhs['tindak_lanjut']['catatan'] ?? '-', 60) }}</td>
                </tr>
            @empty
                <tr><td colspan="8" class="text-center" style="padding:18px;color:#64748b;">Tidak ada data untuk filter ini.</td></tr>
            @endforelse
        </tbody>
    </table>

    <div class="note">
        <strong>Catatan:</strong> Status EWS pada laporan ini dihitung ulang dari skor risiko memakai ambang Dosen
        yang tersimpan: Perhatian &ge; {{ number_format((float) ($ambangEws['perhatian'] ?? 0.400) * 100, 1, ',', '') }}%,
        At-Risk &ge; {{ number_format((float) ($ambangEws['at_risk'] ?? 0.650) * 100, 1, ',', '') }}%.
        Ambang dapat diubah Admin melalui menu Ambang EWS di panel Admin.
    </div>

    <div class="footer">
        EduTrack — Smart Learning Analytics · Dicetak otomatis dari sistem · {{ $tanggalCetak }}
    </div>
</body>
</html>
