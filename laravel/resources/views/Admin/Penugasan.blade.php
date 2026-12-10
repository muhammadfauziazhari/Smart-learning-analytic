{{-- Partial: tab Penugasan Akademik
     Dipakai sebagai salah satu tab di Admin/AdminDashboard.blade.php, bukan
     halaman mandiri. --}}

@php
    $labelDasar = 'block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5';
    $inputDasar = 'w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:bg-white focus:border-royal focus:ring-2 focus:ring-royal/15 focus:outline-none transition-all';
@endphp

<div class="space-y-6 rounded-3xl bg-ivory p-5 lg:p-7">

    <div class="flex items-start justify-between gap-4">
        <div>
            <h2 class="text-2xl font-extrabold text-[#0B1B3D]">Penugasan Akademik</h2>
            <p class="text-sm text-royal mt-1">
                Tetapkan dosen pengampu dan catat mahasiswa ke setiap kelas.
            </p>
            <p class="text-[11px] text-slate-500 mt-1">
                Inilah yang menentukan siapa boleh melihat siapa.
            </p>
        </div>
    </div>

    {{-- Notifikasi global sudah dirender sekali oleh AdminDashboard.
         Jangan di-include lagi di sini supaya pesan tidak muncul dua kali. --}}

    {{-- Penjelasan importance --}}
    <div class="rounded-2xl border border-amber/30 bg-cream p-5">
        <div class="flex items-start gap-3">
            <div class="w-9 h-9 rounded-full bg-royal text-white flex items-center justify-center shrink-0">
                <i class="fa-solid fa-circle-info text-sm"></i>
            </div>
            <div class="text-xs text-slate-600 space-y-1.5 leading-relaxed">
                <p><strong class="text-[#0B1B3D]">Kenapa ini penting.</strong> Dosen hanya bisa membuka kelas yang tercatat di sini, dan hanya melihat mahasiswa di kelas itu. Belum ada penugasan, dashboard Dosen akan kosong.</p>
                <p>Mahasiswa <strong class="text-[#0B1B3D]">tidak dibuatkan akun</strong>. Yang disimpan hanya NIM dan nama, karena mahasiswa tidak pernah masuk ke sistem ini. Nama boleh dikosongkan dan dilengkapi nanti dari data log LMS.</p>
            </div>
        </div>
    </div>

    {{-- FILTER
         Form menuju ke /admin/penugasan supaya hasil saringannya tetap
         muncul di tab ini, bukan di tab lain. --}}
    <form method="GET" action="{{ route('admin.penugasan') }}"
        class="flex flex-wrap items-end gap-3 rounded-2xl bg-white border border-slate-200 p-4 shadow-sm">
        <div class="flex-1 min-w-[220px]">
            <label class="{{ $labelDasar }}">Cari</label>
            <div class="relative">
                <i class="fa-solid fa-magnifying-glass absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 text-xs pointer-events-none"></i>
                <input type="search" name="q" value="{{ request('q') }}" placeholder="Nama kelas, kode, atau nama mata kuliah"
                    class="{{ $inputDasar }} pl-10">
            </div>
        </div>
        <div class="min-w-[220px]">
            <label class="{{ $labelDasar }}">Mata Kuliah</label>
            <select name="mata_kuliah" class="{{ $inputDasar }}">
                <option value="">Semua mata kuliah</option>
                @foreach ($pilihanMataKuliah as $mk)
                    <option value="{{ $mk->id }}" @selected(request('mata_kuliah') == $mk->id)>
                        {{ $mk->kode }} - {{ $mk->nama }}
                    </option>
                @endforeach
            </select>
        </div>
        <button type="submit" class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
            <i class="fa-solid fa-filter mr-1.5"></i>Terapkan
        </button>
        @if (request()->hasAny(['q', 'mata_kuliah']))
            <a href="{{ route('admin.penugasan') }}" class="px-4 py-2.5 rounded-xl text-xs text-slate-500 hover:text-slate-900 transition-all">
                Reset
            </a>
        @endif
    </form>

    @if ($kelas->isEmpty())
        <div class="border-2 border-dashed border-slate-300 rounded-2xl bg-white p-12 text-center text-slate-500">
            <i class="fa-solid fa-school text-3xl mb-2 text-slate-300"></i>
            <p class="text-sm">Belum ada kelas. Jalankan <span class="font-mono text-slate-600">php artisan db:seed --class=Database\Seeders\DataMasterSeeder</span></p>
        </div>
    @else
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm">
            <div class="overflow-x-auto xl:overflow-visible">
                <table class="w-full min-w-[1050px] table-fixed text-xs xl:min-w-0">
                    <thead class="bg-slate-50 text-left text-[11px] uppercase tracking-wider text-slate-500">
                        <tr>
                            <th class="w-[30%] px-3 py-3 font-medium">Kelas / Mata Kuliah</th>
                            <th class="w-[14%] px-3 py-3 font-medium">Tahun Akademik</th>
                            <th class="w-[9%] px-3 py-3 font-medium">Semester</th>
                            <th class="w-[10%] px-3 py-3 font-medium">Prodi</th>
                            <th class="w-[8%] px-3 py-3 font-medium text-center">Dosen</th>
                            <th class="w-[8%] px-3 py-3 font-medium text-center">Mahasiswa</th>
                            <th class="w-[10%] px-3 py-3 font-medium text-center">Status</th>
                            <th class="w-[11%] px-3 py-3 font-medium text-center">Aksi</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
            @foreach ($kelas as $k)
                <tr>
                    <td colspan="8" class="p-0">
                        <details class="group" @if (request('buka') == $k->id) open @endif>
                            <summary aria-label="Kelola {{ $k->label() }}"
                                class="grid cursor-pointer select-none list-none grid-cols-[30%_14%_9%_10%_8%_8%_10%_11%] items-center text-xs transition-colors hover:bg-slate-50">
                                <span class="flex min-w-0 items-center gap-3 px-3 py-4">
                                    <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#0B1B3D] text-amber-400">
                                        <i class="fa-solid fa-chalkboard"></i>
                                    </span>
                                    <span class="min-w-0">
                                        <span class="block truncate font-bold text-[#0B1B3D]" title="{{ $k->label() }}">{{ $k->label() }}</span>
                                        <span class="mt-0.5 block text-[11px] text-slate-500">Kode kelas: {{ $k->kode }}</span>
                                    </span>
                                </span>
                                <span class="truncate px-3 py-4 text-slate-600" title="{{ $k->tahun_akademik }}">{{ $k->tahun_akademik }}</span>
                                <span class="px-3 py-4">
                                    <span class="inline-flex whitespace-nowrap rounded-full bg-slate-100 px-2 py-1 text-[10px] font-semibold text-slate-600">{{ $k->semester }}</span>
                                </span>
                                <span class="truncate px-3 py-4 text-slate-600" title="{{ $k->prodi?->kode ?? '-' }}">{{ $k->prodi?->kode ?? '-' }}</span>
                                <span class="px-3 py-4 text-center font-semibold text-slate-700">{{ $k->dosen->count() }}</span>
                                <span class="px-3 py-4 text-center font-semibold text-slate-700">{{ $k->mahasiswa->count() }}</span>
                                <span class="px-2 py-4 text-center">
                                    @if ($k->dosen->isEmpty())
                                        <span class="inline-flex rounded-full border border-amber-200 bg-amber-50 px-2 py-1 text-[10px] font-semibold text-amber-700">Tanpa dosen</span>
                                    @else
                                        <span class="inline-flex rounded-full border border-emerald-200 bg-emerald-50 px-2 py-1 text-[10px] font-semibold text-emerald-700">Ditugaskan</span>
                                    @endif
                                </span>
                                <span class="flex items-center justify-center gap-1 px-2 py-4 font-semibold text-royal">
                                    Kelola
                                    <i class="fa-solid fa-chevron-down text-[9px] text-slate-400 transition-transform group-open:rotate-180"></i>
                                </span>
                            </summary>

                    <div class="border-t border-slate-100 p-5 space-y-6 bg-slate-50/70">

                        {{-- DOSEN PENGAMPU --}}
                        <div>
                            <p class="text-xs font-bold text-[#0B1B3D] mb-3">
                                <i class="fa-solid fa-chalkboard-user text-royal mr-1.5"></i>Dosen Pengampu
                            </p>

                            @forelse ($k->dosen as $dosen)
                                <div class="flex items-center justify-between bg-white border border-slate-200 rounded-xl px-4 py-2.5 mb-2 shadow-sm">
                                    <div class="flex items-center gap-3 min-w-0">
                                        <div class="w-8 h-8 rounded-full bg-gradient-to-tr from-sapphire to-royal flex items-center justify-center text-[11px] font-bold text-white shrink-0">
                                            {{ str($dosen->nama)->substr(0, 2)->upper() }}
                                        </div>
                                        <div class="min-w-0">
                                            <p class="text-sm font-semibold text-slate-800 truncate">{{ $dosen->nama }}</p>
                                            <p class="text-[11px] text-slate-500 font-mono">
                                                {{ $dosen->nomor_induk ?? 'tanpa NIP' }} ·
                                                <span class="uppercase font-semibold text-amber-600">{{ $dosen->pivot->peran }}</span>
                                            </p>
                                        </div>
                                    </div>
                                    <form method="POST" action="{{ route('admin.penugasan.dosen.hapus', [$k, $dosen]) }}"
                                        onsubmit="return confirm('Cabut akses {{ $dosen->nama }} dari kelas ini?')">
                                        @csrf @method('DELETE')
                                        <button class="w-8 h-8 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors" title="Cabut akses">
                                            <i class="fa-solid fa-xmark"></i>
                                        </button>
                                    </form>
                                </div>
                            @empty
                                <p class="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-xl px-4 py-2.5 mb-3">
                                    <i class="fa-solid fa-triangle-exclamation text-amber-500 mr-1"></i>
                                    Belum ada dosen. Selama kosong, kelas ini tidak bisa dibuka Dosen mana pun.
                                </p>
                            @endforelse

                            <form method="POST" action="{{ route('admin.penugasan.dosen', $k) }}"
                                class="flex flex-wrap gap-2 mt-3">
                                @csrf
                                <input type="text" name="nomor_induk" placeholder="NIP dosen" required
                                    class="{{ $inputDasar }} flex-1 min-w-[180px] !w-auto">
                                <select name="peran" class="{{ $inputDasar }} !w-auto">
                                    <option value="pengampu">Pengampu</option>
                                    <option value="pembantu">Pembantu</option>
                                </select>
                                <button class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-[#0F3C8A] hover:bg-[#0B1B3D] text-white transition-all">
                                    <i class="fa-solid fa-plus mr-1"></i>Tambah
                                </button>
                            </form>
                        </div>

                        {{-- MAHASISWA --}}
                        <div class="pt-5 border-t border-slate-200">
                            <p class="text-xs font-bold text-[#0B1B3D] mb-3">
                                <i class="fa-solid fa-users text-royal mr-1.5"></i>Mahasiswa
                                <span class="text-slate-400 font-normal">- tempel daftar NIM, satu per baris</span>
                            </p>

                            @if ($k->mahasiswa->isNotEmpty())
                                <div class="max-h-48 overflow-y-auto bg-white border border-slate-200 rounded-xl divide-y divide-slate-100 mb-3 shadow-sm">
                                    @foreach ($k->mahasiswa as $mhs)
                                        @php $sudahLain = $nimTercatat[$mhs->nim] ?? null; @endphp
                                        <div class="flex items-center justify-between px-4 py-2 hover:bg-slate-50">
                                            <div class="flex items-center gap-3 min-w-0">
                                                <div class="w-7 h-7 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center text-[10px] font-bold text-slate-600 shrink-0">
                                                    {{ $mhs->inisial() }}
                                                </div>
                                                <div class="min-w-0">
                                                    <p class="text-xs font-medium text-slate-800 truncate">{{ $mhs->namaTampil() }}</p>
                                                    <p class="text-[10px] text-slate-500 font-mono">
                                                        {{ $mhs->nim }}
                                                        @if ($sudahLain)
                                                            @php
                                                                $kelasLain = collect($sudahLain)
                                                                    ->pluck('kode')
                                                                    ->unique()
                                                                    ->reject(fn ($kode) => $kode === $k->kode)
                                                                    ->values();
                                                            @endphp
                                                            @if ($kelasLain->isNotEmpty())
                                                                <span class="text-amber-600">
                                                                    · juga di kelas {{ $kelasLain->implode(', ') }}
                                                                </span>
                                                            @endif
                                                        @endif
                                                        @if (! $mhs->nama)
                                                            <span class="text-slate-400">· nama belum dilengkapi</span>
                                                        @endif
                                                    </p>
                                                </div>
                                            </div>
                                            <form method="POST" action="{{ route('admin.penugasan.mahasiswa.hapus', [$k, $mhs]) }}"
                                                onsubmit="return confirm('Keluarkan NIM {{ $mhs->nim }} dari kelas ini?')">
                                                @csrf @method('DELETE')
                                                <button class="w-7 h-7 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors" title="Keluarkan dari kelas">
                                                    <i class="fa-solid fa-xmark"></i>
                                                </button>
                                            </form>
                                        </div>
                                    @endforeach
                                </div>
                            @else
                                <p class="text-xs text-slate-500 mb-3">Belum ada mahasiswa tercatat.</p>
                            @endif

                            <form method="POST" action="{{ route('admin.penugasan.mahasiswa', $k) }}">
                                @csrf
                                <textarea name="nim" rows="5" required
                                    placeholder="3312501013&#10;3312501014 - Budi Santoso&#10;3312501015  Siti Aminah"
                                    class="w-full bg-white border border-slate-200 rounded-xl px-4 py-3 text-xs font-mono text-slate-800 placeholder-slate-400 focus:border-royal focus:ring-2 focus:ring-royal/15 focus:outline-none transition-all"></textarea>
                                <p class="text-[11px] text-slate-500 mt-2 mb-3">
                                    Boleh juga dipisah koma atau titik koma. Tulis <span class="font-mono text-slate-700">NIM - Nama</span> bila nama sudah diketahui.
                                </p>
                                <button class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-royal hover:bg-navy text-white shadow-md shadow-royal/20 transition-all">
                                    <i class="fa-solid fa-user-plus mr-1.5"></i>Daftarkan Mahasiswa
                                </button>
                            </form>
                        </div>
                    </div>
                        </details>
                    </td>
                </tr>
            @endforeach
                    </tbody>
                </table>
            </div>
        </div>

        <div class="flex justify-end">
            {{ $kelas->links('Admin.pagination-amber', ['paginationLabel' => 'kelas']) }}
        </div>
    @endif
</div>
