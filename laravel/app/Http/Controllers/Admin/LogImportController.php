<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\ImportBatch;
use App\Services\LogCsvImporter;
use App\Services\PembersihDataLog;
use App\Services\SinkronisasiLogImport;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;
use Illuminate\View\View;
use Symfony\Component\HttpFoundation\BinaryFileResponse;

class LogImportController extends Controller
{
    public function __construct(
        private readonly LogCsvImporter $importer,
        private readonly PembersihDataLog $pembersih,
        private readonly SinkronisasiLogImport $sinkronisasi,
    ) {}

    /**
     * Riwayat import log LMS (FR-10).
     */
    public function index(): View
    {
        $batch = ImportBatch::query()
            ->with('admin')
            ->latest()
            ->paginate(10);

        return view('Admin.LogImportHistory', ['batches' => $batch]);
    }

    /**
     * Terima file CSV/XLSX log LMS dari form Upload Log (FR-06).
     */
    public function store(Request $request): RedirectResponse
    {
        $validated = $request->validate([
            'file_csv' => [
                'required',
                'file',
            ],
            'tahun_akademik' => ['nullable', 'string', 'max:16'],
            'semester_label' => ['nullable', 'string', 'in:1,2,3,4,5,6,7,8'],
        ], [], [
            'file_csv' => 'file log',
            'tahun_akademik' => 'tahun ajaran',
            'semester_label' => 'semester',
        ]);

        $file = $validated['file_csv'];
        $format = strtolower($file->getClientOriginalExtension());

        if (! in_array($format, ['csv', 'xlsx'], true)) {
            return back()->with('error', 'Format file tidak sesuai. Unggah file CSV atau XLSX.');
        }

        $batch = $this->importer->import(
            $file->getRealPath(),
            $request->user(),
            $format,
            $file->getClientOriginalName(),
            $validated['tahun_akademik'] ?? null,
            $validated['semester_label'] ?? null,
        );

        if ($batch->status === ImportBatch::STATUS_GAGAL) {
            return back()
                ->withInput()
                ->with('error', 'Import gagal: '.$batch->pesan);
        }

        $sinkron = $this->sinkronisasi->sinkronkanBatch($batch);

        $infoTambahan = [];
        if ($sinkron['akun_dibuat'] > 0) {
            $infoTambahan[] = "{$sinkron['akun_dibuat']} akun dosen dibuat";
        }
        if ($sinkron['kelas_dibuat'] > 0) {
            $infoTambahan[] = "{$sinkron['kelas_dibuat']} kelas disusun";
        }
        if ($sinkron['penugasan_ditambah'] > 0) {
            $infoTambahan[] = "{$sinkron['penugasan_ditambah']} penugasan ditambahkan";
        }

        $catatanSinkron = $infoTambahan !== []
            ? ' ('.implode(', ', $infoTambahan).').'
            : '';

        return back()->with('success', sprintf(
            'Import %s selesai. %s%s',
            $batch->nama_file,
            $batch->pesan,
            $catatanSinkron
        ));
    }

    /**
     * Unduh file asli yang tersimpan saat import (FR-10).
     */
    public function unduh(ImportBatch $batch): BinaryFileResponse
    {
        abort_unless($batch->path !== null && Storage::exists($batch->path), 404);

        return response()->download(Storage::path($batch->path), $batch->nama_file);
    }

    /**
     * Hapus satu batch import beserta log aktivitas, baris error, dan
     * file arsipnya.
     *
     * Batch yang masih menunggu/diproses tidak dihapus supaya proses
     * impor yang sedang berjalan tidak kehilangan induknya.
     */
    public function destroy(ImportBatch $batch): RedirectResponse
    {
        if (! $batch->selesai()) {
            return back()->with(
                'error',
                "Import {$batch->nama_file} masih diproses sehingga belum dapat dihapus."
            );
        }

        $hasil = $this->pembersih->hapusBatch($batch);

        $tambahan = [];
        if ($hasil['kelas_dihapus'] > 0) {
            $tambahan[] = "{$hasil['kelas_dihapus']} kelas & penugasan";
        }
        if ($hasil['akun_dihapus'] > 0) {
            $tambahan[] = "{$hasil['akun_dihapus']} akun dosen otomatis";
        }

        $ekstra = $tambahan !== []
            ? ' Data terkait ('.implode(', ', $tambahan).') ikut dibersihkan.'
            : '';

        return redirect()
            ->route('admin.logs.index')
            ->with('success', sprintf(
                'Import %s dihapus beserta %s baris log aktivitas dan file arsipnya.%s',
                $hasil['nama_file'],
                number_format($hasil['jumlah_log'], 0, ',', '.'),
                $ekstra
            ));
    }
}
