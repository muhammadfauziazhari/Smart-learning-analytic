<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::create('ews_tindak_lanjut', function (Blueprint $table) {
            $table->id();
            $table->foreignId('dosen_id')->constrained('users')->cascadeOnDelete();
            $table->string('nim', 32);
            $table->string('kode_mata_kuliah', 32)->nullable();
            $table->string('status', 20)->default('belum'); // belum | dihubungi
            $table->text('catatan')->nullable();
            $table->timestamp('ditindaklanjuti_at')->nullable();
            $table->timestamps();

            $table->unique(['dosen_id', 'nim'], 'ews_tindak_lanjut_unik');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('ews_tindak_lanjut');
    }
};
