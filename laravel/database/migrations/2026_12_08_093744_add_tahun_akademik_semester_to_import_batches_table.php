<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Penanda konteks tahun ajaran/semester pada batch import log.
     * Opsional: log LMS tidak memuat field ini, admin memilih manual saat upload.
     */
    public function up(): void
    {
        Schema::table('import_batches', function (Blueprint $table) {
            $table->string('tahun_akademik', 16)->nullable()->after('periode');
            $table->string('semester_label', 16)->nullable()->after('tahun_akademik'); // Ganjil / Genap
        });
    }

    public function down(): void
    {
        Schema::table('import_batches', function (Blueprint $table) {
            $table->dropColumn(['tahun_akademik', 'semester_label']);
        });
    }
};
