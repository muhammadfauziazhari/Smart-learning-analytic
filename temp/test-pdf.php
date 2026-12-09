<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
$u = \App\Models\User::first();
$pdf = \Barryvdh\DomPDF\Facade\Pdf::loadView('exports.ews-pdf', [
    'dosen' => $u,
    'baris' => [],
    'ringkasan' => ['high'=>1,'medium'=>2,'low'=>3,'belum'=>0],
    'filterLabel' => 'Semua status',
    'konteksFilter' => '-',
    'tanggalCetak' => now()->format('d/m/Y H:i'),
])->setPaper('a4','landscape');
file_put_contents('C:/laragon/www/smart-learning-analytic/temp/ews-test.pdf', $pdf->output());
echo "ok";
