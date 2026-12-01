<?php
$base = 'C:/laragon/www/smart-learning-analytic/laravel';
require $base.'/vendor/autoload.php';
$app = require_once $base.'/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
echo 'MySQL server: '.Illuminate\Support\Facades\DB::selectOne('select version() v')->v.PHP_EOL;
echo 'PHP: '.PHP_VERSION.PHP_EOL;
$pdo = Illuminate\Support\Facades\DB::connection()->getPdo();
echo 'Driver: '.$pdo->getAttribute(PDO::ATTR_DRIVER_NAME).PHP_EOL;
