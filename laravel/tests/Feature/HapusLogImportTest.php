<?php

namespace Tests\Feature;

use App\Models\ImportBatch;
use App\Models\LogAktivitas;
use App\Models\LogImportError;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

/**
 * Admin dapat menghapus satu batch import log beserta data turunannya
 * (FR-10). Batch yang masih berjalan dan pengguna non-admin ditolak.
 */
class HapusLogImportTest extends TestCase
{
    use RefreshDatabase;

    private function pengguna(string $role, string $email): User
    {
        return User::create([
            'nama' => ucfirst($role),
            'email' => $email,
            'password' => 'rahasia123',
            'role' => $role,
        ]);
    }

    private function batch(User $admin, array $ubah = []): ImportBatch
    {
        return ImportBatch::create(array_replace([
            'admin_id' => $admin->id,
            'nama_file' => 'log-lms.csv',
            'path' => 'log-lms/arsip.csv',
            'kode_mata_kuliah' => 'IF209',
            'nama_mata_kuliah' => 'Jaringan Komputer',
            'jumlah_baris' => 2,
            'jumlah_berhasil' => 1,
            'jumlah_gagal' => 1,
            'status' => ImportBatch::STATUS_BERHASIL,
            'finished_at' => now(),
        ], $ubah));
    }

    private function log(ImportBatch $batch, string $sidikJari = 'sidik-jari-1'): LogAktivitas
    {
        return LogAktivitas::create([
            'import_batch_id' => $batch->id,
            'occurred_at' => '2026-10-14 14:50:00',
            'periode' => '2026-10',
            'actor_name' => 'Budi Santoso 3312501013',
            'actor_identifier' => '3312501013',
            'actor_role' => LogAktivitas::PERAN_MAHASISWA,
            'event_name' => 'Course viewed',
            'kode_mata_kuliah' => 'IF209',
            'nama_mata_kuliah' => 'Jaringan Komputer',
            'sidik_jari' => $sidikJari,
        ]);
    }

    private function error(ImportBatch $batch): LogImportError
    {
        return LogImportError::create([
            'import_batch_id' => $batch->id,
            'nomor_baris' => 2,
            'kolom' => 'Time',
            'kode_error' => LogImportError::KODE_WAKTU_TIDAK_VALID,
            'pesan' => 'Waktu tidak valid.',
        ]);
    }

    public function test_admin_menghapus_batch_beserta_log_error_dan_file_arsip(): void
    {
        Storage::fake('local');
        Storage::disk('local')->put('log-lms/arsip.csv', 'isi log');

        $admin = $this->pengguna('admin', 'admin@hapus.local');
        $batch = $this->batch($admin);
        $log = $this->log($batch);
        $error = $this->error($batch);

        $batchLain = $this->batch($admin, [
            'nama_file' => 'log-lain.csv',
            'path' => 'log-lms/lain.csv',
            'finished_at' => now()->subDay(),
        ]);
        $logLain = $this->log($batchLain, 'sidik-jari-lain');
        Storage::disk('local')->put('log-lms/lain.csv', 'isi lain');

        $response = $this->actingAs($admin)
            ->delete("/admin/log-import/{$batch->id}");

        $response->assertRedirect(route('admin.logs.index'));
        $response->assertSessionHas('success');

        $this->assertDatabaseMissing('import_batches', ['id' => $batch->id]);
        $this->assertDatabaseMissing('log_aktivitas', ['id' => $log->id]);
        $this->assertDatabaseMissing('log_import_errors', ['id' => $error->id]);
        $this->assertFalse(Storage::disk('local')->exists('log-lms/arsip.csv'));

        // Batch lain tidak ikut terhapus.
        $this->assertDatabaseHas('import_batches', ['id' => $batchLain->id]);
        $this->assertDatabaseHas('log_aktivitas', ['id' => $logLain->id]);
        $this->assertTrue(Storage::disk('local')->exists('log-lms/lain.csv'));
    }

    public function test_batch_gagal_tetap_dapat_dihapus_admin(): void
    {
        Storage::fake('local');

        $admin = $this->pengguna('admin', 'admin@hapus.local');
        $batch = $this->batch($admin, [
            'nama_file' => 'log-rusak.csv',
            'path' => null,
            'jumlah_berhasil' => 0,
            'jumlah_gagal' => 2,
            'status' => ImportBatch::STATUS_GAGAL,
        ]);

        $response = $this->actingAs($admin)
            ->delete("/admin/log-import/{$batch->id}");

        $response->assertRedirect(route('admin.logs.index'));
        $response->assertSessionHas('success');
        $this->assertDatabaseMissing('import_batches', ['id' => $batch->id]);
    }

    public function test_batch_yang_masih_diproses_tidak_dapat_dihapus(): void
    {
        Storage::fake('local');

        $admin = $this->pengguna('admin', 'admin@hapus.local');
        $batch = $this->batch($admin, [
            'status' => ImportBatch::STATUS_DIPROSES,
            'finished_at' => null,
        ]);
        $this->log($batch);

        $response = $this->actingAs($admin)
            ->delete("/admin/log-import/{$batch->id}");

        $response->assertSessionHas('error');
        $this->assertDatabaseHas('import_batches', ['id' => $batch->id]);
        $this->assertDatabaseHas('log_aktivitas', ['import_batch_id' => $batch->id]);
    }

    public function test_non_admin_tidak_dapat_menghapus_batch(): void
    {
        $admin = $this->pengguna('admin', 'admin@hapus.local');
        $batch = $this->batch($admin);

        $this->delete("/admin/log-import/{$batch->id}")
            ->assertRedirect('/login');

        $dosen = $this->pengguna('dosen', 'dosen@hapus.local');
        $this->actingAs($dosen)
            ->delete("/admin/log-import/{$batch->id}")
            ->assertForbidden();

        $kaprodi = $this->pengguna('kaprodi', 'kaprodi@hapus.local');
        $this->actingAs($kaprodi)
            ->delete("/admin/log-import/{$batch->id}")
            ->assertForbidden();

        $this->assertDatabaseHas('import_batches', ['id' => $batch->id]);
    }

    public function test_tombol_hapus_tampil_di_riwayat_dan_upload_log(): void
    {
        $admin = $this->pengguna('admin', 'admin@hapus.local');
        $batch = $this->batch($admin);
        $batchProses = $this->batch($admin, [
            'nama_file' => 'masih-diproses.csv',
            'status' => ImportBatch::STATUS_DIPROSES,
            'finished_at' => null,
        ]);

        $aksi = route('admin.logs.destroy', $batch);
        $methodDelete = 'name="_method" value="DELETE"';

        $this->actingAs($admin)
            ->get('/admin/log-import')
            ->assertOk()
            ->assertSee($aksi, escape: false)
            ->assertSee($methodDelete, escape: false)
            ->assertSee('Hapus log ini beserta seluruh baris aktivitas dan file arsipnya?', escape: false)
            ->assertSee('Diproses');

        $this->assertStringNotContainsString(
            route('admin.logs.destroy', $batchProses),
            $this->actingAs($admin)->get('/admin/dashboard')->getContent()
        );

        $this->actingAs($admin)
            ->get('/admin/dashboard')
            ->assertOk()
            ->assertSee($aksi, escape: false)
            ->assertSee($methodDelete, escape: false)
            ->assertSee('Hapus log ini beserta seluruh baris aktivitas dan file arsipnya?', escape: false);
    }
}
