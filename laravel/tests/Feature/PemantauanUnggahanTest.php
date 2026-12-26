<?php

namespace Tests\Feature;

use App\Models\Fakultas;
use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\MataKuliah;
use App\Models\Prodi;
use App\Models\User;
use App\Services\PemantauanUnggahan;
use Carbon\CarbonImmutable;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class PemantauanUnggahanTest extends TestCase
{
    use RefreshDatabase;

    private User $kaprodi;

    private User $dosen;

    private Kelas $kelas;

    private ImportBatch $batch;

    protected function setUp(): void
    {
        parent::setUp();

        $fakultas = Fakultas::create(['kode' => 'FIK', 'nama' => 'Ilmu Komputer']);
        $prodi = Prodi::create([
            'kode' => 'TI',
            'nama' => 'Teknik Informatika',
            'fakultas_id' => $fakultas->id,
        ]);

        $admin = User::create([
            'nama' => 'Admin',
            'email' => 'admin-pemantauan@test.local',
            'password' => 'rahasia123',
            'role' => 'admin',
        ]);
        $this->kaprodi = User::create([
            'nama' => 'Kaprodi',
            'email' => 'kaprodi-pemantauan@test.local',
            'password' => 'rahasia123',
            'role' => 'kaprodi',
            'prodi_id' => $prodi->id,
        ]);
        $this->dosen = User::create([
            'nama' => 'Kevin Riady, A.Md.Kom',
            'nomor_induk' => '225364',
            'email' => 'kevin-riady@test.local',
            'password' => 'rahasia123',
            'role' => 'dosen',
            'prodi_id' => $prodi->id,
        ]);

        $mataKuliah = MataKuliah::create([
            'kode' => 'IF209',
            'nama' => 'Jaringan Komputer',
            'sks' => 3,
            'prodi_id' => $prodi->id,
        ]);
        $this->kelas = Kelas::create([
            'kode' => '2C',
            'nama' => 'Kelas C Pagi',
            'mata_kuliah_id' => $mataKuliah->id,
            'prodi_id' => $prodi->id,
            'tahun_akademik' => '2025/2026',
            'semester' => 2,
            'asal_kelas' => 'C',
            'jenis_kelas' => 'Pagi',
        ]);
        $this->kelas->dosen()->attach($this->dosen->id, ['peran' => 'pengampu']);

        $this->batch = ImportBatch::create([
            'admin_id' => $admin->id,
            'nama_file' => 'log-if209.csv',
            'tahun_akademik' => '2025/2026',
            'semester_label' => '2',
            'status' => ImportBatch::STATUS_BERHASIL,
        ]);

        config(['services.analytics.url' => 'http://127.0.0.1:9/api']);
        Http::fake(fn () => throw new ConnectionException('layanan analytics tidak tersedia'));
    }

    private function log(string $event, string $context, string $type, string $waktu): void
    {
        LogAktivitas::create([
            'import_batch_id' => $this->batch->id,
            'occurred_at' => $waktu,
            'periode' => substr($waktu, 0, 7),
            'actor_name' => $this->dosen->nama,
            'actor_identifier' => $this->dosen->nomor_induk,
            'actor_role' => LogAktivitas::PERAN_DOSEN,
            'actor_user_id' => $this->dosen->id,
            'context_type' => $type,
            'context_name' => $context,
            'component' => 'System',
            'event_name' => $event,
            'description' => $event,
            'kode_mata_kuliah' => 'IF209',
            'nama_mata_kuliah' => 'Jaringan Komputer',
            'sidik_jari' => uniqid('pemantauan', true),
        ]);
    }

    public function test_tab_pilot_menilai_tugas_materi_dan_mengecualikan_kelas_malam(): void
    {
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Praktikum 1 Kelas IF 2C Pagi', 'Assignment', '2026-01-23 23:59:59');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Tugas Minggu 2 Kelas IF 2C Pagi', 'Assignment', '2026-01-31 00:00:00');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Tugas Minggu 1 Kelas IF 2C Pagi', 'Assignment', '2026-01-31 00:00:00');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Praktikum 1 Kelas IF 2C Malam (copy)', 'Assignment', '2026-01-20 09:00:00');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulkan ATS Pratikum - IF 2C Pagi', 'Assignment', '2026-05-11 08:50:00');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Materi 1 Kelas IF 2C Pagi', 'File', '2026-01-22 12:00:00');
        $this->log('Course module updated', 'Soal ATS Praktikum', 'File', '2026-05-11 09:16:00');

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF209&jumat_pertama=2026-01-30')
            ->assertOk()
            ->assertSee('Pemantauan Unggahan')
            ->assertSee('IF209 - Jaringan Komputer')
            ->assertSee('Ringkasan unggahan per minggu')
            ->assertSee('Minggu 1')
            ->assertSee('29/01')
            ->assertSee('30/01')
            ->assertSee('Pengumpulan Praktikum 1 Kelas IF 2C Pagi')
            ->assertSee('23 Jan 2026')
            ->assertSee('Tepat waktu')
            ->assertSee('Terlambat')
            ->assertSee('Minggu tujuan tidak tercantum')
            ->assertSee('Materi 1 Kelas IF 2C Pagi')
            ->assertSee('1 log perubahan file')
            ->assertDontSee('Pengumpulan Praktikum 1 Kelas IF 2C Malam (copy)');

        $data = app(PemantauanUnggahan::class)->untukPilot(null, [], 'IF209');
        $this->assertSame(1, $data['jumlahLogSalinanDikecualikan']);
        $this->assertSame(
            0,
            collect($data['pengampuTerdeteksi'])
                ->where('dosen', $this->dosen->nama)
                ->where('kelas', 'Kelas C Malam')
                ->count(),
        );
    }

    public function test_pemantauan_tidak_menampilkan_data_sebelum_mata_kuliah_dipilih(): void
    {
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Tugas rahasia IF209 Kelas IF 2C Pagi', 'Assignment', '2026-03-13 12:00:00');

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan')
            ->assertOk()
            ->assertSee('Pilih mata kuliah terlebih dahulu')
            ->assertDontSee('Dosen terdeteksi membuat tugas untuk kelas')
            ->assertDontSee('Jadwal pertemuan tiap kelas')
            ->assertDontSee('Tugas rahasia IF209 Kelas IF 2C Pagi');

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF209')
            ->assertOk()
            ->assertSee('Tugas rahasia IF209 Kelas IF 2C Pagi');
    }

    public function test_default_anchor_ditandai_perkiraan_dan_tanggal_non_jumat_ditolak(): void
    {
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Praktikum 1 Kelas IF 2C Pagi', 'Assignment', '2026-01-23 12:00:00');

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF209')
            ->assertOk()
            ->assertSee('Jadwal pertemuan tiap kelas')
            ->assertSee('Tanggal awal masih perkiraan sistem: 2026-01-30')
            ->assertSee('Perkiraan: Tepat waktu');

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF209&jumat_pertama=2026-01-29')
            ->assertOk()
            ->assertSee('Tanggal pertemuan pertama harus hari Jumat.')
            ->assertSee('Periksa tanggal pertemuan');
    }

    public function test_pengampu_dan_kelas_dideteksi_dari_log_semua_dosen_dan_mata_kuliah(): void
    {
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Praktikum 1 Kelas IF 2C Pagi', 'Assignment', '2026-03-13 12:00:00');

        MataKuliah::create([
            'kode' => 'IF207',
            'nama' => 'Proyek Pembuatan Prototipe',
            'sks' => 3,
            'prodi_id' => $this->dosen->prodi_id,
        ]);

        $dosenLain = User::create([
            'nama' => 'Dosen Mata Kuliah Lain',
            'nomor_induk' => '225999',
            'email' => 'dosen-lain-pemantauan@test.local',
            'password' => 'rahasia123',
            'role' => 'dosen',
            'prodi_id' => $this->dosen->prodi_id,
        ]);
        foreach ([
            ['Pengumpulan Praktikum 1 Kelas IF 2A Malam', '2026-03-14 08:00:00'],
            ['Pengumpulan Tugas Minggu 2 Kelas 2A Malam', '2026-03-20 08:00:00'],
        ] as [$context, $waktu]) {
            LogAktivitas::create([
                'import_batch_id' => $this->batch->id,
                'occurred_at' => $waktu,
                'periode' => substr($waktu, 0, 7),
                'actor_name' => $dosenLain->nama,
                'actor_identifier' => $dosenLain->nomor_induk,
                'actor_role' => LogAktivitas::PERAN_DOSEN,
                'actor_user_id' => $dosenLain->id,
                'context_type' => LogAktivitas::KONTEKS_TUGAS,
                'context_name' => $context,
                'component' => 'System',
                'event_name' => LogAktivitas::EVENT_TUGAS_DIBUAT,
                'description' => LogAktivitas::EVENT_TUGAS_DIBUAT,
                'kode_mata_kuliah' => 'IF207',
                'nama_mata_kuliah' => 'Proyek Pembuatan Prototipe',
                'sidik_jari' => uniqid('pengampu-log', true),
            ]);
        }

        $data = app(PemantauanUnggahan::class)->untukPilot(null, [], 'IF207');
        $barisPengampu = collect($data['pengampuTerdeteksi'])
            ->firstWhere('dosen', 'Dosen Mata Kuliah Lain');

        $this->assertNotNull($barisPengampu);
        $this->assertSame('IF207', $barisPengampu['kodeMataKuliah']);
        $this->assertCount(1, $data['pengampuTerdeteksi']);
        $this->assertSame('Kelas A Malam', $barisPengampu['kelas']);
        $this->assertSame(2, $barisPengampu['jumlahLog']);

        $matriks = collect($data['matriksPengampu'])
            ->firstWhere('dosenId', $dosenLain->id);
        $this->assertNull($matriks['tanggalPertemuan']);
        $this->assertSame('jadwal_belum_tersedia', $matriks['mingguan'][0]['tugas']['status']);

        $matriksDenganJadwal = app(PemantauanUnggahan::class)->untukPilot(
            null,
            [$matriks['jadwalKey'] => '2026-03-10'],
            'IF207',
        );
        $matriksDenganJadwal = collect($matriksDenganJadwal['matriksPengampu'])
            ->firstWhere('dosenId', $dosenLain->id);
        $this->assertSame('2026-03-10', $matriksDenganJadwal['mingguan'][0]['targetSampai']->toDateString());
        $this->assertSame('2026-03-09', $matriksDenganJadwal['mingguan'][0]['targetMulai']->toDateString());

        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF207')
            ->assertOk()
            ->assertSee('Dosen terdeteksi membuat tugas untuk kelas')
            ->assertSee('Dosen Mata Kuliah Lain')
            ->assertSee('IF207 - Proyek Pembuatan Prototipe')
            ->assertSee('Kelas A Malam');

        $query = http_build_query([
            'tab' => 'pemantauan-unggahan',
            'pemantauan_mata_kuliah' => 'IF207',
            'tanggal_pertemuan' => [$matriks['jadwalKey'] => '2026-03-10'],
        ]);
        $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?'.$query)
            ->assertOk()
            ->assertSee('value="2026-03-10"', false)
            ->assertSee('09/03')
            ->assertSee('10/03');
    }

    public function test_matriks_menggunakan_rentang_satu_hari_sebelum_sampai_jumat(): void
    {
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Praktikum 1 Kelas IF 2C Pagi', 'Assignment', '2026-03-13 23:59:59');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Pengumpulan Tugas Minggu 1 Kelas IF 2C Pagi', 'Assignment', '2026-03-14 00:00:00');
        $this->log(LogAktivitas::EVENT_TUGAS_DIBUAT, 'Materi 1 Kelas IF 2C Pagi', 'File', '2026-03-13 10:00:00');

        CarbonImmutable::setTestNow('2026-03-17 00:00:00');
        $response = $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=pemantauan-unggahan&pemantauan_mata_kuliah=IF209&jumat_pertama=2026-03-13');
        CarbonImmutable::setTestNow();

        $response->assertOk()
            ->assertSee('12/03')
            ->assertSee('13/03')
            ->assertSee('Pengumpulan Tugas Minggu 1 Kelas IF 2C Pagi')
            ->assertSee('Materi 1 Kelas IF 2C Pagi')
            ->assertSee('Tepat waktu')
            ->assertSee('Terlambat')
            ->assertSee('Belum ada log unggahan materi');
    }
}
