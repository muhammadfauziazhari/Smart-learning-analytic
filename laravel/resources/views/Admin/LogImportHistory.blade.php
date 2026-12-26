@extends('layouts.admin')

@section('title', 'Riwayat Import Log - EduTrack')
@section('sidebar-active', 'uploadlog')
@section('page-title', 'Riwayat Import')

@section('content')
<div class="space-y-6">

    <div class="flex items-center justify-between">
        <div>
            <h2 class="text-xl font-bold text-navy">Riwayat Import Log LMS</h2>
            <p class="text-xs text-slate-500 mt-0.5">
                Setiap file CSV yang diupload tercatat di sini beserta jumlah baris tersimpan, duplikat, dan gagal.
            </p>
        </div>
        <a href="{{ route('admin.dashboard') }}"
            class="text-xs font-medium text-royal hover:text-navy transition-colors flex items-center gap-2">
            <i class="fa-solid fa-arrow-left"></i>
            Kembali ke Upload Log
        </a>
    </div>

    {{-- Notifikasi hasil import --}}
    @include('partials.alert')

    @if ($batches->isEmpty())
        <div class="border-2 border-dashed border-slate-300 rounded-2xl p-12 text-center text-slate-500 bg-white">
            <i class="fa-solid fa-inbox text-3xl mb-2"></i>
            <p class="text-sm">Belum ada file yang diimport.</p>
        </div>
    @else
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
            <div class="overflow-x-auto">
                <table class="w-full text-xs">
                    <thead class="bg-slate-50 text-slate-500 uppercase tracking-wider">
                        <tr>
                            <th class="text-left font-medium px-5 py-3">File</th>
                            <th class="text-left font-medium px-5 py-3">Mata Kuliah</th>
                            <th class="text-left font-medium px-5 py-3">Tahun Ajaran</th>
                            <th class="text-left font-medium px-5 py-3">Semester</th>
                            <th class="text-left font-medium px-5 py-3">Baris</th>
                            <th class="text-left font-medium px-5 py-3">Tersimpan</th>
                            <th class="text-left font-medium px-5 py-3">Duplikat</th>
                            <th class="text-left font-medium px-5 py-3">Gagal</th>
                            <th class="text-left font-medium px-5 py-3">Dikenal</th>
                            <th class="text-left font-medium px-5 py-3">Waktu</th>
                            <th class="text-left font-medium px-5 py-3">Status</th>
                            <th class="text-right font-medium px-5 py-3">Aksi</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100 text-slate-700">
                        @foreach ($batches as $batch)
                            <tr>
                                <td class="px-5 py-3">
                                    <div class="flex items-center gap-2">
                                        <i class="fa-solid fa-file-csv text-slate-500"></i>
                                        <span class="truncate max-w-[220px]" title="{{ $batch->nama_file }}">
                                            {{ $batch->nama_file }}
                                        </span>
                                        @if ($batch->path)
                                            <a href="{{ route('admin.logs.download', $batch) }}"
                                                class="text-slate-400 hover:text-royal" title="Unduh file asli">
                                                <i class="fa-solid fa-download"></i>
                                            </a>
                                        @endif
                                    </div>
                                </td>
                                <td class="px-5 py-3">
                                    @if ($batch->kode_mata_kuliah)
                                        <span class="font-mono font-medium text-royal">{{ $batch->kode_mata_kuliah }}</span>
                                        <span class="text-slate-500">{{ $batch->nama_mata_kuliah }}</span>
                                    @else
                                        <span class="text-slate-600">-</span>
                                    @endif
                                </td>
                                <td class="px-5 py-3 text-slate-600">{{ $batch->tahun_akademik ?: '-' }}</td>
                                <td class="px-5 py-3">
                                    @if ($batch->semester_label)
                                        <span class="inline-flex rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-600">{{ is_numeric($batch->semester_label) ? 'Semester ' . $batch->semester_label : $batch->semester_label }}</span>
                                    @else
                                        <span class="text-slate-600">-</span>
                                    @endif
                                </td>
                                <td class="px-5 py-3">{{ number_format($batch->jumlah_baris, 0, ',', '.') }}</td>
                                <td class="px-5 py-3 text-emerald-600">
                                    {{ number_format($batch->jumlah_berhasil, 0, ',', '.') }}
                                    <span class="text-slate-400">({{ $batch->persenBerhasil() }}%)</span>
                                </td>
                                <td class="px-5 py-3 text-amber-600">{{ number_format($batch->jumlah_duplikat, 0, ',', '.') }}</td>
                                <td class="px-5 py-3 {{ $batch->jumlah_gagal > 0 ? 'text-rose-600' : 'text-slate-400' }}">
                                    {{ number_format($batch->jumlah_gagal, 0, ',', '.') }}
                                </td>
                                <td class="px-5 py-3">
                                    <span class="text-emerald-600">{{ $batch->jumlah_terkenal }}</span>
                                    <span class="text-slate-400">/ {{ $batch->jumlah_berhasil }}</span>
                                </td>
                                <td class="px-5 py-3 text-slate-500">
                                    {{ $batch->finished_at?->translatedFormat('d M Y H:i') ?? $batch->created_at->translatedFormat('d M Y H:i') }}
                                </td>
                                <td class="px-5 py-3">
                                    <span @class([
                                        'px-2 py-1 rounded-md text-[10px] uppercase tracking-wider',
                                        'bg-emerald-50 text-emerald-700' => $batch->status === 'berhasil',
                                        'bg-rose-50 text-rose-700' => $batch->status === 'gagal',
                                        'bg-amber-50 text-amber-700' => in_array($batch->status, ['menunggu', 'diproses'], true),
                                    ])>{{ $batch->status }}</span>
                                </td>
                                <td class="px-5 py-3 text-right">
                                    @if ($batch->selesai())
                                        <form method="POST" action="{{ route('admin.logs.destroy', $batch) }}"
                                            class="inline"
                                            onsubmit="return confirm('Hapus log ini beserta seluruh baris aktivitas dan file arsipnya? Tindakan ini tidak dapat dibatalkan.')">
                                            @csrf
                                            @method('DELETE')
                                            <button type="submit"
                                                class="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-[11px] font-semibold text-rose-600 hover:bg-rose-50 transition-colors"
                                                title="Hapus log {{ $batch->nama_file }}">
                                                <i class="fa-solid fa-trash-can"></i>
                                                Hapus
                                            </button>
                                        </form>
                                    @else
                                        <span class="text-[11px] text-slate-400">Diproses</span>
                                    @endif
                                </td>
                            </tr>

                            @if ($batch->pesan)
                                <tr class="bg-slate-50">
                                    <td colspan="12" class="px-5 py-2 text-[11px] text-slate-500">
                                        {{ $batch->pesan }}
                                    </td>
                                </tr>
                            @endif
                        @endforeach
                    </tbody>
                </table>
            </div>
        </div>

        <div class="flex justify-end">
            {{ $batches->links() }}
        </div>
    @endif

    {{-- Penjelasan angka pada tabel --}}
    <div class="rounded-2xl border border-slate-200 bg-white shadow-sm p-5">
        <p class="text-xs font-semibold text-navy mb-2">Cara membaca angka di atas</p>
        <ul class="text-[11px] text-slate-500 space-y-1 list-disc pl-4">
            <li><strong>Tersimpan</strong> - baris yang berhasil masuk ke tabel <code>log_aktivitas</code>.</li>
            <li><strong>Duplikat</strong> - baris yang isinya identik persis dengan baris sebelumnya di file yang sama.</li>
            <li><strong>Gagal</strong> - baris tidak bisa dibaca, misalnya format waktu rusak. Detailnya ada di tabel <code>log_import_errors</code>.</li>
            <li><strong>Dikenal</strong> - banyaknya identitas yang cocok dengan akun di sistem. Sisanya perlu ditambah dulu oleh Admin.</li>
        </ul>
    </div>

</div>
@endsection