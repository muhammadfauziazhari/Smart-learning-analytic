@extends('layouts.kaprodi')

@section('title', 'Dashboard Kaprodi - EduTrack')
@section('page-title', 'Dashboard')
@section('sidebar-active', $tabAktif ?? 'dashboard')

@section('content')
    <!-- Konten: DASHBOARD -->
    <div id="content-dashboard" @class([
        'tab-content space-y-6 rounded-3xl bg-ivory p-5 lg:p-7',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'dashboard',
    ])>
        @php
            $engPersen = $ringkasan['rataEngagement'] === null ? null : round($ringkasan['rataEngagement'] * 100);
            $risikoTinggi = (int) ($kaprodiData['ews']['high'] ?? 0);
            $risikoPersen = ($ringkasan['mahasiswaUnik'] ?? 0) > 0
                ? round(($risikoTinggi / $ringkasan['mahasiswaUnik']) * 100)
                : 0;
            $filterAktif = $kaprodiData['filter'] ?? [];
            $adaFilter = filled($filterAktif['semester'] ?? null)
                || filled($filterAktif['mata_kuliah'] ?? null)
                || filled($filterAktif['kelas_id'] ?? null)
                || filled($filterAktif['periode'] ?? null);
        @endphp

        {{-- ------------------------------------------------ sapaan --}}
        <div class="flex flex-wrap items-start justify-between gap-4">
            <div>
                <h2 class="text-2xl font-extrabold text-[#0B1B3D]">
                    Halo, {{ auth()->user()?->nama ?? 'Kaprodi' }}
                </h2>
                <p class="text-sm text-royal mt-1">
                    Berikut adalah ringkasan aktivitas pembelajaran mahasiswa program studi Anda.
                </p>
                <p class="text-[11px] text-slate-500 mt-1">
                    Mencakup seluruh kelas pada program studi yang boleh Anda lihat.
                    Analisis memakai satu semester penuh, sesuai dasar kalibrasi skor.
                </p>
            </div>
            <div class="flex items-center gap-2 rounded-xl bg-white border border-slate-200 px-4 py-2 text-xs font-medium text-slate-600 shadow-sm">
                <i class="fa-regular fa-calendar text-slate-400"></i>
                {{ now()->translatedFormat('l, d F Y') }}
            </div>
        </div>

        @include('components.analitik.status-layanan')

        {{-- ------------------------------------------------ filter kelas --}}
        <form method="GET" class="rounded-2xl bg-white border border-slate-200 p-4 shadow-sm flex flex-wrap items-end gap-3" id="filterKelas" data-filter-kelas>
            <input type="hidden" name="tab" value="{{ $tabAktif ?? 'dashboard' }}">

            <div class="min-w-[150px] flex-1">
                <label for="filter-semester" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                    Semester
                </label>
                <select id="filter-semester" name="semester" data-field="semester"
                    class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                    <option value="">Semua semester</option>
                    @foreach ($kaprodiData['semesterOptions'] as $semester)
                        <option value="{{ $semester }}" @selected((string) ($filterAktif['semester'] ?? '') === (string) $semester)>
                            Semester {{ $semester }}
                        </option>
                    @endforeach
                </select>
            </div>

            <div class="min-w-[220px] flex-1">
                <label for="filter-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                    Mata kuliah
                </label>
                <select id="filter-mk" name="mata_kuliah" data-field="mk"
                    class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                    <option value="">Semua mata kuliah</option>
                    @foreach ($kaprodiData['mataKuliahOptions'] as $mk)
                        <option value="{{ $mk->kode }}" @selected(($filterAktif['mata_kuliah'] ?? '') === $mk->kode)>
                            {{ $mk->kode }} - {{ $mk->nama }}
                        </option>
                    @endforeach
                </select>
            </div>

            <div class="min-w-[200px] flex-1">
                <label for="filter-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                    Kelas
                </label>
                <select id="filter-kelas" name="kelas_id" data-field="kelas"
                    class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                    <option value="">Semua kelas</option>
                    @foreach ($kaprodiData['kelasOptions'] as $kelasOption)
                        <option value="{{ $kelasOption->id }}"
                            data-mk="{{ $kelasOption->mataKuliah?->kode }}"
                            data-semester="{{ $kelasOption->semester }}"
                            @selected((string) ($filterAktif['kelas_id'] ?? '') === (string) $kelasOption->id)>
                            {{ $kelasOption->mataKuliah?->kode }} - {{ $kelasOption->nama }}
                        </option>
                    @endforeach
                </select>
            </div>

            <div class="min-w-[150px]">
                <label for="filter-periode" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                    Periode
                </label>
                <input id="filter-periode" type="text" name="periode" value="{{ $filterAktif['periode'] ?? '' }}"
                    placeholder="YYYY-MM"
                    class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
            </div>

            <button type="submit" class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
                <i class="fa-solid fa-filter mr-1.5"></i>Terapkan
            </button>

            @if ($adaFilter)
                <a href="{{ route('kaprodi.dashboard', ['tab' => $tabAktif ?? 'dashboard']) }}"
                    class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">
                    Reset
                </a>
            @endif
        </form>

        @if ($adaFilter)
            <div id="filter-results-notice" role="status" aria-live="polite"
                class="fixed right-4 top-20 z-[70] flex max-w-sm items-start gap-3 rounded-xl border border-blue-200 bg-white px-4 py-3 shadow-lg">
                <i class="fa-solid fa-circle-info mt-0.5 text-royal" aria-hidden="true"></i>
                <p class="text-sm text-slate-700">Menampilkan {{ count($kelas) }} kelas sesuai filter.</p>
                <button type="button" onclick="this.closest('#filter-results-notice').remove()"
                    class="ml-auto text-slate-400 transition-colors hover:text-slate-600"
                    aria-label="Tutup pemberitahuan">
                    <i class="fa-solid fa-xmark" aria-hidden="true"></i>
                </button>
            </div>
        @endif

        {{-- ------------------------------------------------ kartu ringkasan --}}
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {{-- Kelas dipantau (navy) --}}
            <div class="relative overflow-hidden rounded-2xl bg-[#0B1B3D] p-5 text-white shadow-md">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-full bg-white/20 flex items-center justify-center">
                        <i class="fa-solid fa-chalkboard-user"></i>
                    </div>
                    <p class="text-sm font-medium text-slate-200">Kelas dipantau</p>
                </div>
                <p class="text-4xl font-extrabold mt-3">
                    <span data-counter="{{ (int) $ringkasan['kelas'] }}"
                        data-counter-format="number"
                        aria-label="{{ number_format($ringkasan['kelas'], 0, ',', '.') }}">0</span>
                </p>
                <i class="fa-solid fa-chalkboard absolute -bottom-2 right-3 text-6xl text-white/5"></i>
            </div>

            {{-- Mahasiswa/i (biru) --}}
            <div class="relative overflow-hidden rounded-2xl bg-royal p-5 text-white shadow-md">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-full bg-white/20 flex items-center justify-center">
                        <i class="fa-solid fa-user-group"></i>
                    </div>
                    <p class="text-sm font-medium text-white/80">Mahasiswa/i</p>
                </div>
                <p class="text-4xl font-extrabold mt-3">
                    <span data-counter="{{ (int) $ringkasan['mahasiswaUnik'] }}"
                        data-counter-format="number"
                        aria-label="{{ number_format($ringkasan['mahasiswaUnik'], 0, ',', '.') }}">0</span>
                </p>
                <i class="fa-solid fa-users absolute -bottom-2 right-3 text-6xl text-white/10"></i>
            </div>

            {{-- Rata-rata engagement (amber) --}}
            <div class="relative overflow-hidden rounded-2xl bg-gradient-to-br from-amber to-[#D8942A] p-5 text-navy shadow-md">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-full bg-white/50 flex items-center justify-center">
                        <i class="fa-solid fa-chart-line"></i>
                    </div>
                    <p class="text-sm font-semibold">Rata-rata engagement</p>
                </div>
                <p class="text-4xl font-extrabold mt-3">
                    @if ($engPersen === null)
                        -
                    @else
                        <span data-counter="{{ (int) $engPersen }}"
                            data-counter-format="percent"
                            aria-label="{{ $engPersen }}%">0%</span>
                    @endif
                </p>
                <i class="fa-solid fa-arrow-trend-up absolute -bottom-2 right-3 text-6xl text-white/30"></i>
            </div>

            {{-- Risiko tinggi --}}
            <div @class([
                'relative overflow-hidden rounded-2xl p-5 shadow-md border',
                'bg-rose-50 border-rose-200 text-rose-700' => $risikoTinggi > 0,
                'bg-cream border-amber/40 text-navy' => $risikoTinggi <= 0,
            ])>
                <div class="flex items-center gap-3">
                    <div @class([
                        'w-11 h-11 rounded-full flex items-center justify-center text-white',
                        'bg-rose-500' => $risikoTinggi > 0,
                        'bg-royal' => $risikoTinggi <= 0,
                    ])>
                        <i class="fa-solid fa-triangle-exclamation"></i>
                    </div>
                    <p class="text-sm font-semibold">Risiko tinggi</p>
                </div>
                <p class="text-4xl font-extrabold mt-3">
                    <span data-counter="{{ $risikoTinggi }}"
                        data-counter-format="number"
                        aria-label="{{ number_format($risikoTinggi, 0, ',', '.') }}">0</span>
                    <span class="text-sm font-semibold opacity-70">mahasiswa</span>
                </p>
            </div>
        </div>

        {{-- ------------------------------------------------ donut + insight --}}
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {{-- Donut engagement --}}
            <section class="lg:col-span-2 rounded-2xl bg-white border border-slate-200 p-5 shadow-sm">
                <h3 class="text-sm font-bold text-[#0B1B3D]">Ringkasan Engagement</h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Rata-rata seluruh kelas yang tampil di program studi.</p>

                <div class="flex flex-wrap items-center gap-8 mt-5">
                    @php
                        $engDonut = max(0, min(100, (float) ($engPersen ?? 0)));
                        $riskDonut = max(0, min(100, (float) ($risikoPersen ?? 0)));
                        if ($engDonut + $riskDonut > 100) {
                            $totalDonut = $engDonut + $riskDonut;
                            $engDonut = $engDonut / $totalDonut * 100;
                            $riskDonut = $riskDonut / $totalDonut * 100;
                        }
                        $engDeg = $engDonut * 3.6;
                        $riskDeg = $riskDonut * 3.6;
                    @endphp
                    <div class="relative w-40 h-40 rounded-full shrink-0 js-donut"
                        data-donut-eng="{{ $engDeg }}"
                        data-donut-risk="{{ $riskDeg }}"
                        style="background: conic-gradient(#16A34A 0deg 0deg, #F43F5E 0deg 0deg, #E2E8F0 0deg 360deg);">
                        <div class="absolute inset-4 rounded-full bg-white flex flex-col items-center justify-center">
                            <span class="text-2xl font-extrabold text-[#0B1B3D]">
                                @if ($engPersen === null)
                                    -
                                @else
                                    <span data-counter="{{ (int) $engPersen }}" data-counter-format="percent" aria-label="{{ $engPersen }}%">0%</span>
                                @endif
                            </span>
                            <span class="text-[10px] text-slate-500 text-center leading-tight">Rata-rata<br>Engagement</span>
                        </div>
                    </div>

                    <div class="flex-1 min-w-[220px] space-y-4">
                        <div>
                            <div class="flex justify-between text-xs mb-1">
                                <span class="inline-flex items-center gap-1.5 text-slate-600 font-medium"><span class="w-2 h-2 rounded-full bg-[#16A34A]"></span>Engagement</span>
                                <span class="font-bold text-[#0B1B3D]">
                                    @if ($engPersen === null)
                                        -
                                    @else
                                        <span data-counter="{{ (int) $engPersen }}" data-counter-format="percent" aria-label="{{ $engPersen }}%">0%</span>
                                    @endif
                                </span>
                            </div>
                            <div class="h-2 rounded-full bg-slate-100 overflow-hidden">
                                <div class="h-full rounded-full bg-[#16A34A] js-bar" data-bar-width="{{ $engPersen ?? 0 }}" style="width: 0%"></div>
                            </div>
                        </div>
                        <div>
                            <div class="flex justify-between text-xs mb-1">
                                <span class="inline-flex items-center gap-1.5 text-slate-600 font-medium"><span class="w-2 h-2 rounded-full bg-rose-500"></span>Mahasiswa risiko tinggi</span>
                                <span class="font-bold text-rose-600"><span data-counter="{{ (int) $risikoPersen }}" data-counter-format="percent" aria-label="{{ $risikoPersen }}%">0%</span></span>
                            </div>
                            <div class="h-2 rounded-full bg-slate-100 overflow-hidden">
                                <div class="h-full rounded-full bg-rose-500 js-bar" data-bar-width="{{ $risikoPersen }}" style="width: 0%"></div>
                            </div>
                        </div>
                        @if (($aktivitas['totalAkses'] ?? 0) > 0)
                            <div class="flex justify-between text-xs pt-1">
                                <span class="text-slate-600 font-medium">Total akses materi</span>
                                <span class="font-bold text-[#0B1B3D]">{{ number_format($aktivitas['totalAkses'], 0, ',', '.') }}</span>
                            </div>
                        @endif
                        @if (($aktivitas['login']['hari'] ?? 0) > 0)
                            <div class="flex justify-between text-xs">
                                <span class="text-slate-600 font-medium">Hari aktivitas tercatat</span>
                                <span class="font-bold text-[#0B1B3D]">{{ number_format($aktivitas['login']['hari'], 0, ',', '.') }}</span>
                            </div>
                        @endif
                    </div>
                </div>
            </section>

            {{-- Insight --}}
            <section class="rounded-2xl bg-amber-50 border border-amber-200 p-5 shadow-sm flex flex-col">
                <div class="flex items-center gap-2">
                    <i class="fa-regular fa-lightbulb text-xl text-amber-500"></i>
                    <h3 class="text-sm font-bold text-[#0B1B3D]">Insight</h3>
                </div>
                <p class="text-xs leading-relaxed text-slate-600 mt-3 flex-1">
                    @if ($risikoTinggi > 0)
                        Ada {{ number_format($risikoTinggi, 0, ',', '.') }} mahasiswa berisiko tinggi
                        ({{ $risikoPersen }}% dari mahasiswa/i). Tinjau daftar perlu perhatian
                        dan pastikan dosen pengampu menindaklanjuti.
                    @elseif ($engPersen !== null)
                        Tidak ada mahasiswa berisiko tinggi. Rata-rata engagement berada di {{ $engPersen }}%,
                        pertahankan ritme materi dan tugas yang sekarang.
                    @else
                        Skor engagement belum tersedia untuk kelas yang tampil.
                    @endif
                </p>
                <a href="{{ route('kaprodi.dashboard', ['tab' => 'mahasiswa']) }}"
                    class="mt-4 inline-flex items-center justify-center gap-2 rounded-xl bg-[#0F3C8A] hover:bg-[#0B1B3D] px-4 py-2.5 text-xs font-semibold text-white transition-all">
                    Lihat Daftar Mahasiswa <i class="fa-solid fa-arrow-right text-[10px]"></i>
                </a>
            </section>
        </div>

        {{-- Aktivitas mahasiswa lintas kelas prodi --}}
        @if (($aktivitas['totalAkses'] ?? 0) > 0 || ($aktivitas['login']['hari'] ?? 0) > 0)
            <div class="rounded-2xl bg-white p-5 shadow-sm">
                @include('components.analitik.aktivitas', ['aktivitas' => $aktivitas])
            </div>
        @endif

        @if ($kelas === [])
            <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
                <i class="fa-solid fa-user-tie mb-2 text-3xl text-slate-400"></i>
                @if ($adaFilter)
                    <p class="text-sm font-medium">Tidak ada kelas yang cocok dengan filter ini.</p>
                    <p class="text-xs mt-1">Coba kembalikan ke "Semua", atau periksa kembali pilihan filter.</p>
                @else
                    <p class="text-sm font-medium">Belum ada kelas yang bisa Anda lihat.</p>
                    <p class="text-xs mt-1">Pastikan Admin sudah mengimpor log LMS dan menyusun kelas pada program studi ini.</p>
                @endif
            </div>
        @endif

        {{-- ------------------------------------------------ daftar kerjaan --}}
        @if ($perluPerhatian !== [])
            <section class="rounded-2xl bg-white border border-slate-200 shadow-sm overflow-hidden">
                <header class="flex flex-wrap items-center justify-between gap-3 px-5 py-4 border-b border-slate-100">
                    <div>
                        <h3 class="text-sm font-bold text-[#0B1B3D]">
                            <i class="fa-solid fa-triangle-exclamation text-rose-500 mr-1.5"></i>
                            Perlu perhatian
                        </h3>
                        <p class="text-[11px] text-slate-500 mt-0.5">
                            {{ number_format($jumlahPerluPerhatian, 0, ',', '.') }} mahasiswa berisiko sedang atau tinggi, diurut dari paling tinggi.
                            @if ($jumlahPerluPerhatian > $jumlahTampilPerluPerhatian)
                                Menampilkan {{ $jumlahTampilPerluPerhatian }} teratas.
                            @endif
                        </p>
                    </div>
                </header>
                <div class="overflow-x-auto">
                    <table class="w-full text-sm">
                        <thead class="text-left text-[11px] uppercase tracking-wider text-slate-500 bg-slate-50">
                            <tr>
                                <th class="px-5 py-3 font-medium">Mahasiswa</th>
                                <th class="px-3 py-3 font-medium">Mata Kuliah / Kelas</th>
                                <th class="px-3 py-3 font-medium text-right">Event</th>
                                <th class="px-3 py-3 font-medium text-right">Hari</th>
                                <th class="px-3 py-3 font-medium text-right">Tugas</th>
                                <th class="px-3 py-3 font-medium text-right">Engagement</th>
                                <th class="px-5 py-3 font-medium">Risiko</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-100">
                            @foreach ($perluPerhatian as $m)
                                <tr class="hover:bg-slate-50">
                                    <td class="px-5 py-2.5">
                                        <span class="font-medium text-slate-800">{{ $m['nama'] }}</span>
                                        <span class="block font-mono text-[11px] text-slate-400">{{ $m['nim'] }}</span>
                                    </td>
                                    <td class="px-3 py-2.5 text-slate-500 text-xs">
                                        {{ $m['mataKuliah'] }}
                                        <span class="block text-[11px] text-slate-400">{{ $m['kelasNama'] ?? '' }}</span>
                                    </td>
                                    <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($m['event'], 0, ',', '.') }}</td>
                                    <td class="px-3 py-2.5 text-right text-slate-500">{{ $m['hari'] }}</td>
                                    <td class="px-3 py-2.5 text-right text-slate-500">{{ $m['tugas'] }}</td>
                                    <td @class([
                                        'px-3 py-2.5 text-right font-semibold',
                                        'text-slate-400' => $m['engagement'] === null,
                                        'text-emerald-600' => $m['engagement'] !== null && $m['engagement'] >= 0.5,
                                        'text-rose-600' => $m['engagement'] !== null && $m['engagement'] < 0.5,
                                    ])>
                                        {{ $m['engagement'] === null ? '-' : round($m['engagement'] * 100).'%' }}
                                    </td>
                                    <td class="px-5 py-2.5">
                                        <span @class([
                                            'text-[11px] font-medium rounded-full border px-2 py-0.5',
                                            'bg-rose-50 text-rose-600 border-rose-200' => ($m['level'] ?? '') === 'high',
                                            'bg-amber-50 text-amber-600 border-amber-200' => ($m['level'] ?? '') !== 'high',
                                        ])>
                                            {{ ($m['level'] ?? '') === 'high' ? 'At-Risk' : 'Perhatian' }} - {{ round(($m['risk'] ?? 0) * 100).'%' }}
                                        </span>
                                    </td>
                                </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
            </section>
        @elseif ($kelas !== [] && ! $analisisAda)
            {{-- Daftar kosong karena skor tidak pernah dihitung, bukan karena aman --}}
            <div class="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-xs text-amber-700 flex items-start gap-2">
                <i class="fa-solid fa-circle-info mt-0.5"></i>
                <span>
                    Daftar mahasiswa yang perlu perhatian belum bisa disusun karena skor risiko belum dihitung
                    (FR-12a). Angka mentah di bawah tetap terbaca.
                </span>
            </div>
        @endif

        {{-- ------------------------------------------------ per kelas --}}
        @if ($kelas !== [])
            <section class="rounded-2xl bg-white p-5 shadow-sm space-y-6">
                <h3 class="text-sm font-bold text-navy">Performa Kelas</h3>
                @foreach ($kelas as $k)
                    @include('components.analitik.blok-kelas', ['k' => $k])
                @endforeach
            </section>
        @endif
    </div>

    <!-- Konten: MAHASISWA -->
    <div id="content-mahasiswa" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'mahasiswa',
    ])>
        @include('Kaprodi.Mahasiswa')
    </div>

    <!-- Konten: DOSEN -->
    <div id="content-dosen" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'dosen'])>
        @php
            $statKelas = collect($kelas ?? [])->keyBy('id');
            $logDosen = $kaprodiData['logDosen'] ?? [];
            $daftarDosen = collect($kaprodiData['dosen'])->map(function ($dosen) use ($statKelas, $logDosen) {
                $kelasDosen = $dosen->kelasDiampu;
                $stat = $kelasDosen->map(fn ($k) => $statKelas->get($k->id))->filter();
                $mahasiswa = $stat->flatMap(fn ($k) => collect($k['mahasiswa'] ?? []));
                $engagement = $mahasiswa->pluck('engagement')->filter(fn ($v) => $v !== null);
                $log = $logDosen['id:' . $dosen->id] ?? ($dosen->nomor_induk ? ($logDosen['nidn:' . $dosen->nomor_induk] ?? null) : null);
                $kodeMataKuliah = $kelasDosen
                    ->map(fn ($kelas) => $kelas->mataKuliah?->kode)
                    ->filter()
                    ->unique()
                    ->values()
                    ->all();

                return [
                    'nomor_induk' => $dosen->nomor_induk,
                    'nama' => $dosen->nama,
                    'email' => $dosen->email,
                    'kode_mata_kuliah' => $kodeMataKuliah,
                    'jumlah_kelas' => $kelasDosen->count(),
                    'jumlah_mahasiswa' => $mahasiswa->pluck('nim')->filter()->unique()->count(),
                    'total_event' => $stat->sum(fn ($k) => (int) ($k['totalEvent'] ?? 0)),
                    'rata_engagement' => $engagement->isNotEmpty() ? round($engagement->avg() * 100) : null,
                    'risiko_tinggi' => $mahasiswa->filter(fn ($m) => ($m['level'] ?? null) === 'high')->count(),
                    'perhatian' => $mahasiswa->filter(fn ($m) => ($m['level'] ?? null) === 'medium')->count(),
                    'ada_data' => $stat->isNotEmpty(),
                    'log_total' => $log['total_event'] ?? 0,
                    'log_hari' => $log['hari_aktif'] ?? 0,
                    'log_terakhir' => $log['terakhir_aktif'] ?? null,
                    'log_aksi' => $log['aksi_utama'] ?? null,
                    'log_aksi_teratas' => $log['aksi_teratas'] ?? [],
                ];
            });
            $mkDosenDipilih = (string) request()->query('dosen_mata_kuliah', '');
            if ($mkDosenDipilih !== '') {
                $daftarDosen = $daftarDosen
                    ->filter(fn ($dosen) => in_array($mkDosenDipilih, $dosen['kode_mata_kuliah'], true))
                    ->values();
            }
            $totalDosenBerisiko = $daftarDosen->filter(fn ($d) => $d['risiko_tinggi'] > 0 || $d['perhatian'] > 0)->count();
            $dosenAktifLog = $daftarDosen->filter(fn ($d) => $d['log_total'] > 0)->count();
        @endphp

        <div>
            <h2 class="text-xl font-bold text-navy">Dosen Program Studi</h2>
            <p class="text-xs text-slate-500 mt-0.5">Pemantauan aktivitas dosen dan sebaran risiko mahasiswa pada kelas yang diampu. Kolom aktivitas menampilkan event LMS yang dilakukan dosen (dari log yang diimpor). Halaman ini untuk pemantauan, bukan mengubah nilai atau aktivitas pembelajaran.</p>
        </div>

        <form method="GET" action="{{ route('kaprodi.dashboard') }}" class="flex flex-wrap items-end gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <input type="hidden" name="tab" value="dosen">
            <div class="min-w-[260px]">
                <label for="dosen-filter-mk" class="mb-1.5 block text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Pilih mata kuliah
                </label>
                <select id="dosen-filter-mk" name="dosen_mata_kuliah" required
                    class="h-11 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-navy focus:border-royal focus:bg-white focus:outline-none">
                    <option value="" disabled @selected($mkDosenDipilih === '')>Pilih mata kuliah terlebih dahulu</option>
                    @foreach ($kaprodiData['mataKuliahOptions'] as $mk)
                        <option value="{{ $mk->kode }}" @selected($mkDosenDipilih === $mk->kode)>
                            {{ $mk->kode }} - {{ $mk->nama }}
                        </option>
                    @endforeach
                </select>
            </div>
            <button type="submit"
                class="h-11 rounded-xl bg-[#0F3C8A] px-5 text-xs font-semibold text-white transition-colors hover:bg-[#0B1B3D]">
                Tampilkan dosen
            </button>
        </form>

        @if ($mkDosenDipilih === '')
            <div role="status" class="rounded-2xl border border-blue-100 bg-blue-50 p-5 text-sm text-blue-800">
                Pilih mata kuliah terlebih dahulu untuk melihat dosen pengampunya.
            </div>
        @else
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Dosen pengampu</p>
                <p class="text-2xl font-bold text-navy mt-1">{{ number_format($daftarDosen->count(), 0, ',', '.') }}</p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Dosen aktif (ada log)</p>
                <p class="text-2xl font-bold text-emerald-600 mt-1">{{ number_format($dosenAktifLog, 0, ',', '.') }}</p>
                <p class="text-[11px] text-slate-500 mt-1">Dari log LMS yang diimpor.</p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Aktivitas LMS dosen</p>
                <p class="text-2xl font-bold text-navy mt-1">{{ number_format($daftarDosen->sum('log_total'), 0, ',', '.') }}</p>
                <p class="text-[11px] text-slate-500 mt-1">Total event dosen tercatat.</p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Dosen perlu perhatian</p>
                <p class="text-2xl font-bold text-amber-600 mt-1">{{ number_format($totalDosenBerisiko, 0, ',', '.') }}</p>
                <p class="text-[11px] text-slate-500 mt-1">Memiliki mahasiswa At-Risk/Perhatian.</p>
            </div>
        </div>

        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto">
            <table class="w-full text-sm">
                <thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500">
                    <tr>
                        <th class="px-5 py-3">Dosen</th>
                        <th class="px-5 py-3">Nomor induk</th>
                        <th class="px-5 py-3">Kelas</th>
                        <th class="px-5 py-3">Mahasiswa</th>
                        <th class="px-5 py-3">Aktivitas LMS</th>
                        <th class="px-5 py-3">Hari aktif</th>
                        <th class="px-5 py-3">Terakhir aktif</th>
                        <th class="px-5 py-3">Aktivitas yang dilakukan (top 5)</th>
                        <th class="px-5 py-3">Rata-rata engagement</th>
                        <th class="px-5 py-3">At-Risk/Perhatian</th>
                        <th class="px-5 py-3">Status data</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                @forelse ($daftarDosen as $d)
                    <tr class="align-top">
                        <td class="px-5 py-3">
                            <p class="font-semibold text-navy">{{ $d['nama'] }}</p>
                            <p class="text-xs text-slate-500">{{ $d['email'] }}</p>
                        </td>
                        <td class="px-5 py-3 font-mono text-xs text-slate-600">{{ $d['nomor_induk'] ?: '—' }}</td>
                        <td class="px-5 py-3">{{ number_format($d['jumlah_kelas'], 0, ',', '.') }}</td>
                        <td class="px-5 py-3">{{ number_format($d['jumlah_mahasiswa'], 0, ',', '.') }}</td>
                        <td class="px-5 py-3">
                            @if ($d['log_total'] > 0)
                                <span class="font-semibold text-navy">{{ number_format($d['log_total'], 0, ',', '.') }}</span>
                            @else
                                <span class="text-slate-400">Belum ada log</span>
                            @endif
                        </td>
                        <td class="px-5 py-3">{{ $d['log_hari'] > 0 ? number_format($d['log_hari'], 0, ',', '.') : '—' }}</td>
                        <td class="px-5 py-3 text-xs text-slate-600">
                            {{ $d['log_terakhir'] ? \Illuminate\Support\Carbon::parse($d['log_terakhir'])->format('d/m/Y H:i') : '—' }}
                        </td>
                        <td class="px-5 py-3 text-xs text-slate-600 min-w-[240px]">
                            @php
                                $labelAksi = [
                                    'Course viewed' => 'Melihat halaman course',
                                    'Course module viewed' => 'Melihat modul/materi',
                                    'Course module created' => 'Membuat modul/materi',
                                    'Course module updated' => 'Memperbarui modul/materi',
                                    'Course module deleted' => 'Menghapus modul/materi',
                                    'Course section created' => 'Membuat section/topik',
                                    'Course section updated' => 'Memperbarui section/topik',
                                    'Course section deleted' => 'Menghapus section/topik',
                                    'Section viewed' => 'Melihat section/topik',
                                    'Grade item created' => 'Membuat item nilai',
                                    'Grade item updated' => 'Memperbarui nilai',
                                    'Grading table viewed' => 'Melihat tabel penilaian',
                                    'Grading form viewed' => 'Membuka form penilaian',
                                    'The status of the submission has been viewed.' => 'Melihat status pengumpulan tugas',
                                    'The submission has been graded.' => 'Menilai pengumpulan tugas',
                                    'A submission has been submitted.' => 'Mengumpulkan tugas',
                                    'User graded' => 'Memberi nilai',
                                    'Calendar event created' => 'Membuat agenda kalender',
                                    'Calendar event updated' => 'Memperbarui agenda kalender',
                                    'Group created' => 'Membuat grup',
                                    'Group member added' => 'Menambahkan anggota grup',
                                    'User enrolled in course' => 'Mendaftarkan peserta ke course',
                                    'Role assigned' => 'Menetapkan peran pengguna',
                                    'User list viewed' => 'Melihat daftar peserta',
                                    'Log report viewed' => 'Melihat laporan log',
                                    'Live log report viewed' => 'Melihat log langsung',
                                    'Activity report viewed' => 'Melihat laporan aktivitas',
                                    'Course activities overview page viewed' => 'Melihat ringkasan aktivitas course',
                                    'Course activity completion updated' => 'Memperbarui penyelesaian aktivitas',
                                    'Course updated' => 'Memperbarui pengaturan course',
                                    'Enrolment instance created' => 'Membuat metode pendaftaran',
                                    'Enrolment instance updated' => 'Memperbarui metode pendaftaran',
                                    'Course created' => 'Membuat course',
                                    'Item created' => 'Membuat item (recycle bin)',
                                    'Tour started' => 'Memulai tur antarmuka',
                                    'Tour ended' => 'Mengakhiri tur antarmuka',
                                ];
                            @endphp
                            @if (! empty($d['log_aksi_teratas']))
                                <ul class="space-y-1">
                                    @foreach ($d['log_aksi_teratas'] as $aksi)
                                        <li class="flex items-start justify-between gap-2">
                                            <span class="leading-snug">{{ $labelAksi[$aksi['event_name']] ?? $aksi['event_name'] }}</span>
                                            <span class="shrink-0 rounded bg-slate-100 px-1.5 py-0.5 font-semibold text-slate-600">{{ number_format($aksi['jumlah'], 0, ',', '.') }}</span>
                                        </li>
                                    @endforeach
                                </ul>
                            @else
                                <span class="text-slate-400">—</span>
                            @endif
                        </td>
                        <td class="px-5 py-3">
                            @if ($d['rata_engagement'] === null)
                                <span class="text-slate-400">Belum ada data</span>
                            @else
                                <span class="font-semibold text-navy">{{ $d['rata_engagement'] }}%</span>
                            @endif
                        </td>
                        <td class="px-5 py-3">
                            <div class="flex flex-wrap gap-1.5">
                                <span class="inline-flex rounded-full bg-rose-50 px-2 py-0.5 text-[11px] font-semibold text-rose-700">At-Risk {{ number_format($d['risiko_tinggi'], 0, ',', '.') }}</span>
                                <span class="inline-flex rounded-full bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-700">Perhatian {{ number_format($d['perhatian'], 0, ',', '.') }}</span>
                            </div>
                        </td>
                        <td class="px-5 py-3 text-xs text-slate-500">
                            {{ $d['log_total'] > 0 ? 'Log dosen tersedia' : ($d['ada_data'] ? 'Log dosen belum ada' : 'Belum ada data log') }}
                        </td>
                    </tr>
                @empty
                    <tr><td colspan="11" class="px-5 py-8 text-center text-slate-500">Belum ada dosen pengampu untuk mata kuliah ini.</td></tr>
                @endforelse
                </tbody>
            </table>
        </div>
        @endif
    </div>

    <!-- Konten: MATA KULIAH -->
    <div id="content-mata-kuliah" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'mata-kuliah'])>
        <div><h2 class="text-xl font-bold text-navy">Mata Kuliah</h2><p class="text-xs text-slate-500 mt-0.5">Daftar mata kuliah, dosen pengampu, kelas, dan aktivitas pembelajaran.</p></div>
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto"><table class="w-full text-sm"><thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500"><tr><th class="px-5 py-3">Kode</th><th class="px-5 py-3">Mata Kuliah</th><th class="px-5 py-3">Semester</th><th class="px-5 py-3">Kelas</th><th class="px-5 py-3">Mahasiswa</th><th class="px-5 py-3">Dosen Pengampu</th></tr></thead><tbody class="divide-y divide-slate-100">
            @forelse ($kaprodiData['mataKuliah'] as $mk)
                <tr><td class="px-5 py-3 font-semibold text-navy">{{ $mk->kode }}</td><td class="px-5 py-3">{{ $mk->nama }}</td><td class="px-5 py-3">{{ $mk->kelas->pluck('semester')->filter()->unique()->sort()->join(', ') ?: ($mk->semester ?: '—') }}</td><td class="px-5 py-3">{{ $mk->kelas->count() }}</td><td class="px-5 py-3">{{ $mk->kelas->flatMap->mahasiswa->unique('nim')->count() }}</td><td class="px-5 py-3 text-slate-500">{{ $mk->kelas->flatMap->dosen->pluck('nama')->unique()->join(', ') ?: 'Belum ditetapkan' }}</td></tr>
            @empty
                <tr><td colspan="6" class="px-5 py-8 text-center text-slate-500">Belum ada mata kuliah pada program studi ini.</td></tr>
            @endforelse
        </tbody></table></div>
    </div>

    <div id="content-pemantauan-unggahan" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'pemantauan-unggahan'])>
        @include('Kaprodi.PemantauanUnggahan')
    </div>
    
    <div id="content-laporan" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'laporan'])>
        <div><h2 class="text-xl font-bold text-navy">Laporan Pembelajaran</h2><p class="text-xs text-slate-500 mt-0.5">Ringkasan aktivitas mahasiswa dan pembelajaran pada program studi Anda.</p></div>
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Mahasiswa</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['mahasiswa']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Dosen</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['dosen']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Mata kuliah</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['mataKuliah']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Aktivitas LMS</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($ringkasan['totalEvent'], 0, ',', '.') }}</p></div>
        </div>
        <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 class="font-bold text-navy">Jenis laporan tersedia</h3><div class="mt-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">@foreach (['Aktivitas mahasiswa', 'Engagement Rate', 'Hasil clustering', 'Early Warning System', 'Aktivitas dosen', 'Aktivitas mata kuliah'] as $jenisLaporan)<div class="rounded-xl border border-slate-200 p-4"><p class="text-sm font-semibold text-navy">{{ $jenisLaporan }}</p><p class="mt-1 text-xs text-slate-500">Ringkasan dari data LMS dan analitik yang tersedia.</p></div>@endforeach</div></div>
        <div class="rounded-2xl border border-slate-200 bg-white p-5 text-sm text-slate-600">Laporan rinci menggunakan ringkasan data LMS yang telah diimpor dan statistik EWS pada Dashboard. Fitur unduh belum tersedia pada mekanisme laporan Kaprodi.</div>
    </div>

    {{-- Pengaturan akun tetap tersedia dari identitas pengguna di header,
         tetapi sengaja bukan menu sidebar. --}}
    <div id="content-settings" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'settings'])>
        @include('Kaprodi.Settings')
    </div>
@endsection

@section('scripts')
    {{-- Tab awal ditetapkan server, jadi harus di-set SEBELUM tab-switcher
         dipanggil. Dipakai agar halaman kembali ke tab Settings setelah
         form ganti password dikirim (?tab=settings). --}}
    <script>window.tabAwal = @json($tabAktif ?? 'dashboard');</script>
    @include('partials.tab-switcher')

    {{-- Filter kelas mengikuti mata kuliah dan semester yang dipilih.
         Dipakai oleh filter Dashboard dan filter Mahasiswa. --}}
    <script>
        (function () {
            const formFilter = Array.from(document.querySelectorAll('[data-filter-kelas]'));

            formFilter.forEach((form) => {
                const mataKuliah = form.querySelector('[data-field="mk"]');
                const jenis = form.querySelector('[data-field="jenis"]');
                const semester = form.querySelector('[data-field="semester"]');
                const kelas = form.querySelector('[data-field="kelas"]');

                if (!kelas) return;

                const semuaOpsi = Array.from(kelas.options).map((opsi) => ({
                    value: opsi.value,
                    text: opsi.textContent.trim(),
                    mk: opsi.dataset.mk || '',
                    jenis: opsi.dataset.jenis || '',
                    semester: opsi.dataset.semester || '',
                }));

                const perbaruiKelas = () => {
                    const mkDipilih = mataKuliah ? mataKuliah.value : '';
                    const jenisDipilih = jenis ? jenis.value : '';
                    const semesterDipilih = semester ? semester.value : '';
                    const kelasTerpilih = kelas.value;

                    const cocok = semuaOpsi.filter((opsi) => {
                        if (opsi.value === '') return true;
                        if (mkDipilih !== '' && opsi.mk !== mkDipilih) return false;
                        if (jenisDipilih !== '' && opsi.jenis !== jenisDipilih) return false;
                        if (semesterDipilih !== '' && opsi.semester !== semesterDipilih) return false;
                        return true;
                    });

                    kelas.innerHTML = '';
                    cocok.forEach((opsi) => {
                        const el = document.createElement('option');
                        el.value = opsi.value;
                        el.textContent = opsi.text;
                        el.dataset.mk = opsi.mk;
                        el.dataset.jenis = opsi.jenis;
                        el.dataset.semester = opsi.semester;
                        kelas.appendChild(el);
                    });

                    kelas.value = cocok.some((opsi) => opsi.value === kelasTerpilih) ? kelasTerpilih : '';
                };

                if (mataKuliah) mataKuliah.addEventListener('change', perbaruiKelas);
                if (jenis) jenis.addEventListener('change', perbaruiKelas);
                if (semester) semester.addEventListener('change', perbaruiKelas);
                perbaruiKelas();
            });
        })();

        const filterResultsNotice = document.getElementById('filter-results-notice');
        if (filterResultsNotice) {
            window.setTimeout(() => filterResultsNotice.remove(), 6000);
        }
    </script>

    {{-- Animasi angka/bar/donut: mulai dari 0 lalu naik ke nilai asli.
         Nilai final tetap dibaca pembaca layar lewat aria-label/teks,
         dan pengguna yang meminta gerak minimal langsung melihat nilai final. --}}
    <script>
        (function () {
            const counters = Array.from(document.querySelectorAll('[data-counter]'));
            const bars = Array.from(document.querySelectorAll('.js-bar[data-bar-width]'));
            const donuts = Array.from(document.querySelectorAll('.js-donut[data-donut-eng]'));
            if (counters.length === 0 && bars.length === 0 && donuts.length === 0) {
                return;
            }

            const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
            const format = (value, mode) => {
                const rounded = Math.round(value);
                return mode === 'percent' ? rounded + '%' : new Intl.NumberFormat('id-ID').format(rounded);
            };

            const animateCounter = (el) => {
                if (el.dataset.animasi === 'mulai') return;
                el.dataset.animasi = 'mulai';
                const target = Number(el.dataset.counter || 0);
                const mode = el.dataset.counterFormat || 'number';
                const selesai = () => { el.textContent = format(target, mode); };
                if (!Number.isFinite(target) || target <= 0 || reduceMotion) { selesai(); return; }
                const duration = 1000;
                const mulai = performance.now();
                const jaringAman = window.setTimeout(selesai, duration + 300);
                const langkah = (sekarang) => {
                    const progres = Math.min((sekarang - mulai) / duration, 1);
                    const halus = 1 - Math.pow(1 - progres, 3);
                    el.textContent = format(target * halus, mode);
                    if (progres < 1) requestAnimationFrame(langkah);
                    else { window.clearTimeout(jaringAman); selesai(); }
                };
                requestAnimationFrame(langkah);
            };

            const animateBar = (el) => {
                if (el.dataset.animasi === 'mulai') return;
                el.dataset.animasi = 'mulai';
                const target = Math.max(0, Math.min(100, Number(el.dataset.barWidth || 0)));
                if (reduceMotion || target <= 0) { el.style.width = target + '%'; return; }
                const duration = 1000;
                const mulai = performance.now();
                const jaringAman = window.setTimeout(() => { el.style.width = target + '%'; }, duration + 300);
                const langkah = (sekarang) => {
                    const progres = Math.min((sekarang - mulai) / duration, 1);
                    const halus = 1 - Math.pow(1 - progres, 3);
                    el.style.width = (target * halus) + '%';
                    if (progres < 1) requestAnimationFrame(langkah);
                    else { window.clearTimeout(jaringAman); el.style.width = target + '%'; }
                };
                requestAnimationFrame(langkah);
            };

            const animateDonut = (el) => {
                if (el.dataset.animasi === 'mulai') return;
                el.dataset.animasi = 'mulai';
                const eng = Math.max(0, Number(el.dataset.donutEng || 0));
                const risk = Math.max(0, Number(el.dataset.donutRisk || 0));
                const gambar = (e, r) => {
                    el.style.background = 'conic-gradient(#16A34A 0deg ' + e + 'deg, #F43F5E ' + e + 'deg ' + (e + r) + 'deg, #E2E8F0 ' + (e + r) + 'deg 360deg)';
                };
                if (reduceMotion || (eng <= 0 && risk <= 0)) { gambar(eng, risk); return; }
                const duration = 1000;
                const mulai = performance.now();
                const jaringAman = window.setTimeout(() => { gambar(eng, risk); }, duration + 300);
                const langkah = (sekarang) => {
                    const progres = Math.min((sekarang - mulai) / duration, 1);
                    const halus = 1 - Math.pow(1 - progres, 3);
                    gambar(eng * halus, risk * halus);
                    if (progres < 1) requestAnimationFrame(langkah);
                    else { window.clearTimeout(jaringAman); gambar(eng, risk); }
                };
                requestAnimationFrame(langkah);
            };

            const run = (el) => {
                if (el.matches('[data-counter]')) animateCounter(el);
                if (el.matches('.js-bar')) animateBar(el);
                if (el.matches('.js-donut')) animateDonut(el);
            };

            const targets = [...counters, ...bars, ...donuts];
            targets.forEach((el) => {
                const box = el.getBoundingClientRect();
                if (box.top < window.innerHeight && box.bottom > 0) run(el);
            });

            if (!('IntersectionObserver' in window)) { targets.forEach(run); return; }
            const obs = new IntersectionObserver((entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    observer.unobserve(entry.target);
                    run(entry.target);
                });
            }, { threshold: 0.25 });
            targets.forEach((el) => obs.observe(el));
        })();
    </script>
@endsection

