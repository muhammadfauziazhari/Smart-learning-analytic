<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

/**
 * Ambang EWS per peran (FR-17).
 *
 * Satu baris untuk `dosen` dan satu untuk `kaprodi`, karena FRK-13 meminta
 * nilai yang bisa berbeda. Baris dibuat migration, jadi permintaan halaman
 * tidak menulis database. `untuk()` tetap memakai firstOrCreate supaya
 * instalasi lama atau database yang baru dipulihkan tidak error saat tabel
 * belum berisi baris.
 */
class EwsThreshold extends Model
{
    protected $table = 'ews_thresholds';

    public const PERAN = ['dosen', 'kaprodi'];

    /**
     * Nilai bawaan mengikuti kalibrasi layanan analytics (0,40 / 0,65),
     * supaya memasang fitur ini tidak mengubah status yang sudah tampil.
     *
     * @var array<string, array{perhatian: float, at_risk: float}>
     */
    public const BAWAAN = [
        'dosen' => ['perhatian' => 0.400, 'at_risk' => 0.650],
        'kaprodi' => ['perhatian' => 0.400, 'at_risk' => 0.650],
    ];

    protected $fillable = [
        'role',
        'perhatian',
        'at_risk',
        'updated_by',
    ];

    protected function casts(): array
    {
        return [
            'perhatian' => 'float',
            'at_risk' => 'float',
        ];
    }

    public function updatedBy(): BelongsTo
    {
        return $this->belongsTo(User::class, 'updated_by');
    }

    /**
     * Ambang untuk satu peran, dibuat dengan nilai bawaan bila belum ada.
     */
    public static function untuk(string $peran): self
    {
        $bawaan = self::BAWAAN[$peran] ?? self::BAWAAN['dosen'];

        return static::query()->firstOrCreate(
            ['role' => $peran],
            $bawaan + ['updated_by' => null],
        );
    }

    /**
     * Kedua ambang sekaligus, dikunci per peran.
     *
     * @return array<string, self>
     */
    public static function semua(): array
    {
        $hasil = [];

        foreach (self::PERAN as $peran) {
            $hasil[$peran] = self::untuk($peran);
        }

        return $hasil;
    }

    /**
     * Terjemahkan skor risiko (0..1) menjadi level internal.
     *
     * Level `high`/`medium`/`low` sengaja tetap dipakai supaya view, filter,
     * dan ekspor yang sudah ada tidak perlu mengganti nama status.
     */
    public function level(float $risiko): string
    {
        if ($risiko >= $this->at_risk) {
            return 'high';
        }

        if ($risiko >= $this->perhatian) {
            return 'medium';
        }

        return 'low';
    }
}
