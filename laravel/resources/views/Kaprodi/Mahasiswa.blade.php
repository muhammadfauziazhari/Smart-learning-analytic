{{--
    Konten tab "Mahasiswa" untuk dashboard Kaprodi (FR-21 / FRK-15).

    Pembungkus `id="content-mahasiswa"` dimiliki Kaprodi/Dashboard.blade.php.
    Semua data disiapkan StatistikMahasiswaKaprodi; partial ini hanya
    menampilkan dan tidak menghitung ulang. Halaman bersifat read-only:
    tidak ada form tindak lanjut atau pengelolaan akun mahasiswa.
--}}
@php
    $mhsData = $mahasiswaKaprodi ?? [];
    $ringkasanMhs = $mhsData['ringkasan'] ?? ['total' => 0, 'high' => 0, 'medium' => 0, 'low' => 0, 'belum' => 0];
    $barisMhs = $mhsData['baris'] ?? [];
    $detailMhs = $mhsData['detail'] ?? null;
    $filterMhs = $mhsData['filter'] ?? ['q' => null, 'status_ews' => null];
    $filterKelas = $kaprodiData['filter'] ?? [];

    $semesterDipilih = (string) ($filterKelas['semester'] ?? '');
    $mkDipilih = (string) ($filterKelas['mata_kuliah'] ?? '');
    $kelasDipilih = (string) ($filterKelas['kelas_id'] ?? '');
    $statusDipilih = (string) ($filterMhs['status_ews'] ?? '');
    $qDipilih = (string) ($filterMhs['q'] ?? '');
    $adaFilterMhs = $semesterDipilih !== '' || $mkDipilih !== '' || $kelasDipilih !== ''
        || $statusDipilih !== '' || $qDipilih !== '';

    $warnaEws = [
        'merah' => 'bg-rose-50 text-rose-700 border-rose-200',
        'kuning' => 'bg-amber-50 text-amber-700 border-amber-200',
        'hijau' => 'bg-emerald-50 text-emerald-700 border-emerald-200',
        'abu' => 'bg-slate-100 text-slate-600 border-slate-200',
    ];
    $dotEws = [
        'merah' => 'bg-rose-500',
        'kuning' => 'bg-amber-500',
        'hijau' => 'bg-emerald-500',
        'abu' => 'bg-slate-400',
    ];
    $labelStatus = [
        '' => 'Semua status EWS',
        'high' => 'At-Risk',
        'medium' => 'Perhatian',
        'low' => 'Aman',
        'belum' => 'Belum dihitung',
    ];
    $labelKomponen = [
        'tugas' => 'Tugas',
        'frekuensi' => 'Frekuensi',
        'konsistensi' => 'Konsistensi',
        'variasi' => 'Variasi',
        'aktifitas' => 'Aktivitas',
    ];
    $tautanFilter = fn (array $tambahan = []) => route('kaprodi.dashboard', array_filter([
        'tab' => 'mahasiswa',
        'semester' => $semesterDipilih,
        'mata_kuliah' => $mkDipilih,
        'kelas_id' => $kelasDipilih,
        'status_ews' => $statusDipilih,
        'q' => $qDipilih,
    ] + $tambahan, fn ($v) => $v !== null && $v !== ''));
    $ambangMhs = $mhsData['ambang'] ?? ['perhatian' => 0.400, 'at_risk' => 0.650];
@endphp

<div class="space-y-6 rounded-3xl bg-ivory p-5 lg:p-7">
{{-- Sub-tab di dalam menu Mahasiswa: daftar pemantauan atau matriks
     pengumpulan tugas. Sidebar tetap 7 menu sesuai kesepakatan. --}}
<div class="flex flex-wrap items-center gap-2">
    <a href="{{ route('kaprodi.dashboard', ['tab' => 'mahasiswa']) }}"
        @class([
            'inline-flex items-center gap-1.5 rounded-xl px-4 py-2.5 text-xs font-semibold transition-colors',
            'bg-[#0B1B3D] text-white shadow-sm' => ($bagianMahasiswa ?? 'daftar') !== 'tugas',
            'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-navy' => ($bagianMahasiswa ?? 'daftar') === 'tugas',
        ])>
        <i class="fa-solid fa-user-graduate"></i> Daftar Mahasiswa
    </a>
    <a href="{{ route('kaprodi.dashboard', ['tab' => 'mahasiswa', 'bagian' => 'tugas']) }}"
        @class([
            'inline-flex items-center gap-1.5 rounded-xl px-4 py-2.5 text-xs font-semibold transition-colors',
            'bg-[#0B1B3D] text-white shadow-sm' => ($bagianMahasiswa ?? 'daftar') === 'tugas',
            'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-navy' => ($bagianMahasiswa ?? 'daftar') !== 'tugas',
        ])>
        <i class="fa-solid fa-folder-open"></i> Pengumpulan Tugas
    </a>
    <span class="ml-auto inline-flex items-center gap-1 text-[11px] text-slate-500">
        <i class="fa-solid fa-lock text-[10px]"></i> Mode pantau (hanya baca)
    </span>
</div>

@if (($bagianMahasiswa ?? 'daftar') === 'tugas')
    @include('Kaprodi.PengumpulanTugas')
@else
<div class="flex flex-wrap items-start justify-between gap-4">
    <div>
        <h2 class="text-2xl font-extrabold text-[#0B1B3D]">Mahasiswa Program Studi</h2>
        <p class="text-sm text-royal mt-1">
            Pantau daftar mahasiswa, engagement, klaster, risiko, dan status EWS pada program studi Anda.
        </p>
        <p class="text-[11px] text-slate-500 mt-1">
            Halaman pemantauan (hanya baca). Tindak lanjut dilakukan oleh dosen pengampu melalui dashboard dosen.
        </p>
    </div>
    <a href="{{ route('kaprodi.mahasiswa.export', array_filter([
        'semester' => $semesterDipilih,
        'mata_kuliah' => $mkDipilih,
        'kelas_id' => $kelasDipilih,
        'status_ews' => $statusDipilih,
        'q' => $qDipilih,
    ], fn ($v) => $v !== null && $v !== '')) }}"
        class="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-xs font-semibold text-slate-600 shadow-sm hover:bg-slate-50 hover:text-navy transition-colors">
        <i class="fa-solid fa-file-csv"></i> Export CSV
    </a>
</div>

@include('components.analitik.status-layanan')

{{-- -------------------------------------------------- detail mahasiswa (read-only) --}}
@if ($detailMhs)
    <section class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <header class="flex flex-wrap items-start justify-between gap-3 px-5 py-4 border-b border-slate-100">
            <div class="flex items-start gap-3">
                <div class="w-12 h-12 rounded-2xl bg-[#0B1B3D] text-amber flex items-center justify-center font-extrabold text-lg shrink-0">
                    {{ mb_strtoupper(mb_substr($detailMhs['nama'], 0, 1)) }}
                </div>
                <div>
                    <h3 class="text-lg font-bold text-[#0B1B3D]">{{ $detailMhs['nama'] }}</h3>
                    <p class="text-xs text-slate-500">
                        <span class="font-mono">{{ $detailMhs['nim'] }}</span>
                        &middot; {{ $detailMhs['jumlah_kelas'] }} kelas/mata kuliah
                    </p>
                    <div class="mt-2 flex flex-wrap items-center gap-2">
                        <span @class([
                            'inline-flex items-center gap-1.5 text-[11px] rounded-full border px-2.5 py-1 font-medium',
                            $warnaEws[$detailMhs['ews']['warna']] ?? $warnaEws['abu'],
                        ])>
                            <span @class(['w-1.5 h-1.5 rounded-full', $dotEws[$detailMhs['ews']['warna']] ?? $dotEws['abu']])></span>
                            {{ $detailMhs['ews']['label'] }}
                        </span>
                        <span class="inline-flex items-center gap-1 text-[11px] rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-slate-500">
                            <i class="fa-solid fa-lock text-[10px]"></i> Mode pantau
                        </span>
                    </div>
                </div>
            </div>
            <div class="flex flex-wrap items-center gap-2">
                <a href="{{ route('kaprodi.dashboard', [
                    'tab' => 'mahasiswa',
                    'bagian' => 'tugas',
                    'q' => $detailMhs['nim'],
                ]) }}"
                    class="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-royal hover:bg-slate-50 hover:text-navy transition-colors">
                    <i class="fa-solid fa-folder-open"></i> Lihat Pengumpulan Tugas
                </a>
                <a href="{{ route('kaprodi.dashboard', array_filter([
                    'tab' => 'mahasiswa',
                    'semester' => $semesterDipilih,
                    'mata_kuliah' => $mkDipilih,
                    'kelas_id' => $kelasDipilih,
                    'status_ews' => $statusDipilih,
                    'q' => $qDipilih,
                ], fn ($v) => $v !== null && $v !== '')) }}"
                    class="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50 hover:text-navy transition-colors">
                    <i class="fa-solid fa-xmark"></i> Tutup detail
                </a>
            </div>
        </header>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-5 p-5">
            {{-- Engagement + komponen --}}
            <div class="rounded-2xl border border-slate-200 p-4">
                <h4 class="text-sm font-bold text-[#0B1B3D]">Engagement & Komponen</h4>
                <p class="text-[11px] text-slate-500 mt-0.5">Rata-rata lintas kelas yang diikuti.</p>
                <div class="flex items-end justify-between gap-3 mt-3">
                    <p class="text-3xl font-extrabold text-[#0B1B3D]">
                        {{ $detailMhs['engagement'] === null ? '-' : round($detailMhs['engagement'] * 100) . '%' }}
                    </p>
                    <span class="text-[11px] text-slate-500 pb-1">Ambang risiko {{ number_format($ambangMhs['perhatian'] * 100, 0) }}% / {{ number_format($ambangMhs['at_risk'] * 100, 0) }}%</span>
                </div>
                <div class="mt-2 h-2 rounded-full bg-slate-100 overflow-hidden">
                    <div class="h-full rounded-full {{ ($detailMhs['engagement'] ?? 0) >= 0.5 ? 'bg-emerald-500' : 'bg-rose-500' }}"
                        style="width: {{ $detailMhs['engagement'] === null ? 0 : max(0, min(100, round($detailMhs['engagement'] * 100))) }}%"></div>
                </div>

                <div class="mt-4 space-y-3">
                    @forelse ($detailMhs['komponen'] as $namaKomponen => $nilaiKomponen)
                        @php
                            $persenKomponen = is_numeric($nilaiKomponen)
                                ? max(0, min(100, round((float) $nilaiKomponen * 100)))
                                : 0;
                        @endphp
                        <div>
                            <div class="flex justify-between text-xs mb-1">
                                <span class="text-slate-600 font-medium">{{ $labelKomponen[$namaKomponen] ?? ucfirst((string) $namaKomponen) }}</span>
                                <span class="font-semibold text-[#0B1B3D]">{{ is_numeric($nilaiKomponen) ? $persenKomponen . '%' : '-' }}</span>
                            </div>
                            <div class="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                                <div class="h-full rounded-full {{ $persenKomponen >= 50 ? 'bg-royal' : 'bg-amber-400' }}" style="width: {{ $persenKomponen }}%"></div>
                            </div>
                        </div>
                    @empty
                        <p class="text-xs text-slate-400">Komponen engagement belum tersedia.</p>
                    @endforelse
                </div>
            </div>

            {{-- Klaster dan risiko --}}
            <div class="rounded-2xl border border-slate-200 p-4">
                <h4 class="text-sm font-bold text-[#0B1B3D]">Klaster & Risiko</h4>
                <p class="text-[11px] text-slate-500 mt-0.5">Diambil dari kelas dengan skor risiko tertinggi.</p>
                <dl class="mt-4 space-y-3 text-sm">
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Klaster</dt>
                        <dd class="font-semibold text-[#0B1B3D] text-right">{{ $detailMhs['klaster'] ?? '-' }}</dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Skor risiko</dt>
                        <dd class="font-semibold text-[#0B1B3D]">
                            {{ $detailMhs['risk'] === null ? '-' : number_format($detailMhs['risk'] * 100, 1, ',', '.') . '%' }}
                        </dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Status EWS</dt>
                        <dd>
                            <span @class([
                                'inline-flex items-center gap-1.5 text-[11px] rounded-full border px-2.5 py-1 font-medium',
                                $warnaEws[$detailMhs['ews']['warna']] ?? $warnaEws['abu'],
                            ])>
                                <span @class(['w-1.5 h-1.5 rounded-full', $dotEws[$detailMhs['ews']['warna']] ?? $dotEws['abu']])></span>
                                {{ $detailMhs['ews']['label'] }}
                            </span>
                        </dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Total event</dt>
                        <dd class="font-semibold text-[#0B1B3D]">{{ number_format($detailMhs['event'], 0, ',', '.') }}</dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Hari aktif</dt>
                        <dd class="font-semibold text-[#0B1B3D]">{{ number_format($detailMhs['hari'], 0, ',', '.') }}</dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-slate-500">Tugas dikumpulkan</dt>
                        <dd class="font-semibold text-[#0B1B3D]">{{ number_format($detailMhs['tugas'], 0, ',', '.') }}</dd>
                    </div>
                </dl>
            </div>

            {{-- Alasan / insight --}}
            <div class="rounded-2xl border border-amber-200 bg-amber-50 p-4">
                <div class="flex items-center gap-2">
                    <i class="fa-regular fa-lightbulb text-amber-500"></i>
                    <h4 class="text-sm font-bold text-[#0B1B3D]">Alasan / Insight</h4>
                </div>
                <ul class="mt-3 space-y-2 text-xs text-slate-600">
                    @foreach ($detailMhs['alasan'] as $alasan)
                        <li class="flex gap-2">
                            <span class="w-1.5 h-1.5 rounded-full bg-amber-500 mt-1.5 shrink-0"></span>
                            <span class="leading-relaxed">{{ $alasan }}</span>
                        </li>
                    @endforeach
                </ul>
            </div>
        </div>

        <div class="px-5 pb-5 space-y-5">
            {{-- Breakdown kelas / MK --}}
            <div>
                <h4 class="text-sm font-bold text-[#0B1B3D]">Rincian Kelas & Mata Kuliah</h4>
                <div class="mt-2 rounded-xl border border-slate-200 overflow-x-auto">
                    <table class="w-full text-sm">
                        <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                            <tr>
                                <th class="px-4 py-2.5 font-medium">Mata Kuliah</th>
                                <th class="px-4 py-2.5 font-medium">Kelas</th>
                                <th class="px-4 py-2.5 font-medium text-right">Engagement</th>
                                <th class="px-4 py-2.5 font-medium">Klaster</th>
                                <th class="px-4 py-2.5 font-medium text-right">Risiko</th>
                                <th class="px-4 py-2.5 font-medium">Status EWS</th>
                                <th class="px-4 py-2.5 font-medium text-right">Event</th>
                                <th class="px-4 py-2.5 font-medium text-right">Hari</th>
                                <th class="px-4 py-2.5 font-medium text-right">Tugas</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-100">
                            @foreach ($detailMhs['kelas_list'] as $kelasItem)
                                <tr>
                                    <td class="px-4 py-2.5 text-slate-700">
                                        <span class="font-medium">{{ $kelasItem['kode_mata_kuliah'] }}</span>
                                        <span class="block text-[11px] text-slate-500">{{ $kelasItem['nama_mata_kuliah'] }}</span>
                                    </td>
                                    <td class="px-4 py-2.5 text-slate-600">{{ $kelasItem['kelas_nama'] ?: '-' }}</td>
                                    <td class="px-4 py-2.5 text-right font-semibold text-slate-700">
                                        {{ $kelasItem['engagement'] === null ? '-' : round($kelasItem['engagement'] * 100) . '%' }}
                                    </td>
                                    <td class="px-4 py-2.5 text-slate-600">{{ $kelasItem['klaster'] ?? '-' }}</td>
                                    <td class="px-4 py-2.5 text-right text-slate-700">
                                        {{ $kelasItem['risk'] === null ? '-' : number_format($kelasItem['risk'] * 100, 1, ',', '.') . '%' }}
                                    </td>
                                    <td class="px-4 py-2.5">
                                        <span @class([
                                            'inline-flex items-center gap-1.5 text-[11px] rounded-full border px-2 py-0.5 font-medium',
                                            $warnaEws[$kelasItem['ews']['warna']] ?? $warnaEws['abu'],
                                        ])>
                                            {{ $kelasItem['ews']['label'] }}
                                        </span>
                                    </td>
                                    <td class="px-4 py-2.5 text-right text-slate-600">{{ number_format($kelasItem['event'], 0, ',', '.') }}</td>
                                    <td class="px-4 py-2.5 text-right text-slate-600">{{ number_format($kelasItem['hari'], 0, ',', '.') }}</td>
                                    <td class="px-4 py-2.5 text-right text-slate-600">{{ number_format($kelasItem['tugas'], 0, ',', '.') }}</td>
                                </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
            </div>

            {{-- Tindak lanjut dosen (read-only) --}}
            <div>
                <div class="flex flex-wrap items-center justify-between gap-2">
                    <h4 class="text-sm font-bold text-[#0B1B3D]">Tindak Lanjut Dosen</h4>
                    <span class="text-[11px] text-slate-500">
                        <i class="fa-solid fa-lock mr-1"></i>Hanya baca &middot; diubah oleh dosen pengampu
                    </span>
                </div>
                @if (($detailMhs['tindak_lanjut']['daftar'] ?? []) === [])
                    <div class="mt-2 rounded-xl border border-dashed border-slate-300 px-4 py-5 text-center text-xs text-slate-500">
                        Belum ada catatan tindak lanjut dari dosen untuk mahasiswa ini.
                    </div>
                @else
                    <div class="mt-2 rounded-xl border border-slate-200 overflow-x-auto">
                        <table class="w-full text-sm">
                            <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                                <tr>
                                    <th class="px-4 py-2.5 font-medium">Dosen</th>
                                    <th class="px-4 py-2.5 font-medium">Mata Kuliah</th>
                                    <th class="px-4 py-2.5 font-medium">Status</th>
                                    <th class="px-4 py-2.5 font-medium">Catatan</th>
                                    <th class="px-4 py-2.5 font-medium">Waktu</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-100">
                                @foreach ($detailMhs['tindak_lanjut']['daftar'] as $tl)
                                    <tr>
                                        <td class="px-4 py-2.5 font-medium text-slate-700">{{ $tl['dosen_nama'] }}</td>
                                        <td class="px-4 py-2.5 text-slate-600">{{ $tl['kode_mata_kuliah'] ?: '-' }}</td>
                                        <td class="px-4 py-2.5">
                                            <span @class([
                                                'text-[11px] rounded-full border px-2 py-0.5 font-medium whitespace-nowrap',
                                                'bg-emerald-50 text-emerald-700 border-emerald-200' => $tl['status'] === 'dihubungi',
                                                'bg-amber-50 text-amber-700 border-amber-200' => $tl['status'] !== 'dihubungi',
                                            ])>
                                                {{ $tl['status'] === 'dihubungi' ? 'Sudah dihubungi' : 'Belum ditindaklanjuti' }}
                                            </span>
                                        </td>
                                        <td class="px-4 py-2.5 text-slate-600 max-w-[360px]">{{ $tl['catatan'] ?: '-' }}</td>
                                        <td class="px-4 py-2.5 text-xs text-slate-500 whitespace-nowrap">
                                            {{ $tl['ditindaklanjuti_at'] ?? $tl['diperbarui_at'] ?? '-' }}
                                        </td>
                                    </tr>
                                @endforeach
                            </tbody>
                        </table>
                    </div>
                @endif
            </div>
        </div>
    </section>
@endif

{{-- -------------------------------------------------- filter --}}
<form method="GET" id="filterMahasiswa" data-filter-kelas
    class="rounded-2xl bg-white border border-slate-200 p-4 shadow-sm flex flex-wrap items-end gap-3">
    <input type="hidden" name="tab" value="mahasiswa">

    <div class="min-w-[150px] flex-1">
        <label for="mhs-semester" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Semester</label>
        <select id="mhs-semester" name="semester" data-field="semester"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua semester</option>
            @foreach ($kaprodiData['semesterOptions'] ?? [] as $semester)
                <option value="{{ $semester }}" @selected($semesterDipilih === (string) $semester)>
                    Semester {{ $semester }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[210px] flex-1">
        <label for="mhs-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Mata kuliah</label>
        <select id="mhs-mk" name="mata_kuliah" data-field="mk"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua mata kuliah</option>
            @foreach ($kaprodiData['mataKuliahOptions'] ?? [] as $mk)
                <option value="{{ $mk->kode }}" @selected($mkDipilih === $mk->kode)>
                    {{ $mk->kode }} - {{ $mk->nama }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[200px] flex-1">
        <label for="mhs-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Kelas</label>
        <select id="mhs-kelas" name="kelas_id" data-field="kelas"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua kelas</option>
            @foreach ($kaprodiData['kelasOptions'] ?? [] as $kelasOption)
                <option value="{{ $kelasOption->id }}"
                    data-mk="{{ $kelasOption->mataKuliah?->kode }}"
                    data-semester="{{ $kelasOption->semester }}"
                    @selected($kelasDipilih === (string) $kelasOption->id)>
                    {{ $kelasOption->mataKuliah?->kode }} - {{ $kelasOption->nama }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[170px]">
        <label for="mhs-status" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Status EWS</label>
        <select id="mhs-status" name="status_ews"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            @foreach ($labelStatus as $nilai => $label)
                <option value="{{ $nilai }}" @selected($statusDipilih === $nilai)>{{ $label }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[200px] flex-1">
        <label for="mhs-q" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Cari mahasiswa</label>
        <input id="mhs-q" type="search" name="q" value="{{ $qDipilih }}" placeholder="Nama atau NIM"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-royal focus:outline-none">
    </div>

    <button type="submit" class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
        <i class="fa-solid fa-magnifying-glass mr-1.5"></i>Cari
    </button>

    @if ($adaFilterMhs)
        <a href="{{ route('kaprodi.dashboard', ['tab' => 'mahasiswa']) }}"
            class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">Reset</a>
    @endif
</form>

{{-- -------------------------------------------------- kartu ringkasan --}}
<div class="grid grid-cols-2 lg:grid-cols-5 gap-4">
    <div class="rounded-2xl bg-[#0B1B3D] p-4 text-white shadow-md">
        <p class="text-[11px] uppercase tracking-wider text-slate-300">Total mahasiswa unik</p>
        <p class="text-3xl font-extrabold mt-1">
            <span data-counter="{{ (int) $ringkasanMhs['total'] }}" data-counter-format="number"
                aria-label="{{ number_format($ringkasanMhs['total'], 0, ',', '.') }}">0</span>
        </p>
        <p class="text-[11px] text-slate-300 mt-1">Sesuai filter kelas & pencarian</p>
    </div>

    <div class="rounded-2xl bg-white border border-rose-200 p-4 shadow-sm">
        <div class="flex items-center justify-between gap-2">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">At-Risk</p>
            <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
        </div>
        <p class="text-3xl font-extrabold text-rose-600 mt-1">
            <span data-counter="{{ (int) $ringkasanMhs['high'] }}" data-counter-format="number"
                aria-label="{{ number_format($ringkasanMhs['high'], 0, ',', '.') }}">0</span>
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Perlu intervensi segera</p>
    </div>

    <div class="rounded-2xl bg-white border border-amber-200 p-4 shadow-sm">
        <div class="flex items-center justify-between gap-2">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Perhatian</p>
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
        </div>
        <p class="text-3xl font-extrabold text-amber-600 mt-1">
            <span data-counter="{{ (int) $ringkasanMhs['medium'] }}" data-counter-format="number"
                aria-label="{{ number_format($ringkasanMhs['medium'], 0, ',', '.') }}">0</span>
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Perlu dipantau</p>
    </div>

    <div class="rounded-2xl bg-white border border-emerald-200 p-4 shadow-sm">
        <div class="flex items-center justify-between gap-2">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Aman</p>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
        </div>
        <p class="text-3xl font-extrabold text-emerald-600 mt-1">
            <span data-counter="{{ (int) $ringkasanMhs['low'] }}" data-counter-format="number"
                aria-label="{{ number_format($ringkasanMhs['low'], 0, ',', '.') }}">0</span>
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Dalam batas wajar</p>
    </div>

    <div class="rounded-2xl bg-white border border-slate-200 p-4 shadow-sm">
        <div class="flex items-center justify-between gap-2">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Belum dihitung</p>
            <span class="w-2.5 h-2.5 rounded-full bg-slate-400"></span>
        </div>
        <p class="text-3xl font-extrabold text-slate-700 mt-1">
            <span data-counter="{{ (int) $ringkasanMhs['belum'] }}" data-counter-format="number"
                aria-label="{{ number_format($ringkasanMhs['belum'], 0, ',', '.') }}">0</span>
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Belum ada hasil analitik</p>
    </div>
</div>

<div class="rounded-xl border border-emerald-200 bg-emerald-50/60 px-4 py-3 text-xs text-slate-600 flex gap-3">
    <i class="fa-solid fa-circle-check text-emerald-500 mt-0.5"></i>
    <p>
        <strong class="text-navy">Status EWS memakai ambang resmi Kaprodi.</strong>
        Perhatian &ge; {{ number_format($ambangMhs['perhatian'] * 100, 1, ',', '') }}%,
        At-Risk &ge; {{ number_format($ambangMhs['at_risk'] * 100, 1, ',', '') }}%.
        Satu mahasiswa dihitung sekali per NIM memakai risiko tertinggi lintas kelas.
    </p>
</div>

{{-- -------------------------------------------------- tabel mahasiswa --}}
<div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
    <div class="px-5 py-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2">
        <div>
            <h3 class="text-sm font-bold text-navy">Daftar Mahasiswa</h3>
            <p class="text-[11px] text-slate-500 mt-0.5">
                Menampilkan {{ number_format(count($barisMhs), 0, ',', '.') }} mahasiswa unik
                @if ($statusDipilih !== '')
                    (status: {{ $labelStatus[$statusDipilih] ?? $statusDipilih }})
                @endif
                dari {{ number_format($ringkasanMhs['total'], 0, ',', '.') }} mahasiswa sesuai filter.
                Tindak lanjut hanya dapat dipantau.
            </p>
        </div>
    </div>

    @if ($barisMhs === [])
        <div class="px-5 py-12 text-center text-slate-500">
            <i class="fa-solid fa-user-slash text-3xl text-slate-300 mb-2"></i>
            <p class="text-sm font-medium text-slate-600">Tidak ada mahasiswa yang sesuai dengan filter ini.</p>
            <p class="text-xs mt-1">Coba kosongkan pencarian atau ubah filter kelas/status EWS.</p>
        </div>
    @else
        <div class="overflow-x-auto">
            <table class="w-full text-sm text-slate-700">
                <thead class="text-left text-[11px] uppercase tracking-wider text-slate-500 bg-slate-50">
                    <tr>
                        <th class="px-4 py-3 font-medium text-center">No</th>
                        <th class="px-4 py-3 font-medium">Mahasiswa</th>
                        <th class="px-4 py-3 font-medium">Kelas / Mata Kuliah</th>
                        <th class="px-4 py-3 font-medium text-right">Engagement</th>
                        <th class="px-4 py-3 font-medium">Klaster</th>
                        <th class="px-4 py-3 font-medium text-right">Risiko</th>
                        <th class="px-4 py-3 font-medium">Status EWS</th>
                        <th class="px-4 py-3 font-medium">Tindak Lanjut</th>
                        <th class="px-4 py-3 font-medium text-center">Detail</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    @foreach ($barisMhs as $no => $item)
                        @php
                            $utama = $item['kelas_list'][0] ?? null;
                            $tl = $item['tindak_lanjut'];
                            $semuaKelas = collect($item['kelas_list'])->pluck('label_kelas')->unique()->join(', ');
                            $sedangDibuka = $detailMhs !== null && $detailMhs['nim'] === $item['nim'];
                        @endphp
                        <tr @class(['hover:bg-slate-50 align-top', 'bg-amber-50/50' => $sedangDibuka])>
                            <td class="px-4 py-3 text-center text-slate-500">{{ $no + 1 }}</td>
                            <td class="px-4 py-3">
                                <p class="font-semibold text-navy whitespace-nowrap">{{ $item['nama'] }}</p>
                                <p class="font-mono text-[11px] text-slate-500">{{ $item['nim'] }}</p>
                            </td>
                            <td class="px-4 py-3 text-xs" title="{{ $semuaKelas }}">
                                @if ($utama)
                                    <p class="font-medium text-slate-700 whitespace-nowrap">
                                        {{ $utama['kode_mata_kuliah'] }} - {{ $utama['nama_mata_kuliah'] }}
                                    </p>
                                    <p class="text-[11px] text-slate-500">
                                        {{ $utama['kelas_nama'] ?: '-' }}
                                        @if ($item['jumlah_kelas'] > 1)
                                            <span class="inline-flex ml-1 rounded-full bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold text-slate-500">
                                                +{{ $item['jumlah_kelas'] - 1 }} kelas
                                            </span>
                                        @endif
                                    </p>
                                @else
                                    <span class="text-slate-400">-</span>
                                @endif
                            </td>
                            <td class="px-4 py-3 text-right font-semibold whitespace-nowrap {{ $item['engagement'] === null ? 'text-slate-400' : ($item['engagement'] >= 0.5 ? 'text-emerald-600' : 'text-rose-600') }}">
                                {{ $item['engagement'] === null ? '-' : round($item['engagement'] * 100) . '%' }}
                            </td>
                            <td class="px-4 py-3 text-xs text-slate-600 whitespace-nowrap">{{ $item['klaster'] ?? '-' }}</td>
                            <td class="px-4 py-3 text-right text-slate-700 whitespace-nowrap">
                                {{ $item['risk'] === null ? '-' : number_format($item['risk'] * 100, 1, ',', '.') . '%' }}
                            </td>
                            <td class="px-4 py-3">
                                <span @class([
                                    'inline-flex items-center gap-1.5 text-[11px] rounded-full border px-2.5 py-1 font-medium whitespace-nowrap',
                                    $warnaEws[$item['ews']['warna']] ?? $warnaEws['abu'],
                                ])>
                                    <span @class(['w-1.5 h-1.5 rounded-full', $dotEws[$item['ews']['warna']] ?? $dotEws['abu']])></span>
                                    {{ $item['ews']['label'] }}
                                </span>
                            </td>
                            <td class="px-4 py-3">
                                @if ($tl['status'] === 'dihubungi')
                                    <span class="inline-flex text-[11px] rounded-full border px-2 py-0.5 font-medium bg-emerald-50 text-emerald-700 border-emerald-200 whitespace-nowrap">
                                        Sudah dihubungi
                                    </span>
                                @elseif ($tl['status'] === 'belum')
                                    <span class="inline-flex text-[11px] rounded-full border px-2 py-0.5 font-medium bg-amber-50 text-amber-700 border-amber-200 whitespace-nowrap">
                                        Belum ditindaklanjuti
                                    </span>
                                @else
                                    <span class="inline-flex text-[11px] rounded-full border px-2 py-0.5 font-medium bg-slate-100 text-slate-500 border-slate-200 whitespace-nowrap">
                                        Belum ada catatan
                                    </span>
                                @endif
                                @if ($tl['catatan'])
                                    <p class="text-[11px] text-slate-500 mt-1 max-w-[190px] truncate" title="{{ $tl['catatan'] }}">
                                        {{ $tl['catatan'] }}
                                    </p>
                                @endif
                            </td>
                            <td class="px-4 py-3 text-center">
                                <a href="{{ $tautanFilter(['detail' => $item['nim']]) }}"
                                    @class([
                                        'inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-[11px] font-semibold transition-colors whitespace-nowrap',
                                        'border-amber-300 bg-amber-50 text-amber-700' => $sedangDibuka,
                                        'border-slate-200 text-royal hover:bg-slate-50' => ! $sedangDibuka,
                                    ])>
                                    <i class="fa-regular fa-eye"></i>
                                    {{ $sedangDibuka ? 'Dibuka' : 'Detail' }}
                                </a>
                            </td>
                        </tr>
                    @endforeach
                </tbody>
            </table>
        </div>
    @endif
</div>
@endif
</div>
