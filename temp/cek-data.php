<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
echo "hasil_analitik: ".DB::table('hasil_analitik')->count()."\n";
foreach (DB::table('hasil_analitik')->select('kode_mata_kuliah', DB::raw('count(*) as n'))->groupBy('kode_mata_kuliah')->get() as $r) echo "  $r->kode_mata_kuliah: $r->n\n";
echo "log_aktivitas: ".DB::table('log_aktivitas')->count()."\n";
echo "users: ".DB::table('users')->count()."\n";
foreach (DB::table('users')->select('role', DB::raw('count(*) as n'))->groupBy('role')->get() as $r) echo "  $r->role: $r->n\n";
echo "kelas: ".DB::table('kelas')->count()."\n";
echo "mata_kuliah: ".DB::table('mata_kuliah')->count()."\n";
