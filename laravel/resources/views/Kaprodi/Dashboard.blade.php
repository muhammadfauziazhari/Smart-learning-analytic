@extends('layouts.kaprodi')

@section('title', 'Dashboard Kaprodi - EduTrack')
@section('page-title', 'Dashboard')
@section('sidebar-active', $tabAktif ?? 'dashboard')

@section('content')
    <!-- Konten: DASHBOARD -->
    <div id="content-dashboard" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'dashboard',
    ])>
        {{-- ------------------------------------------------ header --}}
        <div class="flex flex-wrap items-end justify-between gap-4">
            <div>
                <h2 class="text-xl font-bold text-navy">Statistik Analitik Mahasiswa</h2>
                <p class="text-xs text-slate-500 mt-0.5">
                    Rekap seluruh mata kuliah dari log LMS yang telah diimpor.
                    Analisis memakai satu semester penuh, sesuai dasar kalibrasi skor.
                </p>
            </div>
        </div>

        <form method="GET" class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            <select name="semester" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy"><option value="">Semua semester</option>@foreach ($kaprodiData['semesterOptions'] as $semester)<option value="{{ $semester }}" @selected((string) ($kaprodiData['filter']['semester'] ?? '') === (string) $semester)>Semester {{ $semester }}</option>@endforeach</select>
            <select name="mata_kuliah" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy"><option value="">Semua mata kuliah</option>@foreach ($kaprodiData['mataKuliahOptions'] as $mk)<option value="{{ $mk->kode }}" @selected(($kaprodiData['filter']['mata_kuliah'] ?? '') === $mk->kode)>{{ $mk->kode }} — {{ $mk->nama }}</option>@endforeach</select>
            <select name="kelas_id" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy"><option value="">Semua kelas</option>@foreach ($kaprodiData['kelasOptions'] as $kelasOption)<option value="{{ $kelasOption->id }}" @selected((string) ($kaprodiData['filter']['kelas_id'] ?? '') === (string) $kelasOption->id)>{{ $kelasOption->mataKuliah?->kode }} — {{ $kelasOption->nama }}</option>@endforeach</select>
            <input type="text" name="periode" value="{{ $kaprodiData['filter']['periode'] ?? '' }}" placeholder="Periode (YYYY-MM)" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy">
            <div class="flex gap-2"><button class="h-10 flex-1 rounded-xl bg-navy px-4 text-sm font-semibold text-white">Terapkan</button><a href="{{ route('kaprodi.dashboard') }}" class="h-10 rounded-xl border border-slate-200 px-4 flex items-center text-sm font-semibold text-slate-600">Reset</a></div>
        </form>

        {{-- ------------------------------------------------ status layanan --}}
        @include('components.analitik.status-layanan')

        {{-- ------------------------------------------------ kartu ringkasan --}}
        <div class="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Total mahasiswa</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['mahasiswa']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Total dosen</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['dosen']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Total mata kuliah</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['mataKuliah']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Total kelas</p><p class="text-2xl font-bold text-navy mt-1">{{ number_format($kaprodiData['kelas']->count(), 0, ',', '.') }}</p></div>
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Rata-rata engagement</p>
                <p class="text-2xl font-bold text-navy mt-1">
                    {{ $ringkasan['rataEngagement'] === null ? '—' : round($ringkasan['rataEngagement'] * 100).'%' }}
                </p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Risiko tinggi</p>
                <p class="text-2xl font-bold {{ $ringkasan['risikoTinggi'] > 0 ? 'text-rose-600' : 'text-navy' }} mt-1">
                    {{ number_format($ringkasan['risikoTinggi'], 0, ',', '.') }} mahasiswa
                </p>
            </div>
        </div>

        <div class="grid grid-cols-1 xl:grid-cols-2 gap-4">
            <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 class="font-bold text-navy">Mahasiswa yang membutuhkan perhatian</h3><p class="text-xs text-slate-500 mt-1">Daftar ini hanya memakai level risiko dari hasil analitik yang tersedia.</p><div class="mt-4 space-y-2">@forelse (collect($kelas)->flatMap(fn ($k) => collect($k['mahasiswa'] ?? [])->filter(fn ($m) => ($m['level'] ?? null) === 'high')->map(fn ($m) => $m + ['mk' => $k['nama'] ?? '—']))->take(5) as $mhs)<div class="flex justify-between gap-3 text-sm"><span class="font-semibold text-navy">{{ $mhs['nama'] }} <span class="font-normal text-slate-500">({{ $mhs['nim'] }})</span></span><span class="text-rose-600">Bahaya · {{ round(($mhs['risk'] ?? 0) * 100) }}%</span></div>@empty <p class="text-sm text-slate-500">Belum ada mahasiswa berstatus bahaya atau hasil analitik belum tersedia.</p>@endforelse</div></section>
            <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 class="font-bold text-navy">Ringkasan aktivitas pembelajaran</h3><p class="text-xs text-slate-500 mt-1">Tren bulanan ditampilkan pada setiap blok kelas berdasarkan log LMS aktual.</p><div class="mt-4 space-y-2">@forelse (collect($kelas)->sortByDesc('totalEvent')->take(5) as $kelasStat)<div class="flex justify-between gap-3 text-sm"><span class="text-navy">{{ $kelasStat['nama'] ?? 'Mata kuliah' }} — {{ $kelasStat['kelasNama'] ?? 'Kelas' }}</span><span class="font-semibold text-royal">{{ number_format($kelasStat['totalEvent'] ?? 0, 0, ',', '.') }} event</span></div>@empty <p class="text-sm text-slate-500">Belum ada aktivitas LMS yang dapat ditampilkan.</p>@endforelse</div></section>
        </div>

        @if ($kelas === [])
            <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
                <i class="fa-solid fa-table-columns text-3xl mb-2"></i>
                <p class="text-sm">Belum ada kelas di sistem. Impor log LMS dan susun datanya terlebih dahulu.</p>
            </div>
        @endif

        {{-- ------------------------------------------------ per kelas --}}
        @foreach ($kelas as $k)
            @include('components.analitik.blok-kelas', ['k' => $k])
        @endforeach
    </div>

    <!-- Konten: MAHASISWA -->
    <div id="content-mahasiswa" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'mahasiswa'])>
        <div>
            <h2 class="text-xl font-bold text-navy">Mahasiswa Program Studi</h2>
            <p class="text-xs text-slate-500 mt-0.5">Daftar mahasiswa dan kelas dalam cakupan program studi Anda.</p>
        </div>
        <form method="GET" class="flex flex-wrap gap-3 rounded-2xl border border-slate-200 bg-white p-4">
            <input type="hidden" name="tab" value="mahasiswa"><input name="q" value="{{ request('q') }}" placeholder="Cari nama atau NIM" class="h-10 min-w-[240px] rounded-xl border border-slate-200 px-3 text-sm">
            <select name="status_ews" class="h-10 rounded-xl border border-slate-200 px-3 text-sm"><option value="">Semua status EWS</option><option value="high" @selected(request('status_ews') === 'high')>Bahaya</option><option value="medium" @selected(request('status_ews') === 'medium')>Waspada</option><option value="low" @selected(request('status_ews') === 'low')>Aman</option></select>
            <button class="h-10 rounded-xl bg-navy px-4 text-sm font-semibold text-white">Cari</button>
        </form>
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto">
            <table class="w-full text-sm">
                <thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500">
                    <tr><th class="px-5 py-3">NIM</th><th class="px-5 py-3">Nama</th><th class="px-5 py-3">Kelas</th><th class="px-5 py-3">Aktivitas</th><th class="px-5 py-3">Engagement</th><th class="px-5 py-3">Clustering</th><th class="px-5 py-3">EWS</th></tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    @php
                        $qMahasiswa = mb_strtolower(trim((string) request('q')));
                        $statusMahasiswa = request('status_ews');
                        $barisMahasiswa = collect($kelas)->flatMap(fn ($kelasStat) => collect($kelasStat['mahasiswa'] ?? [])->map(fn ($mhs) => $mhs + ['kelasLabel' => $kelasStat['kelasNama'] ?? '—']))
                            ->filter(fn ($mhs) => $qMahasiswa === '' || str_contains(mb_strtolower((string) ($mhs['nama'] ?? '')), $qMahasiswa) || str_contains(mb_strtolower((string) ($mhs['nim'] ?? '')), $qMahasiswa))
                            ->filter(fn ($mhs) => $statusMahasiswa === null || $statusMahasiswa === '' || ($mhs['level'] ?? null) === $statusMahasiswa)
                            ->values();
                    @endphp
                    @forelse ($barisMahasiswa as $mhs)
                        <tr><td class="px-5 py-3 font-semibold text-navy">{{ $mhs['nim'] }}</td><td class="px-5 py-3">{{ $mhs['nama'] }}</td><td class="px-5 py-3 text-slate-500">{{ $mhs['kelasLabel'] }}</td><td class="px-5 py-3">{{ number_format($mhs['event'] ?? 0, 0, ',', '.') }}</td><td class="px-5 py-3">{{ ($mhs['engagement'] ?? null) === null ? '—' : round($mhs['engagement'] * 100).'%' }}</td><td class="px-5 py-3">{{ $mhs['klaster'] ?? '—' }}</td><td class="px-5 py-3 font-semibold {{ ($mhs['level'] ?? null) === 'high' ? 'text-rose-600' : (($mhs['level'] ?? null) === 'medium' ? 'text-amber-600' : 'text-emerald-600') }}">{{ match($mhs['level'] ?? null) { 'high' => 'Bahaya', 'medium' => 'Waspada', 'low' => 'Aman', default => 'Belum dihitung' } }}</td></tr>
                    @empty
                        <tr><td colspan="7" class="px-5 py-8 text-center text-slate-500">Belum ada data mahasiswa yang sesuai atau hasil analitik belum tersedia.</td></tr>
                    @endforelse
                </tbody>
            </table>
        </div>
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

                return [
                    'nomor_induk' => $dosen->nomor_induk,
                    'nama' => $dosen->nama,
                    'email' => $dosen->email,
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
            $totalDosenBerisiko = $daftarDosen->filter(fn ($d) => $d['risiko_tinggi'] > 0 || $d['perhatian'] > 0)->count();
            $dosenAktifLog = $daftarDosen->filter(fn ($d) => $d['log_total'] > 0)->count();
        @endphp

        <div>
            <h2 class="text-xl font-bold text-navy">Dosen Program Studi</h2>
            <p class="text-xs text-slate-500 mt-0.5">Pemantauan aktivitas dosen dan sebaran risiko mahasiswa pada kelas yang diampu. Kolom aktivitas menampilkan event LMS yang dilakukan dosen (dari log yang diimpor). Halaman ini untuk pemantauan, bukan mengubah nilai atau aktivitas pembelajaran.</p>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <p class="text-[11px] uppercase tracking-wider text-slate-500">Total dosen</p>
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
                    <tr><td colspan="11" class="px-5 py-8 text-center text-slate-500">Belum ada data dosen pada program studi ini.</td></tr>
                @endforelse
                </tbody>
            </table>
        </div>
    </div>

    <!-- Konten: MATA KULIAH -->
    <div id="content-mata-kuliah" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'mata-kuliah'])>
        <div><h2 class="text-xl font-bold text-navy">Mata Kuliah</h2><p class="text-xs text-slate-500 mt-0.5">Daftar mata kuliah, dosen pengampu, kelas, dan aktivitas pembelajaran.</p></div>
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto"><table class="w-full text-sm"><thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500"><tr><th class="px-5 py-3">Kode</th><th class="px-5 py-3">Mata Kuliah</th><th class="px-5 py-3">Semester</th><th class="px-5 py-3">Kelas</th><th class="px-5 py-3">Mahasiswa</th><th class="px-5 py-3">Dosen Pengampu</th></tr></thead><tbody class="divide-y divide-slate-100">
            @forelse ($kaprodiData['mataKuliah'] as $mk)
                <tr><td class="px-5 py-3 font-semibold text-navy">{{ $mk->kode }}</td><td class="px-5 py-3">{{ $mk->nama }}</td><td class="px-5 py-3">{{ $mk->semester ?: '—' }}</td><td class="px-5 py-3">{{ $mk->kelas->count() }}</td><td class="px-5 py-3">{{ $mk->kelas->flatMap->mahasiswa->unique('nim')->count() }}</td><td class="px-5 py-3 text-slate-500">{{ $mk->kelas->flatMap->dosen->pluck('nama')->unique()->join(', ') ?: 'Belum ditetapkan' }}</td></tr>
            @empty
                <tr><td colspan="6" class="px-5 py-8 text-center text-slate-500">Belum ada mata kuliah pada program studi ini.</td></tr>
            @endforelse
        </tbody></table></div>
    </div>

    <!-- Konten: EWS -->
    <div id="content-ews" @class([
        'tab-content space-y-6',
        'hidden' => ($tabAktif ?? 'dashboard') !== 'ews',
    ])>
        @php $ewsAnalyzed = array_sum($kaprodiData['ews']); @endphp
        <div><h2 class="text-xl font-bold text-navy">Early Warning System</h2><p class="text-xs text-slate-500 mt-0.5">Mahasiswa yang membutuhkan perhatian berdasarkan hasil analitik yang tersedia.</p></div>
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            @foreach (['high' => ['Bahaya', 'text-rose-600'], 'medium' => ['Waspada', 'text-amber-600'], 'low' => ['Aman', 'text-emerald-600']] as $level => [$label, $warna])
                <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">{{ $label }}</p><p class="text-2xl font-bold {{ $warna }} mt-1">{{ $ewsAnalyzed === 0 ? '—' : number_format($kaprodiData['ews'][$level], 0, ',', '.') }}</p></div>
            @endforeach
            <div class="rounded-xl border border-slate-200 bg-white p-4"><p class="text-[11px] uppercase tracking-wider text-slate-500">Total dianalisis</p><p class="text-2xl font-bold text-navy mt-1">{{ $ewsAnalyzed === 0 ? '—' : number_format($ewsAnalyzed, 0, ',', '.') }}</p></div>
        </div>
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto"><table class="w-full text-sm"><thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500"><tr><th class="px-5 py-3">Mahasiswa</th><th class="px-5 py-3">Mata Kuliah</th><th class="px-5 py-3">Status</th></tr></thead><tbody class="divide-y divide-slate-100">
            @foreach (collect($kelas)->flatMap(fn ($k) => collect($k['mahasiswa'] ?? [])->map(fn ($m) => $m + ['mataKuliah' => $k['nama'] ?? '—']))->filter(fn ($m) => in_array($m['level'] ?? null, ['high', 'medium'], true))->take(20) as $mhs)
                <tr><td class="px-5 py-3"><span class="font-semibold text-navy">{{ $mhs['nama'] }}</span><span class="block text-xs text-slate-500">{{ $mhs['nim'] }}</span></td><td class="px-5 py-3">{{ $mhs['mataKuliah'] }}</td><td class="px-5 py-3 font-semibold {{ ($mhs['level'] ?? '') === 'high' ? 'text-rose-600' : 'text-amber-600' }}">{{ ($mhs['level'] ?? '') === 'high' ? 'Bahaya' : 'Waspada' }}</td></tr>
            @endforeach
        </tbody></table></div>
    </div>

    <!-- Konten: LAPORAN -->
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
@endsection
