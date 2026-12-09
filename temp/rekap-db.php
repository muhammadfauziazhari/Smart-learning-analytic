<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
$q = DB::table('hasil_analitik')
  ->selectRaw("kode_mata_kuliah, count(*) n, count(distinct nim) mhs, count(distinct cluster_label) klaster, min(engagement_rate) min_e, avg(engagement_rate) avg_e, max(engagement_rate) max_e")
  ->groupBy('kode_mata_kuliah')->get();
foreach($q as $r){ echo "$r->kode_mata_kuliah n=$r->n mhs=$r->mhs klaster=$r->klaster eng_min=$r->min_e avg=$r->avg_e max=$r->max_e\n"; }
$risk = DB::table('hasil_analitik')->selectRaw('kode_mata_kuliah, risk_level, count(*) n')->groupBy('kode_mata_kuliah','risk_level')->get();
foreach($risk as $r){ echo "$r->kode_mata_kuliah $r->risk_level=$r->n\n"; }
echo "komponen terisi: ".DB::table('hasil_analitik')->whereNotNull('komponen')->count()."\n";
echo "batch terakhir: ".DB::table('hasil_analitik')->max('updated_at')."\n";
