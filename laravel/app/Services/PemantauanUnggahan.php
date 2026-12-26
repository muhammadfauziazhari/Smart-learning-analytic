<?php

namespace App\Services;

use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\User;
use Carbon\CarbonImmutable;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Collection;

/**
 * Data pilot pemantauan unggahan Kevin Riady pada kelas C Pagi IF209.
 */
class PemantauanUnggahan
{
    private const DOSEN = 'Kevin Riady';

    private const KODE_MATA_KULIAH = 'IF209';

    private const NAMA_KELAS = 'Kelas C Pagi';

    private const TAHUN_AKADEMIK = '2025/2026';

    private const SEMESTER = 2;

    private const JUMLAH_MINGGU = 18;

    private const KONTEKS_MATERI = ['File', 'Folder', 'Page', 'URL', 'Book', 'Label', 'Resource'];

    public function __construct(private readonly RekapTugas $rekapTugas) {}

    /**
     * @return array{
     *   dosen: ?User,
     *   kelas: ?Kelas,
     *   kodeMataKuliahDipilih: ?string,
     *   jumatPertama: ?string,
     *   tanggalJumatInput: ?string,
     *   jumatPerkiraan: bool,
     *   errorJadwal: ?string,
     *   pengampuTerdeteksi: list<array{
     *     dosen: string,
     *     dosenId: int,
     *     key: string,
     *     jadwalKey: string,
     *     kodeMataKuliah: string,
     *     namaMataKuliah: ?string,
     *     kelas: string,
     *     tahunAkademik: ?string,
     *     semester: ?string,
     *     jumlahLog: int,
     *     terakhirDibuat: CarbonImmutable
     *   }>,
     *   jumlahLogTanpaKonteksKelas: int,
     *   jumlahLogSalinanDikecualikan: int,
     *   matriksPengampu: list<array{
     *     dosen: string,
     *     dosenId: int,
     *     key: string,
     *     jadwalKey: string,
     *     kodeMataKuliah: string,
     *     namaMataKuliah: ?string,
     *     kelas: string,
     *     tahunAkademik: ?string,
     *     semester: ?string,
     *     tanggalPertemuanInput: ?string,
     *     tanggalPertemuan: ?string,
     *     jadwalPerkiraan: bool,
     *     errorJadwal: ?string,
     *     mingguan: list<array{
     *       nomor: int,
     *       targetMulai: ?CarbonImmutable,
     *       targetSampai: ?CarbonImmutable,
     *       tugas: array{status: string, jumlah: int, title: string},
     *       materi: array{status: string, jumlah: int, title: string}
     *     }>
     *   }>,
     *   mingguan: list<array{
     *     nomor: int,
     *     targetMulai: ?CarbonImmutable,
     *     targetSampai: ?CarbonImmutable,
     *     tugas: array{status: string, jumlah: int, title: string},
     *     materi: array{status: string, jumlah: int, title: string}
     *   }>,
     *   tugas: list<array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}>,
     *   materi: list<array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}>,
     *   jumlahMateriDibuat: int,
     *   jumlahPerubahanTidakTeratribusi: int
     * }
     */
    public function untukPilot(
        ?string $tanggalJumatInput,
        array $jadwalKelasInput = [],
        ?string $kodeMataKuliahDipilih = null,
    ): array {
        $kodeMataKuliahDipilih = is_string($kodeMataKuliahDipilih) && trim($kodeMataKuliahDipilih) !== ''
            ? trim($kodeMataKuliahDipilih)
            : null;

        if ($kodeMataKuliahDipilih === null) {
            return [
                'dosen' => null,
                'kelas' => null,
                'kodeMataKuliahDipilih' => null,
                'jumatPertama' => null,
                'tanggalJumatInput' => null,
                'jumatPerkiraan' => false,
                'errorJadwal' => null,
                'pengampuTerdeteksi' => [],
                'jumlahLogTanpaKonteksKelas' => 0,
                'jumlahLogSalinanDikecualikan' => 0,
                'matriksPengampu' => [],
                'mingguan' => [],
                'tugas' => [],
                'materi' => [],
                'jumlahMateriDibuat' => 0,
                'jumlahPerubahanTidakTeratribusi' => 0,
            ];
        }

        $pengampuDariLog = $this->daftarPengampuTerdeteksiDariLog($kodeMataKuliahDipilih);
        $dosen = $kodeMataKuliahDipilih === self::KODE_MATA_KULIAH
            ? User::query()
                ->where('role', 'dosen')
                ->where('nama', 'like', self::DOSEN.'%')
                ->first()
            : null;

        $kelas = $dosen === null
            ? null
            : Kelas::query()
                ->where('nama', self::NAMA_KELAS)
                ->where('tahun_akademik', self::TAHUN_AKADEMIK)
                ->where('semester', self::SEMESTER)
                ->whereHas('mataKuliah', fn (Builder $query) => $query->where('kode', self::KODE_MATA_KULIAH))
                ->whereHas('dosen', fn (Builder $query) => $query->whereKey($dosen->id))
                ->with('mataKuliah')
                ->first();

        $pilotJadwalKey = $dosen !== null && $kelas !== null
            ? $this->kunciJadwal(self::KODE_MATA_KULIAH, self::NAMA_KELAS, $kelas->tahun_akademik, (string) $kelas->semester)
            : null;
        $inputTanggalPilot = $pilotJadwalKey !== null && array_key_exists($pilotJadwalKey, $jadwalKelasInput)
            ? (is_string($jadwalKelasInput[$pilotJadwalKey]) ? $jadwalKelasInput[$pilotJadwalKey] : 'invalid')
            : $tanggalJumatInput;
        [$jumatPertama, $jumatPerkiraan, $errorJadwal] = $dosen !== null && $kelas !== null
            ? $this->tentukanJumatPertama($kelas, $inputTanggalPilot)
            : [null, false, null];
        $matriksPengampu = $this->buatMatriksPengampu(
            $pengampuDariLog['baris'],
            $jadwalKelasInput,
            $pilotJadwalKey,
            $jumatPertama,
            $jumatPerkiraan,
            $errorJadwal,
            $inputTanggalPilot,
        );
        $pengampuTerdeteksi = array_map(static function (array $baris): array {
            unset($baris['tugasLogs'], $baris['materiLogs']);

            return $baris;
        }, $pengampuDariLog['baris']);

        if ($dosen === null || $kelas === null) {
            return [
                'dosen' => $dosen,
                'kelas' => $kelas,
                'kodeMataKuliahDipilih' => $kodeMataKuliahDipilih,
                'jumatPertama' => null,
                'tanggalJumatInput' => $inputTanggalPilot,
                'jumatPerkiraan' => false,
                'errorJadwal' => null,
                'pengampuTerdeteksi' => $pengampuTerdeteksi,
                'jumlahLogTanpaKonteksKelas' => $pengampuDariLog['jumlahLogTanpaKonteksKelas'],
                'jumlahLogSalinanDikecualikan' => $pengampuDariLog['jumlahLogSalinanDikecualikan'],
                'matriksPengampu' => $matriksPengampu,
                'mingguan' => [],
                'tugas' => [],
                'materi' => [],
                'jumlahMateriDibuat' => 0,
                'jumlahPerubahanTidakTeratribusi' => 0,
            ];
        }

        $batchIds = ImportBatch::query()
            ->where('tahun_akademik', $kelas->tahun_akademik)
            ->where('semester_label', (string) $kelas->semester)
            ->select('id');

        /** @var Collection<int, LogAktivitas> $tugasLog */
        $tugasLog = LogAktivitas::query()
            ->whereIn('import_batch_id', $batchIds)
            ->where('actor_user_id', $dosen->id)
            ->where('actor_role', LogAktivitas::PERAN_DOSEN)
            ->where('kode_mata_kuliah', self::KODE_MATA_KULIAH)
            ->where('event_name', LogAktivitas::EVENT_TUGAS_DIBUAT)
            ->where('context_type', LogAktivitas::KONTEKS_TUGAS)
            ->where('context_name', 'like', '%2C Pagi%')
            ->where('context_name', 'not like', '%Malam%')
            ->orderBy('occurred_at')
            ->get(['context_name', 'occurred_at']);

        $tugas = $tugasLog
            ->map(fn (LogAktivitas $log): array => $this->barisAktivitas($log, $jumatPertama, $jumatPerkiraan, $errorJadwal))
            ->all();

        /** @var Collection<int, LogAktivitas> $materiLog */
        $materiLog = LogAktivitas::query()
            ->whereIn('import_batch_id', $batchIds)
            ->where('actor_user_id', $dosen->id)
            ->where('actor_role', LogAktivitas::PERAN_DOSEN)
            ->where('kode_mata_kuliah', self::KODE_MATA_KULIAH)
            ->whereIn('context_type', self::KONTEKS_MATERI)
            ->whereIn('event_name', [LogAktivitas::EVENT_TUGAS_DIBUAT, 'Course module updated'])
            ->orderBy('occurred_at')
            ->get(['event_name', 'context_name', 'occurred_at']);

        $materiDibuat = $materiLog
            ->where('event_name', LogAktivitas::EVENT_TUGAS_DIBUAT)
            ->filter(fn (LogAktivitas $log) => $this->konteksMilikKelasPilot($log->context_name))
            ->map(fn (LogAktivitas $log): array => $this->barisAktivitas($log, $jumatPertama, $jumatPerkiraan, $errorJadwal))
            ->values()
            ->all();
        $jumlahPerubahanTidakTeratribusi = $materiLog
            ->where('event_name', 'Course module updated')
            ->reject(fn (LogAktivitas $log) => $this->konteksMilikKelasPilot($log->context_name))
            ->count();
        $mingguan = $this->buatMatriksMingguan(
            $tugas,
            $materiDibuat,
            $jumatPertama,
            $errorJadwal,
        );

        return [
            'dosen' => $dosen,
            'kelas' => $kelas,
            'kodeMataKuliahDipilih' => $kodeMataKuliahDipilih,
            'jumatPertama' => $jumatPertama?->toDateString(),
            'tanggalJumatInput' => $inputTanggalPilot,
            'jumatPerkiraan' => $jumatPerkiraan,
            'errorJadwal' => $errorJadwal,
            'pengampuTerdeteksi' => $pengampuTerdeteksi,
            'jumlahLogTanpaKonteksKelas' => $pengampuDariLog['jumlahLogTanpaKonteksKelas'],
            'jumlahLogSalinanDikecualikan' => $pengampuDariLog['jumlahLogSalinanDikecualikan'],
            'matriksPengampu' => $matriksPengampu,
            'mingguan' => $mingguan,
            'tugas' => $tugas,
            'materi' => $materiDibuat,
            'jumlahMateriDibuat' => \count($materiDibuat),
            'jumlahPerubahanTidakTeratribusi' => $jumlahPerubahanTidakTeratribusi,
        ];
    }

    /**
     * @return array{
     *   baris: list<array{
     *     dosen: string,
     *     dosenId: int,
     *     key: string,
     *     jadwalKey: string,
     *     kodeMataKuliah: string,
     *     namaMataKuliah: ?string,
     *     kelas: string,
     *     tahunAkademik: ?string,
     *     semester: ?string,
     *     jumlahLog: int,
     *     terakhirDibuat: CarbonImmutable,
     *     tugasLogs: list<LogAktivitas>,
     *     materiLogs: list<LogAktivitas>
     *   }>,
     *   jumlahLogTanpaKonteksKelas: int,
     *   jumlahLogSalinanDikecualikan: int
     * }
     */
    private function daftarPengampuTerdeteksiDariLog(string $kodeMataKuliah): array
    {
        $tugasLogs = $this->ambilLogPembuatanDosen([LogAktivitas::KONTEKS_TUGAS], $kodeMataKuliah);

        $baris = [];
        $jumlahLogTanpaKonteksKelas = 0;
        $jumlahLogSalinanDikecualikan = 0;

        foreach ($tugasLogs as $log) {
            if (preg_match('/\(\s*copy\s*\)\s*$/i', (string) $log->context_name) === 1) {
                $jumlahLogSalinanDikecualikan++;

                continue;
            }

            $namaKelas = $this->namaKelasDariKonteks($log->context_name);
            if ($namaKelas === null) {
                $jumlahLogTanpaKonteksKelas++;

                continue;
            }

            $tahunAkademik = trim((string) $log->tahun_akademik) ?: null;
            $semester = trim((string) $log->semester_label) ?: null;
            $kunci = $this->kunciPasangan(
                (int) $log->actor_user_id,
                $log->kode_mata_kuliah,
                $namaKelas,
                $tahunAkademik,
                $semester,
            );

            if (! isset($baris[$kunci])) {
                $baris[$kunci] = [
                    'dosen' => $log->nama_dosen,
                    'dosenId' => (int) $log->actor_user_id,
                    'key' => $kunci,
                    'jadwalKey' => $this->kunciJadwal(
                        $log->kode_mata_kuliah,
                        $namaKelas,
                        $tahunAkademik,
                        $semester,
                    ),
                    'kodeMataKuliah' => $log->kode_mata_kuliah,
                    'namaMataKuliah' => $log->nama_mata_kuliah ?: null,
                    'kelas' => $namaKelas,
                    'tahunAkademik' => $tahunAkademik,
                    'semester' => $semester,
                    'jumlahLog' => 0,
                    'terakhirDibuat' => CarbonImmutable::parse($log->occurred_at),
                    'tugasLogs' => [],
                    'materiLogs' => [],
                ];
            }

            $baris[$kunci]['jumlahLog']++;
            $baris[$kunci]['tugasLogs'][] = $log;
            $terakhirDibuat = CarbonImmutable::parse($log->occurred_at);
            if ($terakhirDibuat->greaterThan($baris[$kunci]['terakhirDibuat'])) {
                $baris[$kunci]['terakhirDibuat'] = $terakhirDibuat;
            }
        }

        foreach ($this->ambilLogPembuatanDosen(self::KONTEKS_MATERI, $kodeMataKuliah) as $log) {
            if (preg_match('/\(\s*copy\s*\)\s*$/i', (string) $log->context_name) === 1) {
                continue;
            }

            $namaKelas = $this->namaKelasDariKonteks($log->context_name);
            if ($namaKelas === null) {
                continue;
            }

            $kunci = $this->kunciPasangan(
                (int) $log->actor_user_id,
                $log->kode_mata_kuliah,
                $namaKelas,
                trim((string) $log->tahun_akademik) ?: null,
                trim((string) $log->semester_label) ?: null,
            );
            if (isset($baris[$kunci])) {
                $baris[$kunci]['materiLogs'][] = $log;
            }
        }

        $baris = array_values($baris);
        usort($baris, fn (array $a, array $b): int => [
            $a['kodeMataKuliah'],
            $a['kelas'],
            $a['dosen'],
        ] <=> [
            $b['kodeMataKuliah'],
            $b['kelas'],
            $b['dosen'],
        ]);

        return [
            'baris' => $baris,
            'jumlahLogTanpaKonteksKelas' => $jumlahLogTanpaKonteksKelas,
            'jumlahLogSalinanDikecualikan' => $jumlahLogSalinanDikecualikan,
        ];
    }

    /**
     * @param  list<string>  $konteks
     * @return Collection<int, LogAktivitas>
     */
    private function ambilLogPembuatanDosen(array $konteks, string $kodeMataKuliah): Collection
    {
        return LogAktivitas::query()
            ->join('users as pelaku', 'pelaku.id', '=', 'log_aktivitas.actor_user_id')
            ->join('import_batches as batch', 'batch.id', '=', 'log_aktivitas.import_batch_id')
            ->where('pelaku.role', 'dosen')
            ->where('log_aktivitas.actor_role', LogAktivitas::PERAN_DOSEN)
            ->where('log_aktivitas.event_name', LogAktivitas::EVENT_TUGAS_DIBUAT)
            ->whereIn('log_aktivitas.context_type', $konteks)
            ->where('log_aktivitas.kode_mata_kuliah', $kodeMataKuliah)
            ->select([
                'log_aktivitas.id',
                'log_aktivitas.actor_user_id',
                'log_aktivitas.kode_mata_kuliah',
                'log_aktivitas.nama_mata_kuliah',
                'log_aktivitas.context_name',
                'log_aktivitas.occurred_at',
                'pelaku.nama as nama_dosen',
                'batch.tahun_akademik',
                'batch.semester_label',
            ])
            ->orderBy('log_aktivitas.occurred_at')
            ->get();
    }

    private function kunciPasangan(
        int $dosenId,
        string $kodeMataKuliah,
        string $kelas,
        ?string $tahunAkademik,
        ?string $semester,
    ): string {
        return hash('sha256', serialize([$dosenId, $kodeMataKuliah, $kelas, $tahunAkademik, $semester]));
    }

    private function kunciJadwal(
        string $kodeMataKuliah,
        string $kelas,
        ?string $tahunAkademik,
        ?string $semester,
    ): string {
        return hash('sha256', serialize([$kodeMataKuliah, $kelas, $tahunAkademik, $semester]));
    }

    /**
     * @param  list<array{
     *   dosen: string,
     *   dosenId: int,
     *   key: string,
     *   jadwalKey: string,
     *   kodeMataKuliah: string,
     *   namaMataKuliah: ?string,
     *   kelas: string,
     *   tahunAkademik: ?string,
     *   semester: ?string,
     *   jumlahLog: int,
     *   terakhirDibuat: CarbonImmutable,
     *   tugasLogs: list<LogAktivitas>,
     *   materiLogs: list<LogAktivitas>
     * }>  $barisLog
     * @param  array<string, mixed>  $jadwalKelasInput
     * @return list<array{
     *   dosen: string,
     *   dosenId: int,
     *   key: string,
     *   jadwalKey: string,
     *   kodeMataKuliah: string,
     *   namaMataKuliah: ?string,
     *   kelas: string,
     *   tahunAkademik: ?string,
     *   semester: ?string,
     *   jumlahLog: int,
     *   terakhirDibuat: CarbonImmutable,
     *   tanggalPertemuanInput: ?string,
     *   tanggalPertemuan: ?string,
     *   jadwalPerkiraan: bool,
     *   errorJadwal: ?string,
     *   mingguan: list<array{
     *     nomor: int,
     *     targetMulai: ?CarbonImmutable,
     *     targetSampai: ?CarbonImmutable,
     *     tugas: array{status: string, jumlah: int, title: string},
     *     materi: array{status: string, jumlah: int, title: string}
     *   }>
     * }>
     */
    private function buatMatriksPengampu(
        array $barisLog,
        array $jadwalKelasInput,
        ?string $pilotJadwalKey,
        ?CarbonImmutable $pilotTanggalPertemuan,
        bool $pilotJadwalPerkiraan,
        ?string $pilotErrorJadwal,
        ?string $inputTanggalPilot,
    ): array {
        $matriks = [];

        foreach ($barisLog as $baris) {
            $jadwalKey = $baris['jadwalKey'];
            $isPilot = $pilotJadwalKey !== null && $jadwalKey === $pilotJadwalKey;
            $inputKelas = array_key_exists($jadwalKey, $jadwalKelasInput)
                ? (is_string($jadwalKelasInput[$jadwalKey]) ? $jadwalKelasInput[$jadwalKey] : 'invalid')
                : ($isPilot ? $inputTanggalPilot : null);

            if ($isPilot) {
                $tanggalPertemuan = $pilotTanggalPertemuan;
                $jadwalPerkiraan = $pilotJadwalPerkiraan;
                $errorJadwal = $pilotErrorJadwal;
            } else {
                [$tanggalPertemuan, $errorJadwal] = $this->tentukanTanggalPertemuan($inputKelas);
                $jadwalPerkiraan = false;
            }

            $tugas = array_map(
                fn (LogAktivitas $log): array => $this->barisAktivitas($log, $tanggalPertemuan, $jadwalPerkiraan, $errorJadwal),
                $baris['tugasLogs'],
            );
            $materi = array_map(
                fn (LogAktivitas $log): array => $this->barisAktivitas($log, $tanggalPertemuan, $jadwalPerkiraan, $errorJadwal),
                $baris['materiLogs'],
            );
            $matriks[] = [
                'dosen' => $baris['dosen'],
                'dosenId' => $baris['dosenId'],
                'key' => $baris['key'],
                'jadwalKey' => $jadwalKey,
                'kodeMataKuliah' => $baris['kodeMataKuliah'],
                'namaMataKuliah' => $baris['namaMataKuliah'],
                'kelas' => $baris['kelas'],
                'tahunAkademik' => $baris['tahunAkademik'],
                'semester' => $baris['semester'],
                'jumlahLog' => $baris['jumlahLog'],
                'terakhirDibuat' => $baris['terakhirDibuat'],
                'tanggalPertemuanInput' => is_string($inputKelas) && $inputKelas !== 'invalid' ? $inputKelas : null,
                'tanggalPertemuan' => $tanggalPertemuan?->toDateString(),
                'jadwalPerkiraan' => $jadwalPerkiraan,
                'errorJadwal' => $errorJadwal,
                'mingguan' => $this->buatMatriksMingguan($tugas, $materi, $tanggalPertemuan, $errorJadwal),
            ];
        }

        return $matriks;
    }

    /**
     * @return array{0: ?CarbonImmutable, 1: ?string}
     */
    private function tentukanTanggalPertemuan(?string $input): array
    {
        if ($input === null || trim($input) === '') {
            return [null, null];
        }

        if (preg_match('/^\d{4}-\d{2}-\d{2}$/', $input) !== 1) {
            return [null, 'Tanggal pertemuan tidak valid. Pilih tanggal yang benar.'];
        }

        $tanggal = CarbonImmutable::createFromFormat('!Y-m-d', $input);
        if ($tanggal === false || $tanggal->format('Y-m-d') !== $input) {
            return [null, 'Tanggal pertemuan tidak valid. Pilih tanggal yang benar.'];
        }

        return [$tanggal, null];
    }

    private function namaKelasDariKonteks(?string $konteks): ?string
    {
        if ($konteks === null) {
            return null;
        }

        preg_match_all(
            '/(?:\bkelas\s*)?(?:\bIF\s*)?(?:-\s*)?(?:2)?([A-E])\s*(Pagi|Malam)\b/i',
            $konteks,
            $matches,
            PREG_SET_ORDER,
        );

        $kelas = [];
        foreach ($matches as $match) {
            $label = 'Kelas '.strtoupper($match[1]).' '.ucfirst(strtolower($match[2]));
            $kelas[$label] = $label;
        }

        if (\count($kelas) === 1) {
            return reset($kelas);
        }

        if ($kelas === [] && str_contains(mb_strtolower($konteks), 'batamindo')) {
            return 'Kelas Batamindo';
        }

        return null;
    }

    /**
     * @return array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}
     */
    private function barisAktivitas(
        LogAktivitas $log,
        ?CarbonImmutable $jumatPertama,
        bool $jumatPerkiraan,
        ?string $errorJadwal,
    ): array {
        $minggu = $this->rekapTugas->nomorMingguTugas($log->context_name)
            ?? $this->nomorMingguMateri($log->context_name);
        $dibuat = CarbonImmutable::parse($log->occurred_at);
        $target = $minggu !== null && $jumatPertama !== null && $errorJadwal === null
            ? $jumatPertama->addWeeks($minggu - 1)
            : null;
        $targetMulai = $target?->subDay();

        if ($errorJadwal !== null) {
            $status = 'jadwal_tidak_valid';
            $labelStatus = 'Periksa tanggal pertemuan';
        } elseif ($minggu === null) {
            $status = 'minggu_tidak_diketahui';
            $labelStatus = 'Minggu tujuan tidak tercantum';
        } elseif ($target === null) {
            $status = 'jadwal_belum_tersedia';
            $labelStatus = 'Jadwal belum tersedia';
        } else {
            $tepatWaktu = $dibuat->lessThanOrEqualTo($target->endOfDay());
            $status = $tepatWaktu ? 'tepat_waktu' : 'terlambat';
            $labelStatus = $jumatPerkiraan ? 'Perkiraan: ' : '';
            $labelStatus .= $tepatWaktu ? 'Tepat waktu' : 'Terlambat';
        }

        return [
            'minggu' => $minggu,
            'nama' => $log->context_name,
            'dibuat' => $dibuat,
            'targetMulai' => $targetMulai,
            'target' => $target,
            'status' => $status,
            'labelStatus' => $labelStatus,
        ];
    }

    /**
     * @param  list<array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}>  $tugas
     * @param  list<array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}>  $materi
     * @return list<array{
     *   nomor: int,
     *   targetMulai: ?CarbonImmutable,
     *   targetSampai: ?CarbonImmutable,
     *   tugas: array{status: string, jumlah: int, title: string},
     *   materi: array{status: string, jumlah: int, title: string}
     * }>
     */
    private function buatMatriksMingguan(
        array $tugas,
        array $materi,
        ?CarbonImmutable $jumatPertama,
        ?string $errorJadwal,
    ): array {
        $sekarang = CarbonImmutable::now();
        $mingguan = [];

        for ($nomor = 1; $nomor <= self::JUMLAH_MINGGU; $nomor++) {
            $targetSampai = $jumatPertama?->addWeeks($nomor - 1);
            $targetMulai = $targetSampai?->subDay();
            $tugasMingguIni = array_values(array_filter(
                $tugas,
                fn (array $baris): bool => $baris['minggu'] === $nomor,
            ));
            $materiMingguIni = array_values(array_filter(
                $materi,
                fn (array $baris): bool => $baris['minggu'] === $nomor,
            ));

            $mingguan[] = [
                'nomor' => $nomor,
                'targetMulai' => $targetMulai,
                'targetSampai' => $targetSampai,
                'tugas' => $this->statusMingguan($tugasMingguIni, 'tugas', $targetMulai, $targetSampai, $sekarang, $errorJadwal),
                'materi' => $this->statusMingguan($materiMingguIni, 'materi', $targetMulai, $targetSampai, $sekarang, $errorJadwal),
            ];
        }

        return $mingguan;
    }

    /**
     * @param  list<array{minggu: ?int, nama: string, dibuat: CarbonImmutable, targetMulai: ?CarbonImmutable, target: ?CarbonImmutable, status: string, labelStatus: string}>  $aktivitas
     * @return array{status: string, jumlah: int, title: string}
     */
    private function statusMingguan(
        array $aktivitas,
        string $jenis,
        ?CarbonImmutable $targetMulai,
        ?CarbonImmutable $targetSampai,
        CarbonImmutable $sekarang,
        ?string $errorJadwal,
    ): array {
        $jumlah = \count($aktivitas);
        $rentangTarget = $targetMulai !== null && $targetSampai !== null
            ? $targetMulai->translatedFormat('d M Y').' - '.$targetSampai->translatedFormat('d M Y')
            : 'belum tersedia';

        if ($errorJadwal !== null) {
            return [
                'status' => 'jadwal_tidak_valid',
                'jumlah' => $jumlah,
                'title' => 'Jadwal pertemuan tidak valid; status unggahan belum dapat dihitung.',
            ];
        }

        if ($targetSampai === null) {
            return [
                'status' => 'jadwal_belum_tersedia',
                'jumlah' => $jumlah,
                'title' => 'Tanggal target belum tersedia.',
            ];
        }

        if ($jumlah === 0) {
            $sudahLewatTarget = $sekarang->greaterThan($targetSampai->endOfDay());

            return [
                'status' => $sudahLewatTarget ? 'terlambat' : 'menunggu',
                'jumlah' => 0,
                'title' => 'Belum ada log unggahan '.$jenis.'. Target: '.$rentangTarget.'.',
            ];
        }

        $jumlahTerlambat = \count(array_filter(
            $aktivitas,
            fn (array $baris): bool => $baris['status'] === 'terlambat',
        ));
        $status = $jumlahTerlambat > 0 ? 'terlambat' : 'tepat_waktu';
        $rincian = array_map(
            fn (array $baris): string => $baris['nama'].' — '.$baris['dibuat']->translatedFormat('d M Y H:i').' ('.$baris['labelStatus'].')',
            $aktivitas,
        );

        return [
            'status' => $status,
            'jumlah' => $jumlah,
            'title' => \count($aktivitas).' log '.$jenis.'. Target: '.$rentangTarget.'. '.implode(' | ', $rincian),
        ];
    }

    private function konteksMilikKelasPilot(?string $konteks): bool
    {
        $konteks = mb_strtolower((string) $konteks);

        return str_contains($konteks, '2c pagi') && ! str_contains($konteks, 'malam');
    }

    private function nomorMingguMateri(string $nama): ?int
    {
        if (preg_match('/\b(?:materi|modul)\s*(?:ke\s*-?\s*)?(\d{1,2})\b/i', $nama, $matches) !== 1) {
            return null;
        }

        $minggu = (int) $matches[1];

        return $minggu >= 1 && $minggu <= 30 ? $minggu : null;
    }

    /**
     * @return array{0: ?CarbonImmutable, 1: bool, 2: ?string}
     */
    private function tentukanJumatPertama(Kelas $kelas, ?string $input): array
    {
        if ($input === null || trim($input) === '') {
            $seninPertama = CarbonImmutable::parse($this->rekapTugas->awalMingguSemester($kelas));

            return [$seninPertama->addDays(4), true, null];
        }

        $tanggal = CarbonImmutable::createFromFormat('!Y-m-d', $input);
        if ($tanggal === false || $tanggal->format('Y-m-d') !== $input) {
            return [null, false, 'Tanggal tidak valid. Pilih tanggal Jumat pertama dalam format yang benar.'];
        }

        if (! $tanggal->isFriday()) {
            return [null, false, 'Tanggal pertemuan pertama harus hari Jumat.'];
        }

        return [$tanggal, false, null];
    }
}
