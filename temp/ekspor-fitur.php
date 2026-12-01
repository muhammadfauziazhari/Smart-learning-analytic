<?php
require 'vendor/autoload.php';
$app = require 'C:/laragon/www/smart-learning-analytic/laravel/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
$dir = 'C:/laragon/www/smart-learning-analytic/temp';
foreach (['IF209','IF207'] as $kode) {
    $rows = DB::table('log_aktivitas')
        ->selectRaw('actor_identifier as nim')
        ->selectRaw('COUNT(*) as event')
        ->selectRaw('COUNT(DISTINCT DATE(occurred_at)) as hari')
        ->selectRaw("SUM(CASE WHEN event_name = 'A submission has been submitted.' THEN 1 ELSE 0 END) as tugas")
        ->selectRaw('COUNT(DISTINCT event_name) as jenis')
        ->selectRaw("SUM(CASE WHEN event_name LIKE 'Quiz access was prevented%' THEN 1 ELSE 0 END) as kuis")
        ->where('kode_mata_kuliah', $kode)
        ->where('actor_role', 'mahasiswa')
        ->whereBetween('occurred_at', ['2026-02-01','2026-07-31 23:59:59'])
        ->groupBy('actor_identifier')
        ->orderBy('actor_identifier')
        ->get();
    $fp = fopen("$dir/fitur-$kode.csv", 'w');
    fputcsv($fp, ['nim','event','hari','tugas','jenis','kuis']);
    foreach ($rows as $r) fputcsv($fp, [$r->nim,$r->event,$r->hari,$r->tugas,$r->jenis,$r->kuis]);
    fclose($fp);
    echo "$kode: ".count($rows)." mahasiswa\n";
}
