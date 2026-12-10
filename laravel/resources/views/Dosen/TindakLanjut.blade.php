{{--
    Tab "Tindak Lanjut" (pengguna Dosen).

    Tujuan tab ini: menjawab "mahasiswa berisiko mana yang sudah saya
    tangani, dan mana yang belum?" — pertanyaan yang tidak terjawab kalau
    riwayat hanya muncul satu per satu di modal tab EWS.

    Data berasal dari $keaktifan (StatistikKeaktifan) yang sama dengan tab
    Keaktifan dan EWS, ditambah peta tindak lanjut yang sudah ditempelkan
    DashboardController. Tidak ada pemanggilan analytics tambahan.

    Tab ini hanya menampilkan mahasiswa yang relevan: berstatus At-Risk /
    Perhatian, atau pernah ditandai "dihubungi". Mahasiswa Aman yang belum
    pernah ditindaklanjuti tidak ikut, supaya daftar ini tidak berubah
    menjadi salinan tab Keaktifan.

    Perubahan status tetap dilakukan di tab EWS (form tindak lanjut), lalu
    hasilnya tampil di sini. Bagian ini berada di dalam
    <div id="content-tindak-lanjut"> milik Dosen/Dashboard.blade.php.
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

    $statusTerpilih = request()->string('status_tl')->trim()->value() ?: 'semua';
    $statusTerpilih = in_array($statusTerpilih, ['semua', 'perlu', 'dihubungi'], true) ? $statusTerpilih : 'semua';

    $semuaBaris = collect($keaktifan['baris'] ?? []);

    $perluPerhatian = fn (array $mhs): bool => in_array($mhs['ews']['kode'] ?? 'belum', ['high', 'medium'], true);
    $sudahDihubungi = fn (array $mhs): bool => ($mhs['tindak_lanjut']['status'] ?? 'belum') === 'dihubungi';

    $jumlahPerlu = $semuaBaris->filter($perluPerhatian)->count();
    $jumlahDihubungi = $semuaBaris->filter($sudahDihubungi)->count();
    $jumlahBelum = $semuaBaris->filter(fn (array $mhs): bool => $perluPerhatian($mhs) && ! $sudahDihubungi($mhs))->count();

    $baris = $semuaBaris->filter(fn (array $mhs): bool => $perluPerhatian($mhs) || $sudahDihubungi($mhs));

    if ($statusTerpilih === 'perlu') {
        $baris = $baris->filter(fn (array $mhs): bool => $perluPerhatian($mhs) && ! $sudahDihubungi($mhs));
    } elseif ($statusTerpilih === 'dihubungi') {
        $baris = $baris->filter($sudahDihubungi);
    }
@endphp

<div class="flex flex-wrap items-start justify-between gap-3">
    <div>
        <h2 class="text-xl font-bold text-navy">Tindak Lanjut</h2>
        <p class="text-xs text-slate-500 mt-0.5">
            Riwayat mahasiswa berisiko yang sudah dihubungi dan yang masih menunggu tindakan.
            Status diubah lewat tab EWS.
        </p>
    </div>
    <div class="text-[11px] text-slate-500 bg-white border border-slate-200 rounded-xl px-3 py-2">
        <i class="fa-regular fa-clock mr-1"></i>
        {{ $keaktifan['rentang']['label'] ?? 'Semua periode' }}
    </div>
</div>

{{-- -------------------------------------------------- ringkasan --}}
<div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
    <div class="rounded-xl border border-slate-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Perlu perhatian</p>
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
        </div>
        <p class="text-2xl font-bold text-navy mt-1">{{ number_format($jumlahPerlu, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">At-Risk dan Perhatian</p>
    </div>

    <div class="rounded-xl border border-rose-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Belum ditindaklanjuti</p>
            <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
        </div>
        <p class="text-2xl font-bold text-rose-600 mt-1">{{ number_format($jumlahBelum, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Masih perlu dihubungi</p>
    </div>

    <div class="rounded-xl border border-emerald-200 bg-white shadow-sm p-4">
        <div class="flex items-center justify-between">
            <p class="text-[11px] uppercase tracking-wider text-slate-500">Sudah dihubungi</p>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
        </div>
        <p class="text-2xl font-bold text-emerald-600 mt-1">{{ number_format($jumlahDihubungi, 0, ',', '.') }}</p>
        <p class="text-[11px] text-slate-500 mt-0.5">Sudah ada catatan tindak lanjut</p>
    </div>
</div>

{{-- -------------------------------------------------- filter --}}
<form method="GET" class="flex flex-wrap items-end gap-3">
    <input type="hidden" name="tab" value="tindak-lanjut">

    <div class="min-w-[210px]">
        <label for="tl-mk" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Mata Kuliah</label>
        <select id="tl-mk" name="mata_kuliah" onchange="this.form.submit()"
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
        <label for="tl-jenis" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Jenis Kelas</label>
        <select id="tl-jenis" name="jenis" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanJenis'] ?? [] as $jenis)
                <option value="{{ $jenis }}" @selected(($keaktifan['filter']['jenis'] ?? null) === $jenis)>{{ $jenis }}</option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[210px]">
        <label for="tl-kelas" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Kelas</label>
        <select id="tl-kelas" name="kelas_id" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="">Semua</option>
            @foreach ($keaktifan['filter']['pilihanKelas'] ?? [] as $k)
                <option value="{{ $k['id'] }}" @selected((int) ($keaktifan['filter']['kelas_id'] ?? 0) === (int) $k['id'])>
                    {{ $k['label'] }}
                </option>
            @endforeach
        </select>
    </div>

    <div class="min-w-[170px]">
        <label for="tl-status" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Status Tindak Lanjut</label>
        <select id="tl-status" name="status_tl" onchange="this.form.submit()"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
            <option value="semua" @selected($statusTerpilih === 'semua')>Semua</option>
            <option value="perlu" @selected($statusTerpilih === 'perlu')>Belum ditindaklanjuti</option>
            <option value="dihubungi" @selected($statusTerpilih === 'dihubungi')>Sudah dihubungi</option>
        </select>
    </div>

    <div class="min-w-[180px]">
        <label for="tl-cari" class="block text-[11px] uppercase tracking-wider text-slate-500 mb-1.5">Cari</label>
        <input id="tl-cari" type="search" name="q" value="{{ $keaktifan['filter']['q'] ?? '' }}"
            placeholder="NIM atau nama"
            class="w-full bg-white border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-navy placeholder:text-slate-400 focus:border-royal focus:ring-1 focus:ring-royal focus:outline-none">
    </div>

    <button type="submit"
        class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
        <i class="fa-solid fa-magnifying-glass mr-1.5"></i>Cari
    </button>

    @if (($keaktifan['filter']['q'] ?? null) !== null || $statusTerpilih !== 'semua')
        <a href="{{ route('dosen.dashboard', ['tab' => 'tindak-lanjut']) }}"
            class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">Reset</a>
    @endif
</form>

{{-- -------------------------------------------------- tabel --}}
<div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
    <div class="px-5 py-4 border-b border-slate-200">
        <h3 class="text-sm font-bold text-navy">Daftar Tindak Lanjut</h3>
        <p class="text-[11px] text-slate-500 mt-0.5">
            Menampilkan {{ number_format($baris->count(), 0, ',', '.') }} mahasiswa.
            Hanya mahasiswa At-Risk/Perhatian atau yang pernah dihubungi.
        </p>
    </div>

    @if ($baris->isEmpty())
        <div class="px-5 py-10 text-center">
            <i class="fa-regular fa-circle-check text-3xl text-emerald-400"></i>
            <p class="mt-3 text-sm font-semibold text-navy">Tidak ada tindak lanjut pada filter ini.</p>
            <p class="mt-1 text-xs text-slate-500">
                Kalau ada mahasiswa berisiko, buka tab EWS lalu tandai "dihubungi" agar riwayatnya muncul di sini.
            </p>
        </div>
    @else
        <div class="overflow-x-auto">
            <table class="w-full text-sm text-slate-700">
                <thead class="text-left text-[11px] uppercase tracking-wider text-slate-500 bg-slate-50">
                    <tr>
                        <th class="px-3 py-3 font-medium text-center">No</th>
                        <th class="px-3 py-3 font-medium">Mahasiswa</th>
                        <th class="px-3 py-3 font-medium">Kelas</th>
                        <th class="px-3 py-3 font-medium">Status EWS</th>
                        <th class="px-3 py-3 font-medium text-right">Risiko</th>
                        <th class="px-3 py-3 font-medium">Tindak Lanjut</th>
                        <th class="px-3 py-3 font-medium">Catatan</th>
                        <th class="px-3 py-3 font-medium">Terakhir</th>
                        <th class="px-3 py-3 font-medium text-center">Aksi</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-200">
                    @foreach ($baris->values() as $no => $mhs)
                        @php
                            $tl = $mhs['tindak_lanjut'] ?? [];
                            $statusBaris = $tl['status'] ?? 'belum';
                            // Dua kelas dari mata kuliah berbeda bisa punya nama
                            // yang sama ("Kelas A Malam"), sehingga label dari
                            // RekapTugas tampil ganda. Di tab ini cukup satu.
                            $labelKelas = collect(explode(', ', (string) ($mhs['kelas'] ?? '')))
                                ->filter()
                                ->unique()
                                ->join(', ');
                        @endphp
                        <tr class="hover:bg-slate-50">
                            <td class="px-3 py-2.5 text-center text-slate-700">{{ $no + 1 }}</td>
                            <td class="px-3 py-2.5 whitespace-nowrap">
                                <p class="font-semibold text-navy">{{ $mhs['nama'] }}</p>
                                <p class="font-mono text-[11px] text-slate-500">{{ $mhs['nim'] }}</p>
                            </td>
                            <td class="px-3 py-2.5 text-xs text-slate-700 whitespace-nowrap">{{ $labelKelas }}</td>
                            <td class="px-3 py-2.5">
                                <span @class([
                                    'text-[11px] rounded-full border px-2 py-0.5 whitespace-nowrap',
                                    $warnaEws[$mhs['ews']['warna']] ?? $warnaEws['abu'],
                                ])>{{ $mhs['ews']['label'] ?? 'Belum dihitung' }}</span>
                            </td>
                            <td class="px-3 py-2.5 text-right text-slate-700">
                                {{ ($mhs['risk'] ?? null) === null ? '—' : number_format($mhs['risk'] * 100, 1, ',', '.').'%' }}
                            </td>
                            <td class="px-3 py-2.5">
                                <span @class([
                                    'text-[11px] rounded-full border px-2 py-0.5 whitespace-nowrap',
                                    'bg-emerald-50 text-emerald-700 border-emerald-200' => $statusBaris === 'dihubungi',
                                    'bg-amber-50 text-amber-700 border-amber-200' => $statusBaris !== 'dihubungi',
                                ])>
                                    {{ $statusBaris === 'dihubungi' ? 'Sudah dihubungi' : 'Belum ditindaklanjuti' }}
                                </span>
                            </td>
                            <td class="px-3 py-2.5 text-xs text-slate-600 max-w-[220px]">
                                {{ $tl['catatan'] ?: '—' }}
                            </td>
                            <td class="px-3 py-2.5 text-xs text-slate-500 whitespace-nowrap">
                                {{ $tl['ditindaklanjuti_at'] ?? '—' }}
                            </td>
                            <td class="px-3 py-2.5 text-center">
                                <a href="{{ route('dosen.dashboard', array_filter([
                                    'tab' => 'ews',
                                    'mata_kuliah' => $keaktifan['filter']['mata_kuliah'] ?? null,
                                    'jenis' => $keaktifan['filter']['jenis'] ?? null,
                                    'kelas_id' => $keaktifan['filter']['kelas_id'] ?? null,
                                    'q' => $mhs['nim'],
                                ], fn ($v) => $v !== null && $v !== '')) }}"
                                    class="inline-flex items-center gap-1 text-[11px] font-semibold text-royal hover:text-navy whitespace-nowrap">
                                    <i class="fa-solid fa-pen-to-square"></i> Ubah di EWS
                                </a>
                            </td>
                        </tr>
                    @endforeach
                </tbody>
            </table>
        </div>
    @endif
</div>
