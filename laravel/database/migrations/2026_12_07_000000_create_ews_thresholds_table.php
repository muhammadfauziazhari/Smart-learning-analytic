<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Ambang EWS resmi (FR-17), terpisah per peran.
     *
     * Nilai bawaan sengaja sama dengan batas yang dipakai layanan analytics
     * (0,40 dan 0,65). Dengan begitu, sebelum Admin/Kaprodi mengubah apa pun,
     * status EWS tidak melompat hanya karena fitur ini dipasang. Setelah
     * baris ini ada, seluruh status dihitung ulang dari skor risiko dan
     * ambang yang tersimpan — bukan dari config/services.php.
     */
    public function up(): void
    {
        Schema::create('ews_thresholds', function (Blueprint $table) {
            $table->id();
            $table->string('role', 20)->unique(); // dosen | kaprodi
            $table->decimal('perhatian', 4, 3);
            $table->decimal('at_risk', 4, 3);
            $table->foreignId('updated_by')->nullable()->constrained('users')->nullOnDelete();
            $table->timestamps();
        });

        $sekarang = now();

        DB::table('ews_thresholds')->insert([
            [
                'role' => 'dosen',
                'perhatian' => 0.400,
                'at_risk' => 0.650,
                'updated_by' => null,
                'created_at' => $sekarang,
                'updated_at' => $sekarang,
            ],
            [
                'role' => 'kaprodi',
                'perhatian' => 0.400,
                'at_risk' => 0.650,
                'updated_by' => null,
                'created_at' => $sekarang,
                'updated_at' => $sekarang,
            ],
        ]);
    }

    public function down(): void
    {
        Schema::dropIfExists('ews_thresholds');
    }
};
