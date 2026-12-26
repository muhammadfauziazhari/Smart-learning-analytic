<div class="space-y-6">
    @php($kodeMataKuliahDipilih = $pemantauanUnggahan['kodeMataKuliahDipilih'])
    <div>
        <h2 class="text-xl font-bold text-navy">Pemantauan Unggahan</h2>
        <p class="mt-0.5 text-xs text-slate-500">
            Pilih mata kuliah untuk melihat dosen, kelas, dan ringkasan unggahan yang dikenali dari log.
        </p>
    </div>

    <form method="GET" action="{{ route('kaprodi.dashboard') }}" class="flex flex-wrap items-end gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <input type="hidden" name="tab" value="pemantauan-unggahan">
        <div class="min-w-[240px] flex-1">
            <label for="pemantauan-mata-kuliah" class="mb-1.5 block text-xs font-semibold text-slate-600">Mata kuliah</label>
            <select id="pemantauan-mata-kuliah" name="pemantauan_mata_kuliah"
                class="h-10 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-navy focus:border-royal focus:bg-white focus:outline-none">
                <option value="" @selected(! $kodeMataKuliahDipilih)>Pilih mata kuliah</option>
                @foreach (($kaprodiData['mataKuliahOptions'] ?? []) as $mataKuliah)
                    <option value="{{ $mataKuliah->kode }}" @selected($kodeMataKuliahDipilih === $mataKuliah->kode)>
                        {{ $mataKuliah->kode }} - {{ $mataKuliah->nama }}
                    </option>
                @endforeach
            </select>
        </div>
        <button type="submit"
            class="h-10 rounded-xl bg-[#0F3C8A] px-5 text-xs font-semibold text-white transition-colors hover:bg-[#0B1B3D]">
            Tampilkan data
        </button>
    </form>

    @if (! $kodeMataKuliahDipilih)
        <div role="status" class="rounded-2xl border border-blue-200 bg-blue-50 p-5 text-sm text-blue-800">
            Pilih mata kuliah terlebih dahulu untuk menampilkan data pemantauan unggahan.
        </div>
    @else
    <section class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div class="border-b border-slate-100 px-5 py-4">
            <h3 class="text-sm font-bold text-navy">Dosen terdeteksi membuat tugas untuk kelas</h3>
            <p class="mt-0.5 text-[11px] text-slate-500">
                Kelas dikenali dari konteks log pembuatan tugas, dikelompokkan menurut dosen, mata kuliah, dan periode.
            </p>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-sm">
                <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                    <tr>
                        <th class="px-5 py-3">Dosen</th>
                        <th class="px-5 py-3">Mata kuliah</th>
                        <th class="px-5 py-3">Kelas dari konteks</th>
                        <th class="px-5 py-3">Periode log</th>
                        <th class="px-5 py-3">Log tugas</th>
                        <th class="px-5 py-3">Terakhir dibuat</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    @forelse ($pemantauanUnggahan['pengampuTerdeteksi'] as $barisPengampu)
                        <tr>
                            <td class="whitespace-nowrap px-5 py-3 font-medium text-navy">{{ $barisPengampu['dosen'] }}</td>
                            <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                {{ $barisPengampu['kodeMataKuliah'] }}{{ $barisPengampu['namaMataKuliah'] ? ' - '.$barisPengampu['namaMataKuliah'] : '' }}
                            </td>
                            <td class="whitespace-nowrap px-5 py-3 text-slate-600">{{ $barisPengampu['kelas'] }}</td>
                            <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                {{ $barisPengampu['tahunAkademik'] ?? '—' }}
                                {{ $barisPengampu['semester'] ? ' · Semester '.$barisPengampu['semester'] : '' }}
                            </td>
                            <td class="px-5 py-3 text-slate-600">{{ number_format($barisPengampu['jumlahLog'], 0, ',', '.') }}</td>
                            <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                {{ $barisPengampu['terakhirDibuat']->translatedFormat('d M Y H:i') }}
                            </td>
                        </tr>
                    @empty
                        <tr>
                            <td colspan="6" class="px-5 py-8 text-center text-sm text-slate-500">
                                Belum ada log pembuatan tugas dengan konteks kelas yang dapat dikenali.
                            </td>
                        </tr>
                    @endforelse
                </tbody>
            </table>
        </div>
        <p class="border-t border-slate-100 px-5 py-3 text-[11px] text-amber-700">
            Penandaan ini hanya inferensi untuk pemantauan dari log tugas; data pengampu resmi kelas tidak diubah.
            @if ($pemantauanUnggahan['jumlahLogTanpaKonteksKelas'] > 0)
                {{ number_format($pemantauanUnggahan['jumlahLogTanpaKonteksKelas'], 0, ',', '.') }} log tidak menyebut pola kelas yang dapat dikenali dan tidak ditampilkan sebagai pengampu.
            @endif
            @if ($pemantauanUnggahan['jumlahLogSalinanDikecualikan'] > 0)
                {{ number_format($pemantauanUnggahan['jumlahLogSalinanDikecualikan'], 0, ',', '.') }} log bertanda “copy” dikecualikan agar kelas tujuan salinan tidak keliru dianggap sebagai kelas ampuan dosen.
            @endif
        </p>
    </section>

    @php($jadwalKelas = collect($pemantauanUnggahan['matriksPengampu'])->groupBy('jadwalKey'))
    @if ($jadwalKelas->isNotEmpty())
        <section class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 class="text-sm font-bold text-navy">Jadwal pertemuan tiap kelas</h3>
            <p class="mt-1 text-[11px] text-slate-500">
                Isi tanggal pertemuan pertama untuk setiap kelas. Minggu berikutnya diasumsikan berjarak tujuh hari;
                target unggah adalah sehari sebelum sampai hari pertemuan.
            </p>
            <form method="GET" action="{{ route('kaprodi.dashboard') }}" class="mt-4">
                <input type="hidden" name="tab" value="pemantauan-unggahan">
                <input type="hidden" name="pemantauan_mata_kuliah" value="{{ $kodeMataKuliahDipilih }}">
                <div class="overflow-x-auto">
                    <table class="w-full text-sm">
                        <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                            <tr>
                                <th class="px-4 py-3">Dosen terdeteksi</th>
                                <th class="px-4 py-3">Mata kuliah / kelas</th>
                                <th class="px-4 py-3">Tanggal pertemuan pertama</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-100">
                            @foreach ($jadwalKelas as $jadwalKey => $barisJadwal)
                                @php($kelasJadwal = $barisJadwal->first())
                                <tr>
                                    <td class="px-4 py-3 font-medium text-navy">{{ $barisJadwal->pluck('dosen')->unique()->join(', ') }}</td>
                                    <td class="whitespace-nowrap px-4 py-3 text-slate-600">
                                        {{ $kelasJadwal['kodeMataKuliah'] }}{{ $kelasJadwal['namaMataKuliah'] ? ' - '.$kelasJadwal['namaMataKuliah'] : '' }}
                                        / {{ $kelasJadwal['kelas'] }}
                                        @if ($kelasJadwal['tahunAkademik'])
                                            <span class="text-slate-400">({{ $kelasJadwal['tahunAkademik'] }}{{ $kelasJadwal['semester'] ? ', semester '.$kelasJadwal['semester'] : '' }})</span>
                                        @endif
                                    </td>
                                    <td class="px-4 py-3">
                                        <input id="tanggal-pertemuan-{{ $jadwalKey }}" type="date"
                                            name="tanggal_pertemuan[{{ $jadwalKey }}]"
                                            value="{{ $kelasJadwal['tanggalPertemuanInput'] ?? '' }}"
                                            class="h-10 rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-navy focus:border-royal focus:bg-white focus:outline-none">
                                    </td>
                                </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
                <div class="mt-4 flex flex-wrap items-center gap-3">
                    <button type="submit"
                        class="h-10 rounded-xl bg-[#0F3C8A] px-5 text-xs font-semibold text-white transition-colors hover:bg-[#0B1B3D]">
                        Terapkan jadwal semua kelas
                    </button>
                    <a href="{{ route('kaprodi.dashboard', ['tab' => 'pemantauan-unggahan', 'pemantauan_mata_kuliah' => $kodeMataKuliahDipilih]) }}"
                        class="text-xs font-medium text-slate-500 hover:text-navy">
                        Hapus jadwal yang diisi
                    </a>
                </div>
            </form>
        </section>

        <section class="space-y-4">
            <div>
                <h3 class="text-sm font-bold text-navy">Ringkasan unggahan per minggu</h3>
                <p class="mt-1 text-[11px] text-slate-500">
                    Setiap tabel menampilkan dosen dan kelasnya. Tugas dan materi diharapkan setiap minggu.
                    Angka menunjukkan jumlah log unggahan yang tercatat.
                </p>
                <div class="mt-3 flex flex-wrap gap-x-4 gap-y-2 text-[11px] text-slate-500">
                    <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-emerald-500"></span>Tepat waktu</span>
                    <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-rose-500"></span>Terlambat / belum ada log setelah target</span>
                    <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-slate-200"></span>Menunggu target</span>
                </div>
            </div>

            @foreach ($pemantauanUnggahan['matriksPengampu'] as $matriks)
                <section class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
                    <div class="border-b border-slate-100 px-5 py-4">
                        <h4 class="text-sm font-bold text-navy">{{ $matriks['dosen'] }}</h4>
                        <p class="mt-0.5 text-[11px] text-slate-500">
                            {{ $matriks['kodeMataKuliah'] }}{{ $matriks['namaMataKuliah'] ? ' - '.$matriks['namaMataKuliah'] : '' }}
                            / {{ $matriks['kelas'] }}
                            @if ($matriks['tahunAkademik'])
                                · {{ $matriks['tahunAkademik'] }}{{ $matriks['semester'] ? ', semester '.$matriks['semester'] : '' }}
                            @endif
                        </p>
                        @if ($matriks['errorJadwal'])
                            <p role="alert" class="mt-2 text-[11px] font-medium text-rose-700">{{ $matriks['errorJadwal'] }}</p>
                        @elseif ($matriks['jadwalPerkiraan'])
                            <p class="mt-2 text-[11px] text-amber-700">
                                Tanggal awal masih perkiraan sistem: {{ $matriks['tanggalPertemuan'] }}. Isi jadwal aktual pada tabel di atas.
                            </p>
                        @elseif (! $matriks['tanggalPertemuan'])
                            <p class="mt-2 text-[11px] text-amber-700">
                                Jadwal kelas belum diisi; status unggahan belum dihitung sampai tanggal pertemuan pertama ditentukan.
                            </p>
                        @endif
                    </div>
                    <div class="overflow-x-auto">
                        <table class="min-w-[1500px] w-full border-collapse text-center text-[11px]">
                            <thead class="bg-slate-50 text-slate-600">
                                <tr>
                                    <th class="sticky left-0 z-10 min-w-[130px] border-b border-slate-200 bg-slate-50 px-4 py-3 text-left font-semibold">Jenis unggahan</th>
                                    @foreach ($matriks['mingguan'] as $minggu)
                                        <th class="min-w-[72px] border-b border-slate-200 px-2 py-2 font-semibold">
                                            <span class="block whitespace-nowrap">Minggu {{ $minggu['nomor'] }}</span>
                                            <span class="mt-0.5 block whitespace-nowrap text-[10px] font-normal text-slate-400">
                                                {{ $minggu['targetMulai']?->format('d/m') ?? '—' }}–{{ $minggu['targetSampai']?->format('d/m') ?? '—' }}
                                            </span>
                                        </th>
                                    @endforeach
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-100">
                                @foreach (['tugas' => 'Tugas', 'materi' => 'Materi'] as $jenis => $labelJenis)
                                    <tr>
                                        <th class="sticky left-0 z-10 border-b border-slate-100 bg-white px-4 py-3 text-left font-semibold text-navy">{{ $labelJenis }}</th>
                                        @foreach ($matriks['mingguan'] as $minggu)
                                            @php($sel = $minggu[$jenis])
                                            <td class="border-b border-slate-100 px-2 py-2">
                                                <span title="{{ $sel['title'] }}" aria-label="{{ $sel['title'] }}" @class([
                                                    'mx-auto flex h-7 w-7 items-center justify-center rounded-md text-[11px] font-semibold',
                                                    'bg-emerald-500 text-white' => $sel['status'] === 'tepat_waktu',
                                                    'bg-rose-500 text-white' => $sel['status'] === 'terlambat',
                                                    'bg-slate-100 text-slate-400' => $sel['status'] === 'menunggu',
                                                    'bg-amber-100 text-amber-700' => in_array($sel['status'], ['jadwal_tidak_valid', 'jadwal_belum_tersedia'], true),
                                                ])>{{ $sel['jumlah'] }}</span>
                                            </td>
                                        @endforeach
                                    </tr>
                                @endforeach
                            </tbody>
                        </table>
                    </div>
                </section>
            @endforeach
            <p class="text-[11px] text-amber-700">
                Target tiap minggu adalah sehari sebelum sampai hari pertemuan, pukul 23.59.
                Status tanpa log hanya berdasarkan data Moodle yang diimpor; materi hanya dapat dinilai jika log pembuatannya menyebut konteks kelas.
            </p>
        </section>
    @endif

    @if ($kodeMataKuliahDipilih === 'IF209' && ! $pemantauanUnggahan['kelas'])
        <div role="status" class="rounded-2xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-800">
            Data dosen atau kelas pilot belum ditemukan, jadi aktivitas unggahan belum dapat ditampilkan.
        </div>
    @elseif ($kodeMataKuliahDipilih === 'IF209' && $pemantauanUnggahan['kelas'])
        <section class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
            <div class="border-b border-slate-100 px-5 py-4">
                <h3 class="text-sm font-bold text-navy">Rincian tugas yang tercatat</h3>
                <p class="mt-0.5 text-[11px] text-slate-500">Hanya aktivitas yang teridentifikasi untuk kelas C Pagi; salinan kelas Malam dikecualikan.</p>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-sm">
                    <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                        <tr>
                            <th class="px-5 py-3">Minggu</th>
                            <th class="px-5 py-3">Nama tugas</th>
                            <th class="px-5 py-3">Rentang target</th>
                            <th class="px-5 py-3">Dibuat di LMS</th>
                            <th class="px-5 py-3">Status</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        @forelse ($pemantauanUnggahan['tugas'] as $tugas)
                            <tr>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $tugas['minggu'] ? 'Minggu '.$tugas['minggu'] : '—' }}
                                </td>
                                <td class="min-w-[260px] px-5 py-3 font-medium text-navy">{{ $tugas['nama'] }}</td>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $tugas['targetMulai']?->translatedFormat('d M Y') ?? '—' }} – {{ $tugas['target']?->translatedFormat('d M Y') ?? '—' }}
                                </td>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $tugas['dibuat']->translatedFormat('d M Y H:i') }}
                                </td>
                                <td class="whitespace-nowrap px-5 py-3">
                                    <span @class([
                                        'inline-flex rounded-full px-2.5 py-1 text-[11px] font-semibold',
                                        'bg-emerald-50 text-emerald-700' => $tugas['status'] === 'tepat_waktu',
                                        'bg-rose-50 text-rose-700' => $tugas['status'] === 'terlambat',
                                        'bg-amber-50 text-amber-700' => in_array($tugas['status'], ['jadwal_tidak_valid', 'minggu_tidak_diketahui', 'jadwal_belum_tersedia'], true),
                                    ])>{{ $tugas['labelStatus'] }}</span>
                                </td>
                            </tr>
                        @empty
                            <tr>
                                <td colspan="5" class="px-5 py-8 text-center text-sm text-slate-500">
                                    Belum ada log pembuatan tugas yang dapat dipasangkan dengan kelas C Pagi.
                                </td>
                            </tr>
                        @endforelse
                    </tbody>
                </table>
            </div>
        </section>

        <section class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
            <div class="border-b border-slate-100 px-5 py-4">
                <h3 class="text-sm font-bold text-navy">Rincian materi</h3>
                <p class="mt-0.5 text-[11px] text-slate-500">Log materi yang terkait langsung dengan kelas C Pagi.</p>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-sm">
                    <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                        <tr>
                            <th class="px-5 py-3">Minggu</th>
                            <th class="px-5 py-3">Nama materi</th>
                            <th class="px-5 py-3">Rentang target</th>
                            <th class="px-5 py-3">Dibuat di LMS</th>
                            <th class="px-5 py-3">Status</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        @forelse ($pemantauanUnggahan['materi'] as $materi)
                            <tr>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $materi['minggu'] ? 'Minggu '.$materi['minggu'] : '—' }}
                                </td>
                                <td class="min-w-[260px] px-5 py-3 font-medium text-navy">{{ $materi['nama'] }}</td>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $materi['targetMulai']?->translatedFormat('d M Y') ?? '—' }} – {{ $materi['target']?->translatedFormat('d M Y') ?? '—' }}
                                </td>
                                <td class="whitespace-nowrap px-5 py-3 text-slate-600">
                                    {{ $materi['dibuat']->translatedFormat('d M Y H:i') }}
                                </td>
                                <td class="whitespace-nowrap px-5 py-3">
                                    <span @class([
                                        'inline-flex rounded-full px-2.5 py-1 text-[11px] font-semibold',
                                        'bg-emerald-50 text-emerald-700' => $materi['status'] === 'tepat_waktu',
                                        'bg-rose-50 text-rose-700' => $materi['status'] === 'terlambat',
                                        'bg-amber-50 text-amber-700' => in_array($materi['status'], ['jadwal_tidak_valid', 'minggu_tidak_diketahui', 'jadwal_belum_tersedia'], true),
                                    ])>{{ $materi['labelStatus'] }}</span>
                                </td>
                            </tr>
                        @empty
                            <tr>
                                <td colspan="5" class="px-5 py-8 text-center text-sm text-slate-500">
                                    Log saat ini belum mencatat pembuatan/unggah awal materi yang bisa dikaitkan dengan kelas C Pagi.
                                </td>
                            </tr>
                        @endforelse
                    </tbody>
                </table>
            </div>
            @if ($pemantauanUnggahan['jumlahPerubahanTidakTeratribusi'] > 0)
                <p class="border-t border-slate-100 px-5 py-3 text-xs text-amber-700">
                    Ada {{ $pemantauanUnggahan['jumlahPerubahanTidakTeratribusi'] }} log perubahan file pada mata kuliah ini,
                    tetapi log tidak menyebut kelas C Pagi dan bukan catatan unggah awal. Perubahan itu tidak dipakai untuk menilai ketepatan.
                </p>
            @endif
        </section>
    @endif
    @endif
</div>
