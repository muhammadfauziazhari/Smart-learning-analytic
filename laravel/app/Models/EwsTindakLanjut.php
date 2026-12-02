<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class EwsTindakLanjut extends Model
{
    protected $table = 'ews_tindak_lanjut';

    protected $fillable = [
        'dosen_id',
        'nim',
        'kode_mata_kuliah',
        'status',
        'catatan',
        'ditindaklanjuti_at',
    ];

    protected function casts(): array
    {
        return [
            'ditindaklanjuti_at' => 'datetime',
        ];
    }
}
