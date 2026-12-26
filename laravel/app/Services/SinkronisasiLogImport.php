<?php

namespace App\Services;

use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\Prodi;
use App\Models\User;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Support\Facades\Artisan;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Str;

/**
 * Menyinkronkan akun dosen, kelas, daftar mahasiswa, dan penugasan
 * secara otomatis setelah berkas log LMS berhasil diimpor.
 *
 * Dengan layanan ini, unggahan log dari halaman Upload Log langsung
 * mengisi tab Kelola Akun dan Penugasan Akademik tanpa harus menjalankan
 * perintah Artisan secara manual.
 */
class SinkronisasiLogImport
{
    public function __construct(private readonly BuktiPeran $buktiPeran) {}

    /**
     * Jalankan sinkronisasi untuk satu batch log yang baru diimpor.
     *
     * @return array{akun_dibuat: int, kelas_dibuat: int, penugasan_ditambah: int}
     */
    public function sinkronkanBatch(ImportBatch $batch): array
    {
        if ($batch->status !== ImportBatch::STATUS_BERHASIL || (int) $batch->jumlah_berhasil <= 0) {
            return ['akun_dibuat' => 0, 'kelas_dibuat' => 0, 'penugasan_ditambah' => 0];
        }

        $kodeMkList = LogAktivitas::query()
            ->where('import_batch_id', $batch->id)
            ->whereNotNull('kode_mata_kuliah')
            ->where('kode_mata_kuliah', '<>', '')
            ->distinct()
            ->pluck('kode_mata_kuliah')
            ->all();

        if ($batch->kode_mata_kuliah !== null
            && $batch->kode_mata_kuliah !== ''
            && ! in_array($batch->kode_mata_kuliah, $kodeMkList, true)) {
            $kodeMkList[] = $batch->kode_mata_kuliah;
        }

        if ($kodeMkList === []) {
            return ['akun_dibuat' => 0, 'kelas_dibuat' => 0, 'penugasan_ditambah' => 0];
        }

        $prodi = Prodi::where('kode', 'TI')->first() ?? Prodi::orderBy('id')->first();

        $kandidat = $this->kandidatPengajar($kodeMkList);
        $akunDibuat = $this->daftarkanDosenBaru($kandidat, $prodi);

        $this->perbaruiPeranPadaLog($batch->id);

        $kelasDibuat = 0;
        if ($prodi !== null) {
            $kelasDibuat = $this->susunKelasJikaBelumAda($batch, $kodeMkList, $prodi);
        }

        $penugasanDitambah = $this->tetapkanPengampu($kodeMkList, $kandidat);

        $this->perbaruiJumlahTerkenal($batch);

        return [
            'akun_dibuat' => $akunDibuat,
            'kelas_dibuat' => $kelasDibuat,
            'penugasan_ditambah' => $penugasanDitambah,
        ];
    }

    /**
     * Identitas pengajar dari log pada mata kuliah terkait berdasarkan BuktiPeran.
     *
     * @param  list<string>  $kodeMkList
     * @return array<string, array{nomor_induk: string, nama: string, kode: list<string>}>
     */
    private function kandidatPengajar(array $kodeMkList): array
    {
        $baris = DB::table('log_aktivitas')
            ->select('actor_identifier', 'event_name', 'kode_mata_kuliah')
            ->selectRaw('MAX(actor_name) as nama_log')
            ->selectRaw('COUNT(*) as jumlah')
            ->whereIn('kode_mata_kuliah', $kodeMkList)
            ->whereNotNull('actor_identifier')
            ->where('actor_identifier', '<>', '')
            ->groupBy('actor_identifier', 'event_name', 'kode_mata_kuliah')
            ->get();

        $gabung = [];
        foreach ($baris as $r) {
            $kunci = '_'.$r->actor_identifier;
            $event = (string) $r->event_name;

            if (! isset($gabung[$kunci])) {
                $gabung[$kunci] = [
                    'nama_log' => (string) $r->nama_log,
                    'jenis' => [],
                    'kode' => [],
                ];
            }

            $gabung[$kunci]['jenis'][$event] = ($gabung[$kunci]['jenis'][$event] ?? 0) + (int) $r->jumlah;

            if (! in_array($r->kode_mata_kuliah, $gabung[$kunci]['kode'], true)) {
                $gabung[$kunci]['kode'][] = (string) $r->kode_mata_kuliah;
            }
        }

        $hasil = [];
        foreach ($gabung as $kunci => $r) {
            $putusan = $this->buktiPeran->classify($r['jenis']);
            if ($putusan['tingkat'] !== BuktiPeran::PENGAJAR) {
                continue;
            }

            $identitas = ltrim($kunci, '_');
            $hasil[$identitas] = [
                'nomor_induk' => $identitas,
                'nama' => $this->bersihkanNama($r['nama_log'], $identitas),
                'kode' => $r['kode'],
            ];
        }

        return $hasil;
    }

    /**
     * Buat akun dosen otomatis untuk pengajar yang belum terdaftar.
     *
     * @param  array<string, array{nomor_induk: string, nama: string, kode: list<string>}>  $kandidat
     */
    private function daftarkanDosenBaru(array $kandidat, ?Prodi $prodi): int
    {
        $sudahAda = User::whereNotNull('nomor_induk')
            ->pluck('nomor_induk')
            ->map(fn ($v) => (string) $v)
            ->all();

        $dibuat = 0;

        foreach ($kandidat as $identitas => $k) {
            if (in_array((string) $identitas, $sudahAda, true)) {
                continue;
            }

            $slug = Str::slug($k['nama']);
            $slug = $slug !== '' ? $slug : 'dosen';
            $email = $slug.'@edutrack.local';

            if (User::where('email', $email)->exists()) {
                $email = $slug.'-'.Str::lower(Str::random(5)).'@edutrack.local';
            }

            User::create([
                'nama' => $k['nama'],
                'nomor_induk' => (string) $identitas,
                'email' => $email,
                'password' => User::PASSWORD_BAWAAN,
                'role' => 'dosen',
                'prodi_id' => $prodi?->id,
                'is_active' => true,
            ]);

            $sudahAda[] = (string) $identitas;
            $dibuat++;
        }

        return $dibuat;
    }

    /**
     * Cocokkan kembali `actor_role` dan `actor_user_id` di log batch ini
     * setelah akun dosen baru dibuat.
     */
    private function perbaruiPeranPadaLog(int $batchId): void
    {
        $users = User::query()
            ->whereNotNull('nomor_induk')
            ->where('nomor_induk', '<>', '')
            ->get(['id', 'nomor_induk', 'role']);

        foreach ($users as $user) {
            $peran = match ($user->role) {
                'dosen' => LogAktivitas::PERAN_DOSEN,
                'kaprodi' => LogAktivitas::PERAN_KAPRODI,
                'admin' => LogAktivitas::PERAN_AKUN_LAINNYA,
                default => LogAktivitas::PERAN_TAK_DIKETAHUI,
            };

            LogAktivitas::where('import_batch_id', $batchId)
                ->where('actor_identifier', $user->nomor_induk)
                ->update([
                    'actor_role' => $peran,
                    'actor_user_id' => $user->id,
                ]);
        }
    }

    /**
     * Susun kelas & roster mahasiswa untuk mata kuliah baru yang belum punya kelas.
     *
     * @param  list<string>  $kodeMkList
     */
    private function susunKelasJikaBelumAda(ImportBatch $batch, array $kodeMkList, Prodi $prodi): int
    {
        $perluSusun = [];
        foreach ($kodeMkList as $kodeMk) {
            $sudahPunyaKelas = Kelas::whereHas(
                'mataKuliah',
                fn (Builder $q) => $q->where('kode', $kodeMk)
            )->exists();

            if (! $sudahPunyaKelas) {
                $perluSusun[] = $kodeMk;
            }
        }

        if ($perluSusun === []) {
            return 0;
        }

        $sebelum = Kelas::count();

        $opsiSusun = [
            '--prodi' => $prodi->kode,
            '--mata-kuliah' => $perluSusun,
        ];
        if (filled($batch->tahun_akademik)) {
            $opsiSusun['--tahun-akademik'] = $batch->tahun_akademik;
        }
        if (in_array((string) $batch->semester_label, ['1', '2', '3', '4', '5', '6', '7', '8'], true)) {
            $opsiSusun['--semester'] = (string) $batch->semester_label;
        } elseif ($batch->semester_label === 'Ganjil') {
            $opsiSusun['--semester'] = '1';
        } elseif ($batch->semester_label === 'Genap') {
            $opsiSusun['--semester'] = '2';
        }

        Artisan::call('kelas:susun-dari-log', $opsiSusun);

        if ($this->rosterTersedia()) {
            Artisan::call('kelas:impor-roster', [
                '--mata-kuliah' => $perluSusun,
                '--hapus-kelas-lama' => true,
            ]);
        }

        return max(0, Kelas::count() - $sebelum);
    }

    private function rosterTersedia(): bool
    {
        foreach ((array) config('services.excel.berkas', []) as $berkas) {
            if (! is_file((string) $berkas)) {
                continue;
            }

            $ext = strtolower((string) pathinfo((string) $berkas, PATHINFO_EXTENSION));
            if ($ext !== 'xlsx') {
                return true;
            }

            $python = (string) config('services.excel.python');
            $script = (string) config('services.excel.script');

            if (is_file($python) && is_file($script)) {
                return true;
            }
        }

        return false;
    }

    /**
     * Catat pengajar yang muncul di log sebagai pengampu/pembantu di `kelas_dosen`.
     *
     * @param  list<string>  $kodeMkList
     * @param  array<string, array{nomor_induk: string, nama: string, kode: list<string>}>  $kandidat
     */
    private function tetapkanPengampu(array $kodeMkList, array $kandidat): int
    {
        if ($kandidat === []) {
            return 0;
        }

        $akunMap = [];
        foreach (User::whereNotNull('nomor_induk')->get() as $u) {
            $akunMap['_'.$u->nomor_induk] = $u;
        }

        $kelasList = Kelas::with('mataKuliah')
            ->whereHas('mataKuliah', fn (Builder $q) => $q->whereIn('kode', $kodeMkList))
            ->get();

        $ditambah = 0;

        foreach ($kelasList as $kelas) {
            $kodeMk = (string) $kelas->mataKuliah?->kode;

            foreach ($kandidat as $identitas => $k) {
                if (! in_array($kodeMk, $k['kode'], true)) {
                    continue;
                }

                $akun = $akunMap['_'.$identitas] ?? null;
                if ($akun === null) {
                    continue;
                }

                $peran = $akun->role === 'kaprodi' ? 'pembantu' : 'pengampu';

                $sudah = DB::table('kelas_dosen')
                    ->where('kelas_id', $kelas->id)
                    ->where('user_id', $akun->id)
                    ->exists();

                if ($sudah) {
                    continue;
                }

                DB::table('kelas_dosen')->insert([
                    'kelas_id' => $kelas->id,
                    'user_id' => $akun->id,
                    'peran' => $peran,
                    'created_at' => now(),
                    'updated_at' => now(),
                ]);

                $ditambah++;
            }
        }

        return $ditambah;
    }

    private function perbaruiJumlahTerkenal(ImportBatch $batch): void
    {
        $terkenal = LogAktivitas::query()
            ->where('import_batch_id', $batch->id)
            ->whereNotNull('actor_identifier')
            ->where(function (Builder $query): void {
                $query->whereIn('actor_role', LogAktivitas::PERAN_TERKENAL)
                    ->orWhereIn('actor_identifier', function ($sub): void {
                        $sub->select('nim')->from('kelas_mahasiswa');
                    });
            })
            ->distinct()
            ->count('actor_identifier');

        $batch->forceFill([
            'jumlah_terkenal' => $terkenal,
            'jumlah_tak_dikenal' => max(0, (int) $batch->jumlah_berhasil - $terkenal),
        ])->save();
    }

    private function bersihkanNama(string $nama, string $identitas): string
    {
        $nama = trim(preg_replace('/\s+/', ' ', $nama) ?? '');
        if ($nama === '') {
            return 'Dosen '.$identitas;
        }

        $tanpa = trim(preg_replace('/\s*\d{4,}\s*$/u', '', $nama) ?? '');

        return $tanpa !== '' ? $tanpa : $nama;
    }
}
