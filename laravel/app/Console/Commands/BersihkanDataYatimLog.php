<?php

namespace App\Console\Commands;

use App\Services\PembersihDataLog;
use Illuminate\Console\Command;

/**
 * Bersihkan mata kuliah, kelas, penugasan, analitik, dan akun dosen
 * otomatis (`@edutrack.local`) yang tertinggal setelah log dihapus.
 */
class BersihkanDataYatimLog extends Command
{
    protected $signature = 'log:bersihkan-yatim';

    protected $description = 'Bersihkan akun dosen otomatis dan penugasan kelas yang tidak lagi memiliki log';

    public function handle(PembersihDataLog $pembersih): int
    {
        $hasil = $pembersih->bersihkanDataYatim();

        $this->info(sprintf(
            'Pembersihan selesai: %d mata kuliah, %d kelas, dan %d akun dosen otomatis dihapus.',
            $hasil['mata_kuliah_dihapus'],
            $hasil['kelas_dihapus'],
            $hasil['akun_dihapus'],
        ));

        return self::SUCCESS;
    }
}
