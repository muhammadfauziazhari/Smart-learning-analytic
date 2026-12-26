<?php

namespace App\Services;

use App\Models\Enrollment;
use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\LogImportError;
use App\Models\MataKuliah;
use App\Models\User;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;

/**
 * Membersihkan data turunan saat batch log LMS dihapus.
 *
 * Saat Admin menghapus batch impor, sistem tidak cukup hanya menghapus
 * `import_batches` dan `log_aktivitas`: kelas, penugasan dosen, roster
 * mahasiswa, hasil analitik, tindak lanjut EWS, serta akun dosen yang
 * dibuat otomatis dari log (`@edutrack.local`) akan ikut dibersihkan
 * apabila tidak lagi dirujuk oleh log/batch lain yang masih ada.
 */
class PembersihDataLog
{
    /**
     * Hapus satu batch import beserta log aktivitas dan data turunannya.
     *
     * @return array{
     *     nama_file: string,
     *     jumlah_log: int,
     *     mata_kuliah_dihapus: int,
     *     kelas_dihapus: int,
     *     akun_dihapus: int
     * }
     */
    public function hapusBatch(ImportBatch $batch): array
    {
        $namaFile = $batch->nama_file;
        $path = $batch->path;

        $kodeMkTerkait = LogAktivitas::query()
            ->where('import_batch_id', $batch->id)
            ->whereNotNull('kode_mata_kuliah')
            ->where('kode_mata_kuliah', '<>', '')
            ->distinct()
            ->pluck('kode_mata_kuliah')
            ->all();

        if ($batch->kode_mata_kuliah !== null
            && $batch->kode_mata_kuliah !== ''
            && $batch->jumlah_berhasil > 0
            && ! in_array($batch->kode_mata_kuliah, $kodeMkTerkait, true)) {
            $kodeMkTerkait[] = $batch->kode_mata_kuliah;
        }

        $jumlahLog = LogAktivitas::where('import_batch_id', $batch->id)->count();

        $ringkasan = DB::transaction(function () use ($batch, $kodeMkTerkait) {
            LogImportError::where('import_batch_id', $batch->id)->delete();
            LogAktivitas::where('import_batch_id', $batch->id)->delete();
            DB::table('hasil_analitik')->where('batch_id', $batch->id)->delete();
            $batch->delete();

            return $this->bersihkanDataYatim($kodeMkTerkait);
        });

        if ($path !== null && $path !== '' && Storage::disk('local')->exists($path)) {
            Storage::disk('local')->delete($path);
        }

        return [
            'nama_file' => $namaFile,
            'jumlah_log' => $jumlahLog,
        ] + $ringkasan;
    }

    /**
     * Bersihkan mata kuliah, kelas, penugasan, analitik, dan akun dosen
     * otomatis (`@edutrack.local`) yang tidak lagi memiliki log/batch aktif.
     *
     * @param  list<string>|null  $kandidatKodeMk  Null untuk memeriksa semua mata kuliah.
     * @return array{mata_kuliah_dihapus: int, kelas_dihapus: int, akun_dihapus: int}
     */
    public function bersihkanDataYatim(?array $kandidatKodeMk = null): array
    {
        $kodeList = $kandidatKodeMk ?? MataKuliah::query()->pluck('kode')->all();

        $mkDihapus = 0;
        $kelasDihapus = 0;

        foreach (array_values(array_unique(array_filter($kodeList))) as $kodeMk) {
            $masihAdaLog = LogAktivitas::where('kode_mata_kuliah', $kodeMk)->exists()
                || ImportBatch::where('kode_mata_kuliah', $kodeMk)
                    ->where('jumlah_berhasil', '>', 0)
                    ->exists();

            if ($masihAdaLog) {
                continue;
            }

            DB::table('hasil_analitik')->where('kode_mata_kuliah', $kodeMk)->delete();
            DB::table('ews_tindak_lanjut')->where('kode_mata_kuliah', $kodeMk)->delete();

            $mkIds = MataKuliah::where('kode', $kodeMk)->pluck('id')->all();

            if ($mkIds !== []) {
                $kelasIds = Kelas::whereIn('mata_kuliah_id', $mkIds)->pluck('id')->all();

                if ($kelasIds !== []) {
                    Enrollment::whereIn('kelas_id', $kelasIds)->delete();
                    DB::table('kelas_dosen')->whereIn('kelas_id', $kelasIds)->delete();
                    $kelasDihapus += Kelas::whereIn('id', $kelasIds)->delete();
                }

                DB::table('dosen_mata_kuliah')->whereIn('mata_kuliah_id', $mkIds)->delete();
                $mkDihapus += MataKuliah::whereIn('id', $mkIds)->delete();
            }
        }

        if (! LogAktivitas::exists() && ! ImportBatch::where('jumlah_berhasil', '>', 0)->exists()) {
            DB::table('hasil_analitik')->delete();
            DB::table('ews_tindak_lanjut')->delete();
        }

        $akunDihapus = $this->bersihkanAkunDosenOtomatis();

        return [
            'mata_kuliah_dihapus' => $mkDihapus,
            'kelas_dihapus' => $kelasDihapus,
            'akun_dihapus' => $akunDihapus,
        ];
    }

    /**
     * Hapus akun dosen otomatis hasil impor log (`@edutrack.local`) yang
     * sudah tidak punya penugasan kelas, izin mata kuliah, maupun log aktif.
     */
    private function bersihkanAkunDosenOtomatis(): int
    {
        $kandidat = User::query()
            ->where('role', 'dosen')
            ->where('email', 'like', '%@edutrack.local')
            ->whereDoesntHave('kelasDiampu')
            ->whereDoesntHave('mataKuliahAkses')
            ->get();

        $dihapus = 0;

        foreach ($kandidat as $dosen) {
            $punyaLog = LogAktivitas::query()
                ->where(function ($q) use ($dosen) {
                    $q->where('actor_user_id', $dosen->id);
                    if ($dosen->nomor_induk !== null && $dosen->nomor_induk !== '') {
                        $q->orWhere('actor_identifier', $dosen->nomor_induk);
                    }
                })
                ->exists();

            if ($punyaLog) {
                continue;
            }

            DB::table('ews_tindak_lanjut')->where('dosen_id', $dosen->id)->delete();
            $dosen->delete();
            $dihapus++;
        }

        return $dihapus;
    }
}
