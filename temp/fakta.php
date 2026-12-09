<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
echo "unique_nim=".DB::table('hasil_analitik')->distinct()->count('nim')."\n";
echo "batches=".DB::table('import_batches')->count()."\n";
foreach(DB::table('import_batches')->orderBy('id')->get() as $b){ echo "  batch $b->id $b->nama_file rows=$b->jumlah_baris tersimpan=$b->jumlah_tersimpan status=$b->status\n"; }
echo "kelas_per_mk:\n";
foreach(DB::table('kelas')->join('mata_kuliah','kelas.mata_kuliah_id','=','mata_kuliah.id')->select('mata_kuliah.kode',DB::raw('count(*) n'))->groupBy('mata_kuliah.kode')->get() as $r){ echo "  $r->kode=$r->n\n"; }
echo "log_range=".DB::table('log_aktivitas')->min('occurred_at')." s/d ".DB::table('log_aktivitas')->max('occurred_at')."\n";
echo "komponen_kosong=".DB::table('hasil_analitik')->where(function($q){$q->whereNull('komponen')->orWhere('komponen','[]')->orWhere('komponen','{}');})->count()."\n";
