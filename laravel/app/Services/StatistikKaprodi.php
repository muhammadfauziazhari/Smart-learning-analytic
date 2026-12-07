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

        return $this->statistikKelas->ringkasan($kelasList, $daftarKelas) + [
            'kelas' => $daftarKelas,
        ];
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
