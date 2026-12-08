<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
echo "unique_nim=".DB::table('hasil_analitik')->distinct()->count('nim')."\n";
foreach(DB::table('kelas')->join('mata_kuliahs','kelas.mata_kuliah_id','=','mata_kuliahs.id')->select('mata_kuliahs.kode',DB::raw('count(*) n'))->groupBy('mata_kuliahs.kode')->get() as $r){ echo "  $r->kode=$r->n\n"; }
echo "log_range=".DB::table('log_aktivitas')->min('occurred_at')." s/d ".DB::table('log_aktivitas')->max('occurred_at')."\n";
echo "komponen_kosong=".DB::table('hasil_analitik')->where(function($q){$q->whereNull('komponen')->orWhere('komponen','[]')->orWhere('komponen','{}');})->count()."\n";
echo "komponen_terisi=".DB::table('hasil_analitik')->whereNotNull('komponen')->where('komponen','<>','[]')->where('komponen','<>','{}')->count()."\n";
