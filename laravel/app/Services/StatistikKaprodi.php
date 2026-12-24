<?php

namespace App\Services;

use App\Models\Kelas;
use App\Models\User;
use Illuminate\Support\Collection;

/**
 * Data statistik analitik untuk dashboard Kaprodi (FR-21 / FRK-15).
 *
 * Perhitungannya sendiri ada di StatistikKelas karena Dosen (FR-20)
 * memakai angka yang sama persis. Yang membedakan hanya cakupan kelas
 * dan cara presentation-nya, jadi kelas ini hanya:
 *
 *   1. mengambil kelas sesuai cakupan Kaprodi,
 *   2. menghitung statistik tiap kelas,
 *   3. merangkumnya.
 *
     * Cakupan: Kaprodi melihat seluruh kelas pada program studi yang terhubung
     * ke akunnya. Aksesnya lewat `Kelas::scopeUntukPengguna()`.
 */
class StatistikKaprodi
{
    public function __construct(
        private StatistikKelas $statistikKelas,
        private PenentuStatusEws $penentuEws,
    ) {}

    /**
     * Susun seluruh data dashboard Kaprodi.
     *
     * @return array<string, mixed>
     */
    public function untuk(User $kaprodi, array $filter = []): array
    {
        $kelasList = $this->kelasTerlihat($kaprodi, $filter);

        $daftarKelas = [];

        // Semua kelas dihitung dalam satu panggilan supaya agregasi log dan
        // layanan analytics tidak diulang untuk tiap kelas.
        foreach ($this->statistikKelas->untukBanyak($kelasList) as $data) {
            // Status EWS Kaprodi memakai ambang peran `kaprodi`, yang bisa
            // berbeda dari ambang Dosen (FRK-13).
            $daftarKelas[] = $this->penentuEws->selaraskanKelas($data, 'kaprodi');
        }

        $rekap = $this->statistikKelas->ringkasan($kelasList, $daftarKelas);

        [$perluPerhatian, $jumlahPerluPerhatian] = $this->kumpulkanPerluPerhatian($daftarKelas);

        return $rekap + [
            'kelas' => $daftarKelas,
            'perluPerhatian' => $perluPerhatian,
            'jumlahPerluPerhatian' => $jumlahPerluPerhatian,
            'jumlahTampilPerluPerhatian' => count($perluPerhatian),
            // Bernilai false kalau ada kelas berisi mahasiswa yang belum
            // pernah dianalisis (mis. layanan analytics mati, FR-12a).
            // Daftar kosong karena itu tidak boleh dibaca sebagai "aman".
            'analisisAda' => $kelasList->isNotEmpty() && $this->semuaKelasTeranalisis($daftarKelas),
        ];
    }

    /**
     * Daftar mahasiswa berisiko lintas kelas pada program studi.
     *
     * Satu mahasiswa bisa terdaftar di lebih dari satu kelas/mata kuliah.
     * Untuk daftar prodi dihitung sekali per NIM (pakai risiko tertinggi)
     * supaya jumlahnya tidak melebihi mahasiswa unik di kartu ringkasan.
     *
     * @param  list<array<string, mixed>>  $daftarKelas
     * @return array{0: list<array<string, mixed>>, 1: int}
     */
    private function kumpulkanPerluPerhatian(array $daftarKelas): array
    {
        $unik = [];

        foreach ($daftarKelas as $data) {
            foreach ($data['mahasiswa'] ?? [] as $m) {
                if (! in_array($m['level'] ?? null, ['high', 'medium'], true)) {
                    continue;
                }

                $nim = (string) $m['nim'];
                $baris = [
                    'nim' => $nim,
                    'nama' => $m['nama'],
                    'kelas' => $data['labelKelas'],
                    'kelasNama' => $data['kelasNama'] ?? $data['labelKelas'],
                    'mataKuliah' => $data['nama'],
                    'event' => $m['event'],
                    'hari' => $m['hari'],
                    'tugas' => $m['tugas'],
                    'engagement' => $m['engagement'],
                    'klaster' => $m['klaster'],
                    'level' => $m['level'],
                    'risk' => $m['risk'],
                ];

                if (! isset($unik[$nim]) || ($baris['risk'] ?? -1) > ($unik[$nim]['risk'] ?? -1)) {
                    $unik[$nim] = $baris;
                }
            }
        }

        $kandidat = array_values($unik);

        usort($kandidat, function ($a, $b) {
            $risikoA = $a['risk'] ?? -1;
            $risikoB = $b['risk'] ?? -1;

            if ($risikoA !== $risikoB) {
                return $risikoB <=> $risikoA;
            }

            return $a['event'] <=> $b['event'];
        });

        return [
            array_slice($kandidat, 0, 10),
            count($kandidat),
        ];
    }

    /**
     * True kalau semua kelas berisi mahasiswa sudah dianalisis.
     *
     * @param  list<array<string, mixed>>  $daftarKelas
     */
    private function semuaKelasTeranalisis(array $daftarKelas): bool
    {
        foreach ($daftarKelas as $data) {
            if (($data['terdaftar'] ?? 0) > 0 && ! ($data['analisisAda'] ?? false)) {
                return false;
            }
        }

        return true;
    }

    /**
     * Kelas milik program studi Kaprodi, urut dari kode mata kuliah.
     *
     * @return Collection<int, Kelas>
     */
    private function kelasTerlihat(User $kaprodi, array $filter = [])
    {
        return Kelas::query()
            ->untukPengguna($kaprodi)
            ->with(['mataKuliah'])
            ->when($filter['semester'] ?? null, fn ($q, $value) => $q->where('semester', $value))
            ->when($filter['kelas_id'] ?? null, fn ($q, $value) => $q->whereKey($value))
            ->when($filter['mata_kuliah'] ?? null, fn ($q, $value) => $q->whereHas('mataKuliah', fn ($mk) => $mk->where('kode', $value)))
            ->when($filter['periode'] ?? null, fn ($q, $value) => $q->untukPeriode($value))
            ->orderBy('kode')
            ->get()
            ->sortBy(fn (Kelas $k) => (string) ($k->mataKuliah?->kode ?? ''))
            ->values();
    }
}
