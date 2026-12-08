<?php
$base = dirname(__DIR__).'/laravel';
require $base.'/vendor/autoload.php';
$app = require $base.'/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use Illuminate\Support\Facades\DB;
$db = DB::getDatabaseName();
$tables = DB::select('show tables');
$names = array_map(fn($t) => array_values((array)$t)[0], $tables);
foreach ($names as $t) {
    if (in_array($t, ['cache','cache_locks','jobs','job_batches','failed_jobs','sessions','password_reset_tokens','migrations'])) continue;
    echo "### $t\n";
    foreach (DB::select("show full columns from `$t`") as $c) {
        echo "  $c->Field | $c->Type | null=$c->Null | key=$c->Key | default=" . ($c->Default ?? 'NULL') . " | extra=$c->Extra\n";
    }
    $fks = DB::select("select COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME from information_schema.KEY_COLUMN_USAGE where TABLE_SCHEMA=? and TABLE_NAME=? and REFERENCED_TABLE_NAME is not null", [$db, $t]);
    foreach ($fks as $f) echo "  FK $f->COLUMN_NAME -> $f->REFERENCED_TABLE_NAME.$f->REFERENCED_COLUMN_NAME\n";
    echo "\n";
}
