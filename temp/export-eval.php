<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;

foreach (['IF209','IF207'] as $kode) {
    $roster = DB::table('hasil_analitik')->where('kode_mata_kuliah',$kode)->pluck('nim')->all();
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
        ->whereIn('actor_identifier', $roster)
        ->groupBy('actor_identifier')
        ->get()
        ->keyBy('nim');
    $fp = fopen("C:/laragon/www/smart-learning-analytic/temp/eval-$kode.csv", 'w');
    fputcsv($fp, ['nim','event','hari','tugas','jenis','kuis','engagement','cluster_label']);
    foreach (DB::table('hasil_analitik')->where('kode_mata_kuliah',$kode)->orderBy('nim')->get() as $h) {
        $r = $rows->get($h->nim);
        if (!$r) continue;
        fputcsv($fp, [$h->nim,$r->event,$r->hari,$r->tugas,$r->jenis,$r->kuis,$h->engagement_rate,$h->cluster_label]);
    }
    fclose($fp);
    echo "$kode roster=".count($roster)." matched=".$rows->count()."\n";
}
