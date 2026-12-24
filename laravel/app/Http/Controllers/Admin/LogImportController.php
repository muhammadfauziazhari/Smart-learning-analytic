<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\ImportBatch;
use App\Models\LogAktivitas;
use App\Models\LogImportError;
use App\Services\LogCsvImporter;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;
use Illuminate\View\View;
use Symfony\Component\HttpFoundation\BinaryFileResponse;

class LogImportController extends Controller
{
    public function __construct(private readonly LogCsvImporter $importer) {}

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
            'semester_label' => ['nullable', 'string', 'in:Ganjil,Genap'],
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

        return back()->with('success', sprintf(
            'Import %s selesai. %s',
            $batch->nama_file,
            $batch->pesan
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

        $namaFile = $batch->nama_file;
        $jumlahLog = $batch->aktivitas()->count();
        $path = $batch->path;

        DB::transaction(function () use ($batch) {
            LogImportError::where('import_batch_id', $batch->id)->delete();
            LogAktivitas::where('import_batch_id', $batch->id)->delete();
            $batch->delete();
        });

        if ($path !== null && $path !== '' && Storage::disk('local')->exists($path)) {
            Storage::disk('local')->delete($path);
        }

        return redirect()
            ->route('admin.logs.index')
            ->with('success', sprintf(
                'Import %s dihapus beserta %s baris log aktivitas dan file arsipnya.',
                $namaFile,
                number_format($jumlahLog, 0, ',', '.')
            ));
    }
}
