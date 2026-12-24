{{--
    Sub-tab "Pengumpulan Tugas" di dalam menu Mahasiswa Kaprodi (read-only).

    Sumber data sama dengan Dosen/PengumpulanTugas (App\Services\RekapTugas),
    tetapi untuk Kaprodi sengaja tanpa pratinjau pesan/pengingat: Kaprodi
    hanya memantau, tindak lanjut tetap dilakukan dosen pengampu.

    Pembungkus `id="content-mahasiswa"` milik Kaprodi/Dashboard.blade.php;
    partial ini tidak boleh menambah div dengan id tab.
--}}
@php
    /** @var array<string, mixed> $rekapTugasKaprodi */
    $rekapTugas = $rekapTugasKaprodi ?? [];

    $gayaSel = [
        App\Services\RekapTugas::TEPAT_WAKTU => 'bg-emerald-500',
        App\Services\RekapTugas::TERLAMBAT => 'bg-amber-400',
        App\Services\RekapTugas::TIDAK_MENGUMPULKAN => 'bg-rose-500',
        App\Services\RekapTugas::TANPA_TUGAS => 'bg-slate-100',
    ];

    $judulSel = [
        App\Services\RekapTugas::TEPAT_WAKTU => 'Tepat waktu',
        App\Services\RekapTugas::TERLAMBAT => 'Terlambat',
        App\Services\RekapTugas::TIDAK_MENGUMPULKAN => 'Tidak mengumpulkan',
        App\Services\RekapTugas::TANPA_TUGAS => 'Tidak ada tugas minggu ini',
    ];

    $filterTugas = $rekapTugas['filter'] ?? [];
    $mkDipilih = (string) ($filterTugas['mata_kuliah'] ?? '');
    $jenisDipilih = (string) ($filterTugas['jenis'] ?? '');
    $kelasDipilih = (string) ($filterTugas['kelas_id'] ?? '');
    $qDipilih = (string) ($filterTugas['q'] ?? '');
    $adaFilterTugas = $mkDipilih !== '' || $jenisDipilih !== '' || $kelasDipilih !== '' || $qDipilih !== '';

    $opsiKelasTugas = $kaprodiData['kelasOptions'] ?? [];
    $opsiJenisTugas = collect($opsiKelasTugas)->pluck('jenis_kelas')->filter()->unique()->sort()->values();
    $tautanResetTugas = route('kaprodi.dashboard', ['tab' => 'mahasiswa', 'bagian' => 'tugas']);
@endphp

<div class="flex flex-wrap items-end justify-between gap-4">
    <div>
        <h2 class="text-2xl font-extrabold text-[#0B1B3D]">Pengumpulan Tugas Mahasiswa</h2>
        <p class="text-sm text-royal mt-1">
            Pantau ketepatan pengumpulan tugas mahasiswa lintas kelas dan mata kuliah pada program studi Anda.
        </p>
        <p class="text-[11px] text-slate-500 mt-1">
            Tepat waktu berarti tugas dikumpulkan paling lambat 7 hari setelah tugas dibuat.
            Arahkan kursor ke kotak untuk melihat rincian tugasnya.
        </p>
    </div>
</div>

{{-- -------------------------------------------------- filter --}}
<form method="GET" id="filterTugasKaprodi" data-filter-kelas
    class="rounded-2xl bg-white border border-slate-200 p-4 shadow-sm flex flex-wrap items-end gap-3">
    <input type="hidden" name="tab" value="mahasiswa">
    <input type="hidden" name="bagian" value="tugas">

    <div class="min-w-[210px] flex-1">
        <label for="tugas-kaprodi-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Mata Kuliah</label>
        <select id="tugas-kaprodi-mk" name="mata_kuliah" data-field="mk"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua mata kuliah</option>
            @foreach ($kaprodiData['mataKuliahOptions'] ?? [] as $mk)
                <option value="{{ $mk->kode }}" @selected($mkDipilih === $mk->kode)>
                    {{ $mk->kode }} - {{ $mk->nama }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[140px]">
        <label for="tugas-kaprodi-jenis" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Jenis</label>
        <select id="tugas-kaprodi-jenis" name="jenis" data-field="jenis"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua jenis</option>
            @foreach ($opsiJenisTugas as $jenis)
                <option value="{{ $jenis }}" @selected($jenisDipilih === $jenis)>{{ $jenis }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[210px] flex-1">
        <label for="tugas-kaprodi-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Kelas</label>
        <select id="tugas-kaprodi-kelas" name="kelas_id" data-field="kelas"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            <option value="">Semua kelas</option>
            @foreach ($opsiKelasTugas as $k)
                <option value="{{ $k->id }}"
                    data-mk="{{ $k->mataKuliah?->kode }}"
                    data-jenis="{{ $k->jenis_kelas }}"
                    @selected($kelasDipilih === (string) $k->id)>
                    {{ $k->label() }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[200px] flex-1">
        <label for="tugas-kaprodi-cari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Cari mahasiswa</label>
        <input id="tugas-kaprodi-cari" type="search" name="q" value="{{ $qDipilih }}"
            placeholder="Nama atau NIM"
            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-royal focus:outline-none">
    </div>

    <button type="submit" class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
        <i class="fa-solid fa-magnifying-glass mr-1.5"></i>Cari
    </button>

    @if ($adaFilterTugas)
        <a href="{{ $tautanResetTugas }}"
            class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">Reset</a>
    @endif
</form>

{{-- -------------------------------------------------- legenda --}}
<div class="flex flex-wrap items-center gap-4 text-[11px] text-slate-500">
    <span class="flex items-center gap-1.5">
        <span class="w-3 h-3 rounded bg-emerald-500"></span> Tepat waktu
    </span>
    <span class="flex items-center gap-1.5">
        <span class="w-3 h-3 rounded bg-amber-400"></span> Terlambat
    </span>
    <span class="flex items-center gap-1.5">
        <span class="w-3 h-3 rounded bg-rose-500"></span> Tidak mengumpulkan
    </span>
    <span class="flex items-center gap-1.5">
        <span class="w-3 h-3 rounded bg-slate-100 border border-slate-300"></span> Tidak ada tugas
    </span>

    @if (! ($rekapTugas['kosong'] ?? true))
        <span class="ml-auto text-slate-500">
            {{ number_format($rekapTugas['ringkasan']['tugas'], 0, ',', '.') }} tugas &middot;
            {{ $rekapTugas['jumlahMahasiswa'] ?? count($rekapTugas['baris']) }} mahasiswa &middot;
            {{ $rekapTugas['ringkasan']['tepat'] }} tepat waktu,
            {{ $rekapTugas['ringkasan']['terlambat'] }} terlambat,
            {{ $rekapTugas['ringkasan']['tidak'] }} tidak mengumpulkan
        </span>
    @endif
</div>

@if (! ($rekapTugas['kosong'] ?? true) && ($rekapTugas['jumlahMahasiswa'] ?? 0) > count($rekapTugas['baris']))
    <div class="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-xs text-amber-700 flex items-start gap-2">
        <i class="fa-solid fa-circle-info mt-0.5"></i>
        <span>
            Menampilkan {{ count($rekapTugas['baris']) }} dari {{ $rekapTugas['jumlahMahasiswa'] }} mahasiswa,
            dimulai dari yang paling banyak menunggak. Saring per kelas atau pakai pencarian untuk melihat sisanya.
        </span>
    </div>
@endif

@if ($rekapTugas['kosong'] ?? true)
    <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
        <i class="fa-solid fa-inbox mb-2 text-3xl"></i>
        <p class="text-sm">Belum ada data pengumpulan tugas untuk pilihan ini.</p>
        <p class="text-xs mt-1">
            Hanya tugas yang namanya menyebut kelas yang ditampilkan, dan tugas harus punya catatan
            "dibuat" di log LMS agar tenggatnya bisa dihitung.
        </p>
    </div>
@else
    {{-- -------------------------------------------------- matriks --}}
    <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <div class="overflow-x-auto">
            <table class="text-xs border-collapse text-slate-700">
                <thead>
                    <tr class="bg-slate-50">
                        <th class="sticky left-0 z-20 bg-slate-50 px-4 py-2 text-left font-medium text-navy whitespace-nowrap">
                            Nama / NIM
                        </th>
                        @foreach ($rekapTugas['minggu'] as $minggu)
                            <th class="px-1 py-2 text-center font-medium text-navy whitespace-nowrap"
                                title="{{ $minggu['mulai'] }} · {{ $minggu['tugas'] }} tugas jatuh tempo">
                                <span class="block">{{ $minggu['label'] }}</span>
                                <span class="block text-[10px] font-normal text-slate-500">{{ date('d/m', strtotime($minggu['mulai'])) }}</span>
                            </th>
                        @endforeach
                        <th class="px-3 py-2 text-center font-medium text-navy whitespace-nowrap">Total</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-200">
                    @foreach ($rekapTugas['baris'] as $mhs)
                        <tr class="hover:bg-slate-50">
                            <td class="sticky left-0 z-10 bg-white px-4 py-2 whitespace-nowrap">
                                <span class="font-medium text-navy">{{ $mhs['nama'] }}</span>
                                <span class="block font-mono text-[10px] text-slate-500">{{ $mhs['nim'] }}</span>
                            </td>

                            @foreach ($rekapTugas['minggu'] as $minggu)
                                @php
                                    $sel = $mhs['sel'][$minggu['minggu']] ?? ['status' => App\Services\RekapTugas::TANPA_TUGAS, 'detail' => []];
                                    $terkumpul = count(array_filter(
                                        $sel['detail'],
                                        fn ($d) => $d['status'] !== App\Services\RekapTugas::TIDAK_MENGUMPULKAN
                                    ));
                                    $judul = $judulSel[$sel['status']].' - '.$minggu['label']."\n";
                                    foreach ($sel['detail'] as $d) {
                                        $keterangan = $d['waktu'] === 'tidak mengumpulkan'
                                            ? 'tenggat '.date('d/m/Y', strtotime($d['tenggat']))
                                            : date('d/m H:i', strtotime($d['waktu']));
                                        $judul .= '- '.$d['nama'].': '.$judulSel[$d['status']].' ('.$keterangan.")\n";
                                    }
                                @endphp
                                <td class="px-1 py-1 text-center">
                                    <span class="inline-flex items-center justify-center w-7 h-7 rounded-md {{ $gayaSel[$sel['status']] }} text-[11px] font-semibold text-navy"
                                        title="{{ trim($judul) }}">
                                        {{ $sel['status'] === App\Services\RekapTugas::TANPA_TUGAS ? '' : $terkumpul }}
                                    </span>
                                </td>
                            @endforeach

                            <td class="px-3 py-2 text-center whitespace-nowrap">
                                <span class="text-emerald-600">{{ $mhs['tepat'] }}</span>
                                <span class="text-slate-400">/</span>
                                <span class="text-amber-600">{{ $mhs['terlambat'] }}</span>
                                <span class="text-slate-400">/</span>
                                <span class="text-rose-600">{{ $mhs['tidak'] }}</span>
                            </td>
                        </tr>
                    @endforeach
                </tbody>
            </table>
        </div>
    </div>

    {{-- Pengingat bersifat informatif dan read-only: Kaprodi tidak mengirim
         pesan atau mengubah tindak lanjut dari tab ini. --}}
    <div class="rounded-2xl border border-slate-200 bg-white px-5 py-4 text-xs text-slate-600 shadow-sm flex items-start gap-2">
        <i class="fa-solid fa-circle-info text-slate-400 mt-0.5"></i>
        <p>
            Rekap ini hanya untuk dipantau. Pengingat dan tindak lanjut kepada mahasiswa dilakukan oleh
            dosen pengampu melalui dashboard dosen.
        </p>
    </div>
@endif
