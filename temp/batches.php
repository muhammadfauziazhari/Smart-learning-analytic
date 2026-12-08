<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
foreach(DB::select('describe import_batches') as $c){ echo $c->Field."\n"; }
echo "---\n";
foreach(DB::table('import_batches')->orderBy('id')->get() as $b){ print_r($b); }
