<?php
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
try {
    echo 'DB OK: '.Illuminate\Support\Facades\DB::selectOne('select 1 as x')->x;
} catch (Throwable $e) {
    echo 'DB MATI';
}
