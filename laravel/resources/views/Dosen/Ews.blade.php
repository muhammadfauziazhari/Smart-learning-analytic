{{--
    Tab "Early Warning System" (pengguna Dosen).

    Tujuan tab ini: memusatkan mahasiswa yang perlu perhatian (Perhatian /
    At-Risk) beserta indikatornya. Status EWS saat ini masih SEMENTARA:
    diterjemahkan dari level risiko analytics (config/services.php bagian
    `ews`), karena ambang resmi (FR-17) belum ditetapkan.

    Data berasal dari $keaktifan (StatistikKeaktifan), variabel yang sama
    dengan tab Keaktifan, sehingga tidak ada pemanggilan analytics kedua.
--}}

@php
    /** @var array<string, mixed> $keaktifan */
    $keaktifan = $keaktifan ?? [];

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
        'prioritas' => 'Prioritas (At-Risk & Perhatian)',
        'high' => 'At-Risk',
        'medium' => 'Perhatian',
        'low' => 'Aman',
        'belum' => 'Belum dihitung',
        'semua' => 'Semua status',
    ];

    $statusEwsFilter = request()->string('status_ews')->trim()->value() ?: 'prioritas';
    if (! array_key_exists($statusEwsFilter, $labelStatus)) {
        $statusEwsFilter = 'prioritas';
    }

    $baris = $keaktifan['baris'] ?? [];
    $ringkasan = $keaktifan['ringkasan'] ?? [];
    $ews = $ringkasan['ews'] ?? ['high' => 0, 'medium' => 0, 'low' => 0, 'belum' => 0];
    $jumlahKelas = count($keaktifan['kelas'] ?? []);

    $barisTampil = array_values(array_filter($baris, function ($mhs) use ($statusEwsFilter) {
        $kode = $mhs['ews']['kode'] ?? 'belum';
        return match ($statusEwsFilter) {
            'prioritas' => in_array($kode, ['high', 'medium'], true),
            'semua' => true,
            default => $kode === $statusEwsFilter,
        };
    }));
@endphp

<div>
    <h2 class="text-xl font-bold text-navy">Early Warning System</h2>
    <p class="text-xs text-slate-500 mt-0.5">
        Pemantauan mahasiswa yang perlu perhatian berdasarkan engagement dan skor risiko.
        Status di bawah ini masih sementara sampai ambang resmi ditetapkan.
    </p>
</div>

@include('components.analitik.status-layanan')

{{-- -------------------------------------------------- filter --}}
<form method="GET" class="flex flex-wrap items-end gap-3">
    <input type="hidden" name="tab" value="ews">

    <div class="min-w-[210px]">
        <label for="ews-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Mata Kuliah</label>
        <select id="ews-mk" name="mata_kuliah" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanMataKuliah'] ?? [] as $mk)
                <option value="{{ $mk['kode'] }}" @selected(($keaktifan['filter']['mata_kuliah'] ?? null) === $mk['kode'])>
                    {{ $mk['kode'] }} - {{ $mk['nama'] }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[150px]">
        <label for="ews-jenis" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Jenis Kelas</label>
        <select id="ews-jenis" name="jenis" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanJenis'] ?? [] as $jenis)
                <option value="{{ $jenis }}" @selected(($keaktifan['filter']['jenis'] ?? null) === $jenis)>{{ $jenis }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[210px]">
        <label for="ews-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Kelas</label>
        <select id="ews-kelas" name="kelas_id" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanKelas'] ?? [] as $k)
                <option value="{{ $k['id'] }}" @selected((int) ($keaktifan['filter']['kelas_id'] ?? 0) === (int) $k['id'])>
                    {{ $k['label'] }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[180px]">
        <label for="ews-status" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Status EWS</label>
        <select id="ews-status" name="status_ews" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            @foreach ($labelStatus as $nilai => $label)
                <option value="{{ $nilai }}" @selected($statusEwsFilter === $nilai)>{{ $label }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[150px]">
        <label for="ews-dari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Dari</label>
        <input id="ews-dari" type="date" name="dari" value="{{ $keaktifan['rentang']['dari'] ?? '' }}"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <div class="min-w-[150px]">
        <label for="ews-sampai" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Sampai</label>
        <input id="ews-sampai" type="date" name="sampai" value="{{ $keaktifan['rentang']['sampai'] ?? '' }}"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <div class="min-w-[180px]">
        <label for="ews-cari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Cari</label>
        <input id="ews-cari" type="search" name="q" value="{{ $keaktifan['filter']['q'] ?? '' }}"
            placeholder="Nama atau NIM"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy placeholder:text-slate-400 focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <button type="submit" class="px-5 py-2.5 rounded-xl bg-royal hover:bg-navy text-white text-sm font-semibold transition-all">
        <i class="fa-solid fa-filter mr-1.5"></i>Terapkan
    </button>

    @if (($keaktifan['filter']['mata_kuliah'] ?? null) || ($keaktifan['filter']['jenis'] ?? null)
        || ($keaktifan['filter']['kelas_id'] ?? null) || ($keaktifan['filter']['q'] ?? null)
        || $statusEwsFilter !== 'prioritas'
        || ! ($keaktifan['rentang']['bawaan'] ?? true))
        <a href="{{ route('dosen.dashboard', ['tab' => 'ews']) }}"
            class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-navy transition-all">
            Reset ke rentang semester
        </a>
    @endif
</form>

{{-- -------------------------------------------------- ringkasan --}}
<div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
    <div class="rounded-xl border border-rose-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">At-Risk</p>
            <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
        </div>
        <p class="text-2xl font-bold text-rose-600 mt-1">{{ number_format($ews['high'] ?? 0, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Perlu intervensi segera</p>
    </div>

    <div class="rounded-xl border border-amber-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Perhatian</p>
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
        </div>
        <p class="text-2xl font-bold text-amber-600 mt-1">{{ number_format($ews['medium'] ?? 0, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Pantau perkembangannya</p>
    </div>

    <div class="rounded-xl border border-emerald-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Aman</p>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
        </div>
        <p class="text-2xl font-bold text-emerald-600 mt-1">{{ number_format($ews['low'] ?? 0, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Aktivitas dalam batas wajar</p>
    </div>

    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Belum dihitung</p>
            <span class="w-2.5 h-2.5 rounded-full bg-slate-400"></span>
        </div>
        <p class="text-2xl font-bold text-slate-700 mt-1">{{ number_format($ews['belum'] ?? 0, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Belum ada hasil analitik</p>
    </div>
</div>

{{-- -------------------------------------------------- catatan status sementara --}}
<div class="rounded-xl border border-amber-200 bg-amber-50/60 px-4 py-3 text-xs text-slate-600 flex gap-3">
    <i class="fa-solid fa-circle-info text-amber-500 mt-0.5"></i>
    <p>
        <strong class="text-navy">Status EWS masih sementara.</strong>
        Status saat ini diterjemahkan dari level risiko analytics. Ambang resmi Early Warning (FR-17) belum ditetapkan,
        sehingga label ini belum menjadi keputusan EWS final.
    </p>
</div>

{{-- -------------------------------------------------- tabel --}}
@if ($keaktifan['kosong'] ?? true)
    <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
        <i class="fa-solid fa-triangle-exclamation mb-2 text-3xl"></i>
        <p class="text-sm">Tidak ada data EWS untuk pilihan ini.</p>
        <p class="text-xs mt-1">
            @if (($keaktifan['filter']['q'] ?? null) || ($keaktifan['filter']['kelas_id'] ?? null))
                Coba kosongkan pencarian, atau kembalikan filter kelas ke "Semua".
            @else
                Belum ada data kelas/mahasiswa pada cakupan ini.
            @endif
        </p>
    </div>
@else
    <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <div class="px-5 py-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2">
            <div>
                <h3 class="text-sm font-bold text-navy">Daftar Mahasiswa EWS</h3>
                <p class="text-[11px] text-slate-500 mt-0.5">
                    Menampilkan {{ count($barisTampil) }} mahasiswa (filter: {{ $labelStatus[$statusEwsFilter] }}) dari {{ number_format($ringkasan['mahasiswa'] ?? 0, 0, ',', '.') }} mahasiswa di {{ $jumlahKelas }} kelas.
                </p>
            </div>
            <span class="text-[11px] text-slate-500">Klik baris untuk melihat indikator detail</span>
        </div>

        @if ($barisTampil === [])
            <div class="p-8 text-center text-slate-500">
                <i class="fa-solid fa-circle-check text-emerald-500 text-2xl mb-2"></i>
                <p class="text-sm font-medium text-navy">Tidak ada mahasiswa pada filter ini.</p>
                <p class="text-xs mt-1">Coba ubah filter status EWS atau filter kelas.</p>
            </div>
        @else
            <div class="overflow-x-auto">
                <table class="w-full text-sm text-slate-700">
                    <thead class="text-left text-[11px] uppercase tracking-wider text-slate-500 bg-slate-50">
                        <tr>
                            <th class="px-3 py-3 font-medium text-center">No</th>
                            <th class="px-3 py-3 font-medium">Mahasiswa</th>
                            <th class="px-3 py-3 font-medium">Kelas</th>
                            <th class="px-3 py-3 font-medium text-right">Engagement</th>
                            <th class="px-3 py-3 font-medium text-right">Risiko</th>
                            <th class="px-3 py-3 font-medium">Status EWS</th>
                            <th class="px-3 py-3 font-medium">Indikator</th>
                            <th class="px-3 py-3 font-medium text-center">Detail</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-200">
                        @foreach ($barisTampil as $no => $mhs)
                            @php
                                $indikator = [];
                                if (($mhs['course'] ?? 0) + ($mhs['materi'] ?? 0) + ($mhs['submission'] ?? 0) === 0) {
                                    $indikator[] = 'Tidak ada aktivitas LMS';
                                }
                                if (($mhs['engagement'] ?? null) !== null && $mhs['engagement'] < 0.5) {
                                    $indikator[] = 'Engagement di bawah 50%';
                                }
                                if (($mhs['submission'] ?? 0) === 0) {
                                    $indikator[] = 'Belum ada submission';
                                }
                                if (($mhs['terlambat'] ?? 0) > 0) {
                                    $indikator[] = $mhs['terlambat'].' tugas terlambat';
                                }
                                if (($mhs['hari'] ?? 0) > 0 && ($mhs['hari'] ?? 0) <= 3) {
                                    $indikator[] = 'Aktif hanya '.$mhs['hari'].' hari';
                                }
                                if (($mhs['materi'] ?? 0) === 0) {
                                    $indikator[] = 'Belum membuka materi';
                                }
                                if ($indikator === []) {
                                    $indikator[] = 'Perlu tinjauan manual';
                                }
                                $detailId = 'ews-detail-'.$no;
                            @endphp
                            <tr class="hover:bg-slate-50 align-top cursor-pointer" onclick="toggleEwsDetail('{{ $detailId }}', this)">
                                <td class="px-3 py-3 text-center text-slate-500">{{ $no + 1 }}</td>
                                <td class="px-3 py-3">
                                    <p class="font-medium text-navy whitespace-nowrap">{{ $mhs['nama'] }}</p>
                                    <p class="text-[11px] text-slate-500 font-mono">{{ $mhs['nim'] }}</p>
                                </td>
                                <td class="px-3 py-3 text-xs text-slate-600">{{ $mhs['kelas'] }}</td>
                                <td class="px-3 py-3 text-right font-semibold text-slate-700 whitespace-nowrap">
                                    {{ $mhs['engagement'] === null ? '—' : round($mhs['engagement'] * 100).'%' }}
                                </td>
                                <td class="px-3 py-3 text-right text-slate-700 whitespace-nowrap">
                                    {{ $mhs['risk'] === null ? '—' : number_format($mhs['risk'] * 100, 1, ',', '.').'%' }}
                                </td>
                                <td class="px-3 py-3">
                                    <span @class([
                                        'inline-flex items-center gap-1.5 text-[11px] rounded-full border px-2.5 py-1 whitespace-nowrap font-medium',
                                        $warnaEws[$mhs['ews']['warna']] ?? 'bg-slate-100 text-slate-600 border-slate-200',
                                    ])>
                                        <span @class(['w-1.5 h-1.5 rounded-full', $dotEws[$mhs['ews']['warna']] ?? 'bg-slate-400'])></span>
                                        {{ $mhs['ews']['label'] }}
                                    </span>
                                </td>
                                <td class="px-3 py-3">
                                    <div class="flex flex-wrap gap-1.5">
                                        @foreach (array_slice($indikator, 0, 2) as $item)
                                            <span class="inline-flex text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-600 border border-slate-200">
                                                {{ $item }}
                                            </span>
                                        @endforeach
                                        @if (count($indikator) > 2)
                                            <span class="inline-flex text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-500 border border-slate-200">+{{ count($indikator) - 2 }}</span>
                                        @endif
                                    </div>
                                </td>
                                <td class="px-3 py-3 text-center">
                                    <button type="button" class="text-slate-400 hover:text-royal transition-colors" aria-label="Lihat detail indikator">
                                        <i class="fa-solid fa-chevron-down text-xs ews-detail-icon"></i>
                                    </button>
                                </td>
                            </tr>
                            <tr id="{{ $detailId }}" class="hidden bg-slate-50/70">
                                <td colspan="8" class="px-4 py-4">
                                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                                        <div class="rounded-xl border border-slate-200 bg-white p-4">
                                            <p class="text-[11px] uppercase tracking-wider text-slate-500 mb-2">Ringkasan Aktivitas</p>
                                            <dl class="space-y-1.5 text-xs text-slate-600">
                                                <div class="flex justify-between"><dt>Akses course</dt><dd class="font-semibold text-navy">{{ number_format($mhs['course'] ?? 0, 0, ',', '.') }}</dd></div>
                                                <div class="flex justify-between"><dt>Akses materi</dt><dd class="font-semibold text-navy">{{ number_format($mhs['materi'] ?? 0, 0, ',', '.') }}</dd></div>
                                                <div class="flex justify-between"><dt>Forum</dt><dd class="font-semibold text-navy">{{ number_format($mhs['forum'] ?? 0, 0, ',', '.') }}</dd></div>
                                                <div class="flex justify-between"><dt>Hari aktif</dt><dd class="font-semibold text-navy">{{ number_format($mhs['hari'] ?? 0, 0, ',', '.') }}</dd></div>
                                            </dl>
                                        </div>
                                        <div class="rounded-xl border border-slate-200 bg-white p-4">
                                            <p class="text-[11px] uppercase tracking-wider text-slate-500 mb-2">Tugas & Analitik</p>
                                            <dl class="space-y-1.5 text-xs text-slate-600">
                                                <div class="flex justify-between"><dt>Submission</dt><dd class="font-semibold text-navy">{{ number_format($mhs['submission'] ?? 0, 0, ',', '.') }}</dd></div>
                                                <div class="flex justify-between"><dt>Tepat waktu</dt><dd class="font-semibold text-emerald-600">{{ $mhs['tepat'] ?? 0 }}</dd></div>
                                                <div class="flex justify-between"><dt>Terlambat</dt><dd class="font-semibold text-amber-600">{{ $mhs['terlambat'] ?? 0 }}</dd></div>
                                                <div class="flex justify-between"><dt>Klaster</dt><dd class="font-semibold text-navy">{{ $mhs['klaster'] ?? 'Belum dihitung' }}</dd></div>
                                            </dl>
                                        </div>
                                        <div class="rounded-xl border border-slate-200 bg-white p-4">
                                            <p class="text-[11px] uppercase tracking-wider text-slate-500 mb-2">Indikator yang Terlihat</p>
                                            <div class="flex flex-wrap gap-1.5">
                                                @foreach ($indikator as $item)
                                                    <span class="inline-flex text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-600 border border-slate-200">{{ $item }}</span>
                                                @endforeach
                                            </div>
                                            <p class="text-[11px] text-slate-500 mt-3 leading-relaxed">
                                                Ini ringkasan sinyal dari data yang tersedia. Insight model penuh (FR-19) akan menampilkan breakdown komponen risiko saat terhubung.
                                            </p>
                                        </div>
                                    </div>
                                </td>
                            </tr>
                        @endforeach
                    </tbody>
                </table>
            </div>
        @endif
    </div>
@endif

<script>
    function toggleEwsDetail(id, row) {
        const detail = document.getElementById(id);
        if (!detail) return;
        const icon = row.querySelector('.ews-detail-icon');
        const hidden = detail.classList.toggle('hidden');
        if (icon) {
            icon.classList.toggle('fa-chevron-down', hidden);
            icon.classList.toggle('fa-chevron-up', !hidden);
        }
    }
</script>
