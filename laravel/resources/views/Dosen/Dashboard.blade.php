@extends('layouts.dosen')

@section('title', 'Dashboard Dosen - EduTrack')
@section('page-title', 'Dashboard')
@section('sidebar-active', $tabAktif ?? 'dashboard')

@section('content')
    {{--
        Konten: DASHBOARD (FR-20)

        Angka per kelas dihitung StatistikKelas, sama seperti yang dipakai
        Kaprodi, sehingga rumusnya tidak mungkin berbeda antar peran. Yang
        khas sisi Dosen ada di StatistikDosen: daftar kerjaan
        "perlu perhatian" dan asal akses tiap kelas.

        Tampilan: kartu terang di atas kanvas abu-abu muda. Komponen
        analitik.* masih bertema gelap, jadi dibungkus panel navy.
    --}}
    @php
        $engPersen = $ringkasan['rataEngagement'] === null ? null : round($ringkasan['rataEngagement'] * 100);
        $risikoPersen = ($ringkasan['mahasiswaUnik'] ?? 0) > 0
            ? round(($ringkasan['risikoTinggi'] / $ringkasan['mahasiswaUnik']) * 100)
            : 0;
        $adaFilter = $filter['jenis'] !== null || $filter['asal'] !== null || $filter['mata_kuliah'] !== null;
    @endphp

    <div id="content-dashboard" @class([
        'tab-content space-y-6 rounded-3xl bg-ivory p-5 lg:p-7',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'dashboard',
    ])>

        {{-- ------------------------------------------------ sapaan --}}
        <div class="flex flex-wrap items-start justify-between gap-4">
            <div>
                <h2 class="text-2xl font-extrabold text-[#0B1B3D]">
                    Halo, {{ auth()->user()?->name ?? 'Dosen' }} ðŸ‘‹
                </h2>
                <p class="text-sm text-royal mt-1">
                    Berikut adalah ringkasan aktivitas pembelajaran kelas Anda.
                </p>
                <p class="text-[11px] text-slate-500 mt-1">
                    Hanya kelas yang Anda ampu atau yang mata kuliahnya diberi izin oleh Admin.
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
        @if ($filter['pilihanJenis'] !== [] || $filter['pilihanAsal'] !== [])
            <form method="GET" class="flex flex-wrap items-end gap-3 rounded-2xl bg-white border border-slate-200 p-4 shadow-sm" id="filterKelas">
                <input type="hidden" name="tab" value="{{ $tabAktif ?? 'dashboard' }}">

                @if ($filter['pilihanMataKuliah'] !== [])
                    <div class="min-w-[210px]">
                        <label for="filter-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                            Mata kuliah
                        </label>
                        <select id="filter-mk" name="mata_kuliah"
                            class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                            <option value="">Semua</option>
                            @foreach ($filter['pilihanMataKuliah'] as $mk)
                                <option value="{{ $mk['kode'] }}" @selected($filter['mata_kuliah'] === $mk['kode'])>
                                    {{ $mk['kode'] }} - {{ $mk['nama'] }}
                                </option>
                            @endforeach
                        </select>
                    </div>
                @endif

                <div class="min-w-[180px]">
                    <label for="filter-jenis" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                        Waktu
                    </label>
                    <select id="filter-jenis" name="jenis"
                        class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                        <option value="">Semua</option>
                        @foreach ($filter['pilihanJenis'] as $jenis)
                            <option value="{{ $jenis }}" @selected($filter['jenis'] === $jenis)>{{ $jenis }}</option>
                        @endforeach
                    </select>
                </div>

                <div class="min-w-[160px]">
                    <label for="filter-asal" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">
                        Kelas asal
                    </label>
                    <select id="filter-asal" name="asal"
                        class="w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 focus:border-royal focus:outline-none">
                        <option value="">Semua</option>
                        @foreach ($filter['pilihanAsal'] as $asal)
                            <option value="{{ $asal }}" @selected($filter['asal'] === $asal)>{{ $asal }}</option>
                        @endforeach
                    </select>
                </div>

                <button type="submit" class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
                    <i class="fa-solid fa-filter mr-1.5"></i>Terapkan
                </button>

                @if ($adaFilter)
                    <a href="{{ route('dosen.dashboard', ['tab' => $tabAktif ?? 'dashboard']) }}"
                        class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">
                        Reset
                    </a>
                    <span class="text-[11px] text-slate-500 self-center pb-1">
                        Menampilkan {{ count($kelas) }} dari {{ $filter['jumlahTanpaFilter'] }} kelas yang boleh Anda lihat.
                    </span>
                @endif
            </form>
        @endif

        {{-- ------------------------------------------------ kartu ringkasan --}}
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {{-- Kelas diawasi (navy) --}}
            <div class="relative overflow-hidden rounded-2xl bg-[#0B1B3D] p-5 text-white shadow-md">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-full bg-white/20 flex items-center justify-center">
                        <i class="fa-solid fa-chalkboard-user"></i>
                    </div>
                    <p class="text-sm font-medium text-slate-200">Kelas diawasi</p>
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
                        â€”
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
                'bg-rose-50 border-rose-200 text-rose-700' => $ringkasan['risikoTinggi'] > 0,
                'bg-cream border-amber/40 text-navy' => $ringkasan['risikoTinggi'] <= 0,
            ])>
                <div class="flex items-center gap-3">
                    <div @class([
                        'w-11 h-11 rounded-full flex items-center justify-center text-white',
                        'bg-rose-500' => $ringkasan['risikoTinggi'] > 0,
                        'bg-royal' => $ringkasan['risikoTinggi'] <= 0,
                    ])>
                        <i class="fa-solid fa-triangle-exclamation"></i>
                    </div>
                    <p class="text-sm font-semibold">Risiko tinggi</p>
                </div>
                <p class="text-4xl font-extrabold mt-3">
                    <span data-counter="{{ (int) $ringkasan['risikoTinggi'] }}"
                        data-counter-format="number"
                        aria-label="{{ number_format($ringkasan['risikoTinggi'], 0, ',', '.') }}">0</span>
                    <span class="text-sm font-semibold opacity-70">mahasiswa</span>
                </p>
            </div>
        </div>

        {{-- ------------------------------------------------ donut + insight --}}
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-4">

            {{-- Donut engagement --}}
            <section class="lg:col-span-2 rounded-2xl bg-white border border-slate-200 p-5 shadow-sm">
                <h3 class="text-sm font-bold text-[#0B1B3D]">Ringkasan Engagement</h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Rata-rata seluruh kelas yang tampil.</p>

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
                                    â€”
                                @else
                                    <span data-counter="{{ (int) $engPersen }}" data-counter-format="percent" aria-label="{{ $engPersen }}%">0%</span>
                                @endif
                            </span>
                            <span class="text-[10px] text-slate-500">Rata-rata<br>Engagement</span>
                        </div>
                    </div>

                    <div class="flex-1 min-w-[220px] space-y-4">
                        <div>
                            <div class="flex justify-between text-xs mb-1">
                                <span class="inline-flex items-center gap-1.5 text-slate-600 font-medium"><span class="w-2 h-2 rounded-full bg-[#16A34A]"></span>Engagement</span>
                                <span class="font-bold text-[#0B1B3D]">
                                    @if ($engPersen === null)
                                        â€”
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
                                <span class="text-slate-600 font-medium">Hari login tercatat</span>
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
                    @if ($ringkasan['risikoTinggi'] > 0)
                        Ada {{ number_format($ringkasan['risikoTinggi'], 0, ',', '.') }} mahasiswa berisiko tinggi
                        ({{ $risikoPersen }}% dari mahasiswa/i). Tinjau daftar perlu perhatian dan
                        pertimbangkan menghubungi mereka lebih awal.
                    @elseif ($engPersen !== null)
                        Tidak ada mahasiswa berisiko tinggi. Rata-rata engagement berada di {{ $engPersen }}%,
                        pertahankan ritme materi dan tugas yang sekarang.
                    @else
                        Skor engagement belum tersedia untuk kelas yang tampil.
                    @endif
                </p>
                <a href="{{ route('dosen.dashboard', ['tab' => 'ews']) }}"
                    class="mt-4 inline-flex items-center justify-center gap-2 rounded-xl bg-[#0F3C8A] hover:bg-[#0B1B3D] px-4 py-2.5 text-xs font-semibold text-white transition-all">
                    Lihat Rekomendasi <i class="fa-solid fa-arrow-right text-[10px]"></i>
                </a>
            </section>
        </div>

        {{-- Komponen aktivitas sudah bertema terang dan menyatu dengan panel putih. --}}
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
                    <p class="text-xs mt-1">Coba kembalikan ke "Semua", atau periksa apakah kelas itu memang boleh Anda lihat.</p>
                @else
                    <p class="text-sm font-medium">Belum ada kelas yang bisa Anda lihat.</p>
                    <p class="text-xs mt-1">
                        Minta Admin menugaskan Anda di menu Penugasan Akademik, atau memberi izin mata kuliah
                        di menu Kelola Akun. Dashboard ini hanya menampilkan kelas penugasan dan mata kuliah berizin.
                    </p>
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
                            {{ $jumlahPerluPerhatian }} mahasiswa berisiko sedang atau tinggi, diurut dari paling tinggi.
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
                                <th class="px-3 py-3 font-medium">Kelas</th>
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
                                    <td class="px-3 py-2.5 text-slate-500 text-xs">{{ $m['kelas'] }}</td>
                                    <td class="px-3 py-2.5 text-right text-slate-700">{{ number_format($m['event'], 0, ',', '.') }}</td>
                                    <td class="px-3 py-2.5 text-right text-slate-500">{{ $m['hari'] }}</td>
                                    <td class="px-3 py-2.5 text-right text-slate-500">{{ $m['tugas'] }}</td>
                                    <td @class([
                                        'px-3 py-2.5 text-right font-semibold',
                                        'text-slate-400' => $m['engagement'] === null,
                                        'text-emerald-600' => $m['engagement'] !== null && $m['engagement'] >= 0.5,
                                        'text-rose-600' => $m['engagement'] !== null && $m['engagement'] < 0.5,
                                    ])>
                                        {{ $m['engagement'] === null ? 'â€”' : round($m['engagement'] * 100).'%' }}
                                    </td>
                                    <td class="px-5 py-2.5">
                                        {{-- @class, bukan ekspresi {{ }} multi-baris:
                                             Blade gagal mengompilasinya jadi PHP. --}}
                                        <span @class([
                                            'text-[11px] font-medium rounded-full border px-2 py-0.5',
                                            'bg-rose-50 text-rose-600 border-rose-200' => ($m['level'] ?? '') === 'high',
                                            'bg-amber-50 text-amber-600 border-amber-200' => ($m['level'] ?? '') !== 'high',
                                        ])>
                                            {{ $m['level'] }} Â· {{ round(($m['risk'] ?? 0) * 100).'%' }}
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
        {{-- blok-kelas sudah bertema terang, jadi cukup panel putih biasa. --}}
        @if ($kelas !== [])
            <section class="rounded-2xl bg-white p-5 shadow-sm space-y-6">
                <h3 class="text-sm font-bold text-navy">Performa Kelas</h3>
                @foreach ($kelas as $k)
                    @include('components.analitik.blok-kelas', ['k' => $k, 'tagna' => $k['sumberAkses']])
                @endforeach
            </section>
        @endif
    </div>

    <!-- Konten: PENGUMPULAN TUGAS -->
    <div id="content-pengumpulan-tugas" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'pengumpulan-tugas',
    ])>
        @include('Dosen.PengumpulanTugas')
    </div>

    <!-- Konten: KEAKTIFAN -->
    <div id="content-keaktifan" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'keaktifan',
    ])>
        @include('Dosen.Keaktifan')
    </div>

    <!-- Konten: EWS -->
    <div id="content-ews" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'ews',
    ])>
        @include('Dosen.Ews')
    </div>

    <!-- Konten: TINDAK LANJUT -->
    <div id="content-tindak-lanjut" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'tindak-lanjut',
    ])>
        @include('Dosen.TindakLanjut')
    </div>

    <!-- Konten: SETTINGS -->
    <div id="content-settings" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'settings',
    ])>
        @include('Dosen.Settings')
    </div>
@endsection

@section('scripts')
    {{-- Tab awal ditetapkan server, jadi harus di-set SEBELUM tab-switcher
         dipanggil. Dipakai agar halaman kembali ke tab Settings setelah
         form ganti password dikirim (?tab=settings). --}}
    <script>window.tabAwal = @json($tabAktif ?? 'dashboard');</script>
    @include('partials.tab-switcher')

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

