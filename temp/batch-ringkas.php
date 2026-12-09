<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
foreach(DB::table('import_batches')->orderBy('id')->get() as $b){
  echo "batch $b->id file=$b->nama_file mk=$b->kode_mata_kuliah rows=$b->jumlah_baris ok=$b->jumlah_berhasil dup=$b->jumlah_duplikat gagal=$b->jumlah_gagal status=$b->status\n";
}
