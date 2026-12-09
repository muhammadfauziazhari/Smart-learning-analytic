<?php
$base = dirname(__DIR__).'/laravel';
require $base.'/vendor/autoload.php';
$app = require $base.'/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
foreach (['fakultas','prodis','mata_kuliahs','kelas','users','kelas_dosen','dosen_mata_kuliah','kelas_mahasiswa','import_batches','log_aktivitas','log_import_errors','hasil_analitik','ews_tindak_lanjut'] as $t) {
    echo $t.': '.DB::table($t)->count().PHP_EOL;
}
echo '--- kelas by mk'.PHP_EOL;
foreach (DB::table('kelas')->join('mata_kuliahs','mata_kuliahs.id','=','kelas.mata_kuliah_id')->selectRaw('mata_kuliahs.kode, count(*) n')->groupBy('mata_kuliahs.kode')->get() as $r) echo "$r->kode: $r->n\n";
echo '--- batch'.PHP_EOL;
foreach (DB::table('import_batches')->select('id','nama_file','status','jumlah_baris','jumlah_berhasil','jumlah_gagal','jumlah_duplikat','periode','kode_mata_kuliah')->get() as $r) echo json_encode($r).PHP_EOL;
echo '--- ews status'.PHP_EOL;
foreach (DB::table('ews_tindak_lanjut')->selectRaw('status, count(*) n')->groupBy('status')->get() as $r) echo "$r->status: $r->n\n";
echo '--- hasil analitik risk'.PHP_EOL;
foreach (DB::table('hasil_analitik')->selectRaw('risk_level, count(*) n')->groupBy('risk_level')->get() as $r) echo "$r->risk_level: $r->n\n";
