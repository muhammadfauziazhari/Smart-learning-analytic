<?php

namespace App\Services;

use App\Models\EwsThreshold;

/**
 * Satu tempat yang menerjemahkan skor risiko menjadi status EWS.
 *
 * Sebelumnya terjemahan ini ada di StatistikKeaktifan dan ambangnya ditulis
 * di config/services.php. Sekarang ambang berasal dari tabel
 * `ews_thresholds`, dan status dihitung ulang setiap kali halaman diminta.
 *
 * Aturan penting:
 *
 *   1. Skor risiko menang atas `risk_level` analytics. `risk_level` dihitung
 *      Python dengan batas tetap (0,40/0,65); kalau dipakai terus, perubahan
 *      ambang oleh Admin/Kaprodi tidak akan berpengaruh.
 *   2. Kalau skor belum ada tetapi level analytics ada (data lama), level
 *      itu dipakai sebagai cadangan.
 *   3. Kalau keduanya tidak ada, statusnya `belum` — bukan `low`. Mahasiswa
 *      yang belum pernah dianalisis tidak boleh tampil sebagai "Aman".
 */
class PenentuStatusEws
{
    /**
     * @var array<string, EwsThreshold>
     */
    private array $ambang = [];

    /**
     * @var array<string, string>
     */
    public const LABEL = [
        'high' => 'At-Risk',
        'medium' => 'Perhatian',
        'low' => 'Aman',
        'belum' => 'Belum dihitung',
    ];

    /**
     * @var array<string, string>
     */
    public const WARNA = [
        'high' => 'merah',
        'medium' => 'kuning',
        'low' => 'hijau',
        'belum' => 'abu',
    ];

    public function untukPeran(string $peran): EwsThreshold
    {
        return $this->ambang[$peran] ??= EwsThreshold::untuk($peran);
    }

    /**
     * Ambang yang sedang berlaku, untuk ditampilkan di halaman.
     *
     * @return array{perhatian: float, at_risk: float}
     */
    public function ambang(string $peran): array
    {
        $threshold = $this->untukPeran($peran);

        return [
            'perhatian' => (float) $threshold->perhatian,
            'at_risk' => (float) $threshold->at_risk,
        ];
    }

    /**
     * Level internal (`high`/`medium`/`low`) atau null bila belum dihitung.
     */
    public function level(?string $levelAnalitik, ?float $risiko, string $peran): ?string
    {
        if ($risiko !== null) {
            return $this->untukPeran($peran)->level($risiko);
        }

        return in_array($levelAnalitik, ['high', 'medium', 'low'], true)
            ? $levelAnalitik
            : null;
    }

    /**
     * Status siap tampil: kode, label, dan warna.
     *
     * @return array{kode: string, label: string, warna: string}
     */
    public function status(?string $levelAnalitik, ?float $risiko, string $peran): array
    {
        $kode = $this->level($levelAnalitik, $risiko, $peran) ?? 'belum';

        return [
            'kode' => $kode,
            'label' => self::LABEL[$kode],
            'warna' => self::WARNA[$kode],
        ];
    }

    /**
     * Hitung ulang level semua mahasiswa dalam satu kelas.
     *
     * Dipakai StatistikDosen dan StatistikKaprodi supaya daftar mahasiswa,
     * kartu risiko tinggi, dan status EWS memakai ambang yang sama.
     * `risikoTinggi` ikut dihitung ulang karena StatistikKelas menghitungnya
     * dari level analytics yang batasnya tetap.
     *
     * @param  array<string, mixed>  $data
     * @return array<string, mixed>
     */
    public function selaraskanKelas(array $data, string $peran): array
    {
        $tinggi = 0;

        foreach ($data['mahasiswa'] ?? [] as $i => $mahasiswa) {
            $level = $this->level(
                $mahasiswa['level'] ?? null,
                isset($mahasiswa['risk']) ? (float) $mahasiswa['risk'] : null,
                $peran,
            );

            $data['mahasiswa'][$i]['level'] = $level;

            if ($level === 'high') {
                $tinggi++;
            }
        }

        $data['risikoTinggi'] = $tinggi;

        return $data;
    }
}
