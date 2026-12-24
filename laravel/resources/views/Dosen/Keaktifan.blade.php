{{--
    Tab "Keaktifan" (pengguna Dosen).

    Satu baris satu mahasiswa, kolom berisi angka aktivitas dari log LMS
    (lihat App\Services\StatistikKeaktifan untuk pemetaan konteksnya).

    Dua hal yang sengaja dinyatakan terbuka di halaman ini, karena keduanya
    sering disalahpahami sebagai "mahasiswanya yang bermasalah": kolom
    Forum (log yang diimpor tidak memuat event post forum) dan kolom Status
    EWS (dihitung dari ambang Dosen yang tersimpan, FR-17).

    Bagian ini berada di dalam <div id="content-keaktifan"> milik cangkang
    Dosen/Dashboard.blade.php; jangan menambah div pembungkus dengan id
    sendiri karena id-nya jadi dua dan tab bisa gagal terbuka.
--}}

@php
    /** @var array<string, mixed> $keaktifan */
    $keaktifan = $keaktifan ?? [];

    $warnaEws = [
        'merah' => 'bg-white text-slate-700 border-rose-500',
        'kuning' => 'bg-white text-slate-700 border-amber-500',
        'hijau' => 'bg-white text-slate-700 border-emerald-500',
        'abu' => 'bg-white text-slate-700 border-slate-400',
    ];

    $jumlahKelas = count($keaktifan['kelas'] ?? []);
@endphp

<div class="flex flex-wrap items-start justify-between gap-3">
    <div>
        <h2 class="text-xl font-bold text-navy">Detail Keaktifan Mahasiswa</h2>
        <p class="text-xs text-slate-500 mt-0.5">
            Angka aktivitas diambil dari log LMS dalam rentang yang dipilih.
            Tepat waktu berarti tugas dikumpulkan paling lambat 7 hari setelah tugas dibuat.
        </p>
    </div>
    <div class="text-[11px] text-slate-500 bg-white border border-slate-200 rounded-xl px-3 py-2">
        <i class="fa-regular fa-clock mr-1"></i>
        Terakhir dihitung:
        <span class="font-semibold text-navy">
            {{ !empty($keaktifan['terakhirDihitung']) ? date('d/m/Y H:i', strtotime($keaktifan['terakhirDihitung'])) : 'Belum ada' }}
        </span>
    </div>
</div>

@include('components.analitik.status-layanan')

{{-- -------------------------------------------------- filter --}}
<form method="GET" class="flex flex-wrap items-end gap-3">
    <input type="hidden" name="tab" value="keaktifan">

    <div class="min-w-[210px]">
        <label for="aktif-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Mata Kuliah</label>
        <select id="aktif-mk" name="mata_kuliah" onchange="this.form.submit()"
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
        <label for="aktif-jenis" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Jenis Kelas</label>
        <select id="aktif-jenis" name="jenis" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanJenis'] ?? [] as $jenis)
                <option value="{{ $jenis }}" @selected(($keaktifan['filter']['jenis'] ?? null) === $jenis)>{{ $jenis }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[210px]">
        <label for="aktif-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Kelas</label>
        <select id="aktif-kelas" name="kelas_id" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanKelas'] ?? [] as $k)
                <option value="{{ $k['id'] }}" @selected((int) ($keaktifan['filter']['kelas_id'] ?? 0) === (int) $k['id'])>
                    {{ $k['label'] }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[150px]">
        <label for="aktif-dari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Dari</label>
        <input id="aktif-dari" type="date" name="dari" value="{{ $keaktifan['rentang']['dari'] ?? '' }}"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <div class="min-w-[150px]">
        <label for="aktif-sampai" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Sampai</label>
        <input id="aktif-sampai" type="date" name="sampai" value="{{ $keaktifan['rentang']['sampai'] ?? '' }}"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <div class="min-w-[180px]">
        <label for="aktif-cari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Cari</label>
        <input id="aktif-cari" type="search" name="q" value="{{ $keaktifan['filter']['q'] ?? '' }}"
            placeholder="Nama atau NIM"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy placeholder:text-slate-400 focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <button type="submit" class="px-5 py-2.5 rounded-xl bg-royal hover:bg-navy text-white text-sm font-semibold transition-all">
        <i class="fa-solid fa-filter mr-1.5"></i>Terapkan
    </button>

    @if (($keaktifan['filter']['mata_kuliah'] ?? null) || ($keaktifan['filter']['jenis'] ?? null)
        || ($keaktifan['filter']['kelas_id'] ?? null) || ($keaktifan['filter']['q'] ?? null)
        || ! ($keaktifan['rentang']['bawaan'] ?? true))
        <a href="{{ route('dosen.dashboard', ['tab' => 'keaktifan']) }}"
            class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-navy transition-all">
            Reset ke rentang semester
        </a>
    @endif
</form>

{{-- -------------------------------------------------- ringkasan --}}
@if (! ($keaktifan['kosong'] ?? true))
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <p class="text-[11px] uppercase tracking-wider text-slate-500">Mahasiswa</p>
        <p class="text-2xl font-bold text-navy mt-1">{{ number_format($keaktifan['ringkasan']['mahasiswa'], 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">{{ $jumlahKelas }} kelas · {{ $keaktifan['rentang']['label'] }}</p>
        </div>
    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <p class="text-[11px] uppercase tracking-wider text-slate-500">Pengumpulan tugas</p>
        <p class="text-2xl font-bold text-navy mt-1">{{ number_format($keaktifan['ringkasan']['submission'], 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">
            <span>{{ $keaktifan['ringkasan']['tepat'] }} tepat waktu</span>,
            <span>{{ $keaktifan['ringkasan']['terlambat'] }} terlambat</span>
            </p>
        </div>
    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <p class="text-[11px] uppercase tracking-wider text-slate-500">Rata-rata engagement</p>
        <p class="text-2xl font-bold text-navy mt-1">
                {{ $keaktifan['ringkasan']['rataEngagement'] === null ? '—' : round($keaktifan['ringkasan']['rataEngagement'] * 100).'%' }}
            </p>
        <p class="text-[11px] text-slate-500 mt-0.5">Dari layanan analytics</p>
        </div>
    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <p class="text-[11px] uppercase tracking-wider text-slate-500">Status EWS</p>
        <p class="text-2xl font-bold text-navy mt-1">
            <span>{{ $keaktifan['ringkasan']['ews']['high'] ?? 0 }}</span>
            <span class="text-base">/</span>
            <span>{{ $keaktifan['ringkasan']['ews']['medium'] ?? 0 }}</span>
            <span class="text-base">/</span>
            <span>{{ $keaktifan['ringkasan']['ews']['low'] ?? 0 }}</span>
            </p>
        <p class="text-[11px] text-slate-500 mt-0.5">At-Risk / Perhatian / Aman</p>
        </div>
    </div>
@endif

{{-- -------------------------------------------------- tabel --}}
@if ($keaktifan['kosong'] ?? true)
    <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
        <i class="fa-solid fa-table-list mb-2 text-3xl"></i>
        <p class="text-sm">Tidak ada data keaktifan untuk pilihan ini.</p>
        <p class="text-xs mt-1">
            @if (($keaktifan['filter']['q'] ?? null) || ($keaktifan['filter']['kelas_id'] ?? null))
                Coba kosongkan pencarian, atau kembalikan filter kelas ke "Semua".
            @else
                Dosen ini belum punya kelas yang boleh dibuka, atau kelasnya belum berisi mahasiswa.
            @endif
        </p>
    </div>
@else
    <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <div class="overflow-x-auto">
            <table class="w-full text-sm text-slate-700">
                <thead class="text-left text-[11px] uppercase tracking-wider text-slate-500 bg-slate-50">
                    <tr>
                        <th class="px-3 py-3 font-medium text-center">No</th>
                        <th class="px-3 py-3 font-medium">NIM</th>
                        <th class="px-3 py-3 font-medium">Nama</th>
                        <th class="px-3 py-3 font-medium">Kelas</th>
                        <th class="px-3 py-3 font-medium text-right" title="Event dengan konteks Course: membuka halaman mata kuliah dan seksi">Akses Course</th>
                        <th class="px-3 py-3 font-medium text-right" title="Event modul isi: File, URL, Page, Folder, Subsection, Text and media area">Akses Materi</th>
                        <th class="px-3 py-3 font-medium text-right" title="Event dengan konteks Forum. Log yang diimpor tidak memuat event post forum, jadi angka ini tidak bisa dipakai menilai mahasiswa">Forum</th>
                        <th class="px-3 py-3 font-medium text-right" title="Jumlah pengumpulan tugas">Submission</th>
                        <th class="px-3 py-3 font-medium text-right" title="Dikumpulkan paling lambat 7 hari setelah tugas dibuat">Tepat waktu</th>
                        <th class="px-3 py-3 font-medium text-right" title="Dikumpulkan setelah tenggat">Terlambat</th>
                        <th class="px-3 py-3 font-medium">Klaster</th>
                        <th class="px-3 py-3 font-medium text-right" title="Skor risiko dari 0% sampai 100%">Risiko</th>
                        <th class="px-3 py-3 font-medium">Status EWS</th>
                        <th class="px-3 py-3 font-medium text-right">Engagement</th>
                        <th class="px-3 py-3 font-medium text-center">Detail</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-200">
                    @foreach ($keaktifan['baris'] as $no => $mhs)
                        @php $detailId = 'aktif-detail-'.$no; @endphp
                        <tr @class([
                            'hover:bg-slate-50 cursor-pointer',
                            'bg-rose-50' => $mhs['course'] + $mhs['materi'] + $mhs['submission'] === 0,
                        ]) onclick="toggleAktifDetail('{{ $detailId }}', this)">
                            <td class="px-3 py-2.5 text-center text-slate-700">{{ $no + 1 }}</td>
                            <td class="px-3 py-2.5 font-mono text-[11px] text-slate-700 whitespace-nowrap">{{ $mhs['nim'] }}</td>
                            <td class="px-3 py-2.5 text-slate-700 whitespace-nowrap">{{ $mhs['nama'] }}</td>
                            <td class="px-3 py-2.5 text-slate-700 text-xs">{{ $mhs['kelas'] }}</td>
                            <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($mhs['course'], 0, ',', '.') }}</td>
                            <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($mhs['materi'], 0, ',', '.') }}</td>
                            <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($mhs['forum'], 0, ',', '.') }}</td>
                            <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($mhs['submission'], 0, ',', '.') }}</td>
                            <td class="px-3 py-2.5 text-right text-emerald-600">{{ $mhs['tepat'] }}</td>
                            <td @class([
                                'px-3 py-2.5 text-right',
                                'text-amber-600' => $mhs['terlambat'] > 0,
                                'text-slate-700' => $mhs['terlambat'] === 0,
                            ])>{{ $mhs['terlambat'] }}</td>
                            <td class="px-3 py-2.5 text-slate-700 whitespace-nowrap">{{ $mhs['klaster'] ?? 'Belum dihitung' }}</td>
                            <td class="px-3 py-2.5 text-right text-slate-700">
                                {{ $mhs['risk'] === null ? '—' : number_format($mhs['risk'] * 100, 1, ',', '.').'%' }}
                            </td>
                            <td class="px-3 py-2.5">
                                <span @class([
                                    'text-[11px] rounded-full border px-2 py-0.5 whitespace-nowrap',
                                    $warnaEws[$mhs['ews']['warna']],
                                ])>{{ $mhs['ews']['label'] }}</span>
                            </td>
                            <td class="px-3 py-2.5 text-right font-semibold text-slate-700">
                                {{ $mhs['engagement'] === null ? '—' : round($mhs['engagement'] * 100).'%' }}
                            </td>
                            <td class="px-3 py-2.5 text-center">
                                <button type="button" class="text-slate-400 hover:text-royal transition-colors" aria-label="Lihat detail">
                                    <i class="fa-solid fa-chevron-down text-xs aktif-detail-icon"></i>
                                </button>
                            </td>
                        </tr>
                        <tr id="{{ $detailId }}" class="hidden bg-slate-50/70">
                            <td colspan="15" class="px-4 py-4">
                                @php
                                    $komponen = is_array($mhs['komponen'] ?? null) ? $mhs['komponen'] : [];
                                    $labelKomponen = [
                                        'frekuensi' => 'Frekuensi aktivitas',
                                        'konsistensi' => 'Konsistensi hari aktif',
                                        'tugas' => 'Pengumpulan tugas',
                                        'variasi' => 'Variasi aktivitas',
                                    ];
                                    $adaKomponen = collect($labelKomponen)->keys()->some(fn ($k) => array_key_exists($k, $komponen));
                                @endphp
                                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-4xl">
                                    <div class="rounded-xl border border-slate-200 bg-white p-4">
                                        <p class="text-[11px] uppercase tracking-wider text-slate-500 mb-2">Insight Risiko (FR-19)</p>
                                        @if ($adaKomponen)
                                            <div class="space-y-2.5">
                                                @foreach ($labelKomponen as $kunci => $label)
                                                    @php
                                                        $nilaiKomponen = isset($komponen[$kunci]) ? max(0, min(1, (float) $komponen[$kunci])) : null;
                                                        $persenKomponen = $nilaiKomponen === null ? null : round($nilaiKomponen * 100);
                                                    @endphp
                                                    <div>
                                                        <div class="flex justify-between text-[11px] mb-1">
                                                            <span class="text-slate-600">{{ $label }}</span>
                                                            <span @class([
                                                                'font-semibold',
                                                                'text-emerald-600' => $persenKomponen !== null && $persenKomponen >= 70,
                                                                'text-amber-600' => $persenKomponen !== null && $persenKomponen >= 40 && $persenKomponen < 70,
                                                                'text-rose-600' => $persenKomponen !== null && $persenKomponen < 40,
                                                                'text-slate-400' => $persenKomponen === null,
                                                            ])>{{ $persenKomponen === null ? '—' : $persenKomponen.'%' }}</span>
                                                        </div>
                                                        <div class="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                                                            <div @class([
                                                                'h-full rounded-full',
                                                                'bg-emerald-500' => $persenKomponen !== null && $persenKomponen >= 70,
                                                                'bg-amber-500' => $persenKomponen !== null && $persenKomponen >= 40 && $persenKomponen < 70,
                                                                'bg-rose-500' => $persenKomponen !== null && $persenKomponen < 40,
                                                                'bg-slate-300' => $persenKomponen === null,
                                                            ]) style="width: {{ $persenKomponen ?? 0 }}%"></div>
                                                        </div>
                                                    </div>
                                                @endforeach
                                            </div>
                                        @else
                                            <p class="text-xs text-slate-500">Breakdown komponen model belum tersedia untuk mahasiswa ini.</p>
                                        @endif
                                    </div>
                                    <div class="rounded-xl border border-slate-200 bg-white p-4">
                                        <p class="text-[11px] uppercase tracking-wider text-slate-500 mb-2">Ringkasan</p>
                                        <dl class="space-y-1.5 text-xs text-slate-600">
                                            <div class="flex justify-between"><dt>Klaster</dt><dd class="font-semibold text-navy">{{ $mhs['klaster'] ?? 'Belum dihitung' }}</dd></div>
                                            <div class="flex justify-between"><dt>Status EWS</dt><dd class="font-semibold text-navy">{{ $mhs['ews']['label'] ?? '—' }}</dd></div>
                                            <div class="flex justify-between"><dt>Engagement</dt><dd class="font-semibold text-navy">{{ $mhs['engagement'] === null ? '—' : round($mhs['engagement'] * 100).'%' }}</dd></div>
                                            <div class="flex justify-between"><dt>Risiko</dt><dd class="font-semibold text-navy">{{ $mhs['risk'] === null ? '—' : number_format($mhs['risk'] * 100, 1, ',', '.').'%' }}</dd></div>
                                        </dl>
                                    </div>
                                </div>
                            </td>
                        </tr>
                    @endforeach
                </tbody>
            </table>
        </div>
    </div>

    {{-- -------------------------------------------------- catatan --}}
    <div class="grid gap-3 lg:grid-cols-2">
        <div class="rounded-xl border border-slate-200 bg-white shadow-sm px-4 py-3 text-[11px] text-slate-600 flex items-start gap-2">
            <i class="fa-solid fa-circle-info mt-0.5 text-slate-400"></i>
            <span>
                <strong class="text-navy">Kolom Forum tidak bisa dinilai.</strong>
                Log LMS yang diimpor tidak memuat event post forum sama sekali; yang
                tercatat hanya beberapa baris "Course module viewed" pada konteks Forum.
                Angka yang kecil di sana adalah keterbatasan ekspor log, bukan bukti mahasiswa tidak berdiskusi.
            </span>
        </div>
        <div class="rounded-xl border border-slate-200 bg-white shadow-sm px-4 py-3 text-[11px] text-slate-600 flex items-start gap-2">
            <i class="fa-solid fa-circle-info mt-0.5 text-slate-400"></i>
            <span>
                <strong class="text-navy">Status EWS memakai ambang resmi.</strong>
                Status dihitung ulang dari skor risiko layanan analytics (At-Risk / Perhatian / Aman)
                memakai ambang Dosen yang tersimpan di tabel <span class="font-mono">ews_thresholds</span>.
                Admin dapat mengubah ambang itu melalui menu Ambang EWS di panel Admin.
            </span>
        </div>
    </div>

    <script>
        function toggleAktifDetail(id, row) {
            const detail = document.getElementById(id);
            if (!detail) return;
            const icon = row.querySelector('.aktif-detail-icon');
            const hidden = detail.classList.toggle('hidden');
            if (icon) {
                icon.classList.toggle('fa-chevron-down', hidden);
                icon.classList.toggle('fa-chevron-up', !hidden);
            }
        }
    </script>
@endif
