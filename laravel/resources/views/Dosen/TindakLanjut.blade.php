{{--
    Konten tab "Tindak Lanjut" untuk Dosen.

    Tujuan: melihat mahasiswa berisiko yang sudah/ belum ditindaklanjuti
    tanpa membuka modal EWS satu per satu.

    Sumber data: $keaktifan['baris'] (sudah berisi level/risk EWS dan
    tindak_lanjut yang digabung di DashboardController).
--}}
@php
    $baris = collect($keaktifan['baris'] ?? []);
    $q = request()->string('q_tl')->trim()->value();
    $statusTl = request()->string('status_tl')->trim()->value();
    $levelTl = request()->string('level_tl')->trim()->value();

    $daftar = $baris
        ->filter(function ($b) {
            $level = $b['level'] ?? null;
            $status = $b['tindak_lanjut']['status'] ?? 'belum';

            // Fokus ke mahasiswa yang memang perlu perhatian, atau yang sudah
            // pernah ditandai agar riwayatnya tetap terlihat.
            return in_array($level, ['high', 'medium'], true) || $status === 'dihubungi';
        })
        ->when($q, function ($items) use ($q) {
            $needle = mb_strtolower($q);

            return $items->filter(fn ($b) =>
                str_contains(mb_strtolower($b['nama'] ?? ''), $needle)
                || str_contains(mb_strtolower($b['nim'] ?? ''), $needle)
            );
        })
        ->when(in_array($statusTl, ['belum', 'dihubungi'], true), fn ($items) =>
            $items->filter(fn ($b) => ($b['tindak_lanjut']['status'] ?? 'belum') === $statusTl)
        )
        ->when(in_array($levelTl, ['high', 'medium', 'low'], true), fn ($items) =>
            $items->filter(fn ($b) => ($b['level'] ?? null) === $levelTl)
        )
        ->values();

    $perluPerhatian = $baris->filter(fn ($b) => in_array($b['level'] ?? null, ['high', 'medium'], true))->count();
    $sudahDihubungi = $baris->filter(fn ($b) => ($b['tindak_lanjut']['status'] ?? 'belum') === 'dihubungi')->count();
    $belumDitindak = $baris->filter(fn ($b) =>
        in_array($b['level'] ?? null, ['high', 'medium'], true)
        && ($b['tindak_lanjut']['status'] ?? 'belum') !== 'dihubungi'
    )->count();

    $labelLevel = [
        'high' => ['label' => 'At-Risk', 'kelas' => 'bg-rose-50 text-rose-700 border-rose-200'],
        'medium' => ['label' => 'Perhatian', 'kelas' => 'bg-amber-50 text-amber-700 border-amber-200'],
        'low' => ['label' => 'Aman', 'kelas' => 'bg-emerald-50 text-emerald-700 border-emerald-200'],
    ];
@endphp

<div class="space-y-6">
    <div>
        <h2 class="text-xl font-bold text-navy">Tindak Lanjut Mahasiswa</h2>
        <p class="text-sm text-slate-500 mt-1">
            Pantau mahasiswa yang perlu perhatian dan catat mana yang sudah dihubungi.
            Daftar ini memakai data risiko/EWS yang tersedia.
        </p>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <p class="text-[11px] uppercase tracking-wider text-slate-500 font-semibold">Perlu perhatian</p>
            <p class="mt-2 text-3xl font-extrabold text-navy">{{ number_format($perluPerhatian, 0, ',', '.') }}</p>
            <p class="mt-1 text-xs text-slate-500">Mahasiswa berstatus At-Risk atau Perhatian.</p>
        </div>
        <div class="rounded-2xl border border-rose-200 bg-rose-50/60 p-5 shadow-sm">
            <p class="text-[11px] uppercase tracking-wider text-rose-700 font-semibold">Belum ditindaklanjuti</p>
            <p class="mt-2 text-3xl font-extrabold text-rose-700">{{ number_format($belumDitindak, 0, ',', '.') }}</p>
            <p class="mt-1 text-xs text-rose-700/80">Perlu perhatian tetapi belum ditandai dihubungi.</p>
        </div>
        <div class="rounded-2xl border border-emerald-200 bg-emerald-50/60 p-5 shadow-sm">
            <p class="text-[11px] uppercase tracking-wider text-emerald-700 font-semibold">Sudah dihubungi</p>
            <p class="mt-2 text-3xl font-extrabold text-emerald-700">{{ number_format($sudahDihubungi, 0, ',', '.') }}</p>
            <p class="mt-1 text-xs text-emerald-700/80">Mahasiswa yang sudah punya catatan tindak lanjut.</p>
        </div>
    </div>

    <form method="GET" class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm flex flex-wrap gap-3 items-end">
        <input type="hidden" name="tab" value="tindak-lanjut">
        <input type="hidden" name="mata_kuliah" value="{{ request('mata_kuliah') }}">
        <input type="hidden" name="jenis" value="{{ request('jenis') }}">
        <input type="hidden" name="asal" value="{{ request('asal') }}">
        <input type="hidden" name="kelas_id" value="{{ request('kelas_id') }}">
        <input type="hidden" name="dari" value="{{ request('dari') }}">
        <input type="hidden" name="sampai" value="{{ request('sampai') }}">

        <label class="block">
            <span class="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">Cari</span>
            <input type="text" name="q_tl" value="{{ $q }}" placeholder="Nama atau NIM"
                class="h-10 w-56 rounded-xl border border-slate-200 px-3 text-sm text-navy placeholder:text-slate-400">
        </label>

        <label class="block">
            <span class="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">Status EWS</span>
            <select name="level_tl" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy">
                <option value="">Semua status</option>
                <option value="high" @selected($levelTl === 'high')>At-Risk</option>
                <option value="medium" @selected($levelTl === 'medium')>Perhatian</option>
                <option value="low" @selected($levelTl === 'low')>Aman</option>
            </select>
        </label>

        <label class="block">
            <span class="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">Tindak lanjut</span>
            <select name="status_tl" class="h-10 rounded-xl border border-slate-200 px-3 text-sm text-navy">
                <option value="">Semua</option>
                <option value="belum" @selected($statusTl === 'belum')>Belum ditindaklanjuti</option>
                <option value="dihubungi" @selected($statusTl === 'dihubungi')>Sudah dihubungi</option>
            </select>
        </label>

        <button type="submit" class="h-10 rounded-xl bg-navy px-4 text-sm font-semibold text-white">Terapkan</button>
        <a href="{{ route('dosen.dashboard', ['tab' => 'tindak-lanjut']) }}"
            class="h-10 inline-flex items-center rounded-xl border border-slate-200 px-4 text-sm font-semibold text-slate-600 hover:bg-slate-50">
            Reset
        </a>
    </form>

    <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto">
        <table class="min-w-full text-sm">
            <thead class="bg-slate-50 text-slate-600">
                <tr>
                    <th class="px-4 py-3 text-left font-semibold">Mahasiswa</th>
                    <th class="px-4 py-3 text-left font-semibold">Kelas</th>
                    <th class="px-4 py-3 text-left font-semibold">Status EWS</th>
                    <th class="px-4 py-3 text-left font-semibold">Risiko</th>
                    <th class="px-4 py-3 text-left font-semibold">Tindak Lanjut</th>
                    <th class="px-4 py-3 text-left font-semibold">Catatan</th>
                    <th class="px-4 py-3 text-left font-semibold">Terakhir diperbarui</th>
                </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
                @forelse ($daftar as $b)
                    @php
                        $level = $b['level'] ?? null;
                        $badge = $labelLevel[$level] ?? ['label' => 'Belum dihitung', 'kelas' => 'bg-slate-100 text-slate-600 border-slate-200'];
                        $sudah = ($b['tindak_lanjut']['status'] ?? 'belum') === 'dihubungi';
                    @endphp
                    <tr class="align-top">
                        <td class="px-4 py-3">
                            <p class="font-semibold text-navy">{{ $b['nama'] }}</p>
                            <p class="text-xs text-slate-500">{{ $b['nim'] }}</p>
                        </td>
                        <td class="px-4 py-3 text-slate-700">{{ $b['kelas'] ?? '—' }}</td>
                        <td class="px-4 py-3">
                            <span class="inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-semibold {{ $badge['kelas'] }}">
                                {{ $badge['label'] }}
                            </span>
                        </td>
                        <td class="px-4 py-3 text-slate-700">
                            {{ $b['risk'] === null ? '—' : number_format(((float) $b['risk']) * 100, 0) . '%' }}
                        </td>
                        <td class="px-4 py-3">
                            @if ($sudah)
                                <span class="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">
                                    <i class="fa-solid fa-circle-check"></i> Sudah dihubungi
                                </span>
                            @else
                                <span class="inline-flex items-center gap-1.5 rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700">
                                    <i class="fa-regular fa-clock"></i> Belum ditindaklanjuti
                                </span>
                            @endif
                        </td>
                        <td class="px-4 py-3 text-slate-600 max-w-xs">
                            <p class="whitespace-pre-line">{{ $b['tindak_lanjut']['catatan'] ?: '—' }}</p>
                        </td>
                        <td class="px-4 py-3 text-slate-600">{{ $b['tindak_lanjut']['ditindaklanjuti_at'] ?? '—' }}</td>
                    </tr>
                @empty
                    <tr>
                        <td colspan="7" class="px-4 py-10 text-center text-slate-500">
                            Belum ada mahasiswa yang perlu tindak lanjut pada filter ini.
                        </td>
                    </tr>
                @endforelse
            </tbody>
        </table>
    </div>

    <p class="text-xs text-slate-500">
        Untuk mengubah status atau catatan tindak lanjut, buka tab <span class="font-semibold">EWS</span> lalu gunakan detail mahasiswa.
    </p>
</div>
