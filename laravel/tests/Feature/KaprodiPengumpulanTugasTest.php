<?php

namespace Tests\Feature;

use App\Models\Enrollment;
use App\Models\Fakultas;
use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\MataKuliah;
use App\Models\Prodi;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\Request as ClientRequest;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

/**
 * Uji sub-tab "Pengumpulan Tugas" di dalam menu Mahasiswa dashboard Kaprodi.
 *
 * Kaprodi dapat memantau matriks pengumpulan tugas mahasiswa (tepat waktu,
 * terlambat, tidak mengumpulkan) dengan sumber data yang sama dengan Dosen,
 * tetapi sepenuhnya read-only: tanpa form tulis, tanpa pratinjau pengiriman
 * pesan, dan tanpa mengubah tindak lanjut.
 */
class KaprodiPengumpulanTugasTest extends TestCase
{
    use RefreshDatabase;

    private Prodi $prodi;

    private int $batchId;

    private Kelas $kelasIf209;

    private Kelas $kelasIf207;

    protected function setUp(): void
    {
        parent::setUp();

        $fakultas = Fakultas::create(['kode' => 'FIK', 'nama' => 'Ilmu Komputer']);
        $this->prodi = Prodi::create([
            'kode' => 'TI',
            'nama' => 'Teknik Informatika',
            'fakultas_id' => $fakultas->id,
        ]);

        $admin = User::create([
            'nama' => 'Admin',
            'email' => 'admin-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'admin',
        ]);
        $this->batchId = ImportBatch::create([
            'admin_id' => $admin->id,
            'nama_file' => 'log-lms.csv',
            'status' => ImportBatch::STATUS_BERHASIL,
        ])->id;

        $this->fakeAnalitikNetral();

        $mkIf209 = MataKuliah::create([
            'kode' => 'IF209',
            'nama' => 'Jaringan Komputer',
            'sks' => 3,
            'prodi_id' => $this->prodi->id,
        ]);
        $mkIf207 = MataKuliah::create([
            'kode' => 'IF207',
            'nama' => 'Proyek Prototipe',
            'sks' => 3,
            'prodi_id' => $this->prodi->id,
        ]);

        $this->kelasIf209 = Kelas::create([
            'kode' => 'A Pagi',
            'nama' => 'Kelas A Pagi',
            'mata_kuliah_id' => $mkIf209->id,
            'prodi_id' => $this->prodi->id,
            'tahun_akademik' => '2025/2026',
            'semester' => 2,
            'asal_kelas' => 'A',
            'jenis_kelas' => 'Pagi',
        ]);
        $this->kelasIf207 = Kelas::create([
            'kode' => 'B Malam',
            'nama' => 'Kelas B Malam',
            'mata_kuliah_id' => $mkIf207->id,
            'prodi_id' => $this->prodi->id,
            'tahun_akademik' => '2025/2026',
            'semester' => 2,
            'asal_kelas' => 'B',
            'jenis_kelas' => 'Malam',
        ]);

        $this->mhs($this->kelasIf209, '3312501001', 'Ririn Anisa');
        $this->mhs($this->kelasIf209, '3312501002', 'Andi Pratama');
        $this->mhs($this->kelasIf209, '3312501003', 'Bunga Lestari');
        $this->mhs($this->kelasIf207, '3312501004', 'Dedi Kurniawan');

        // Tugas IF209 dibuat 2 Mar 2026 (tenggat 9 Mar 2026).
        $tugasIf209 = 'Pengumpulan Praktikum 7 IF209 Kelas A Pagi';
        $this->tugasDibuat($tugasIf209, 'IF209', '2026-03-02 08:00:00');
        $this->kumpulkan($tugasIf209, 'IF209', '3312501001', '2026-03-05 10:00:00'); // tepat waktu
        $this->kumpulkan($tugasIf209, 'IF209', '3312501002', '2026-03-11 10:00:00'); // terlambat
        // Bunga tidak mengumpulkan.

        // Tugas IF207 dibuat 3 Mar 2026 (tenggat 10 Mar 2026).
        $tugasIf207 = 'Pengumpulan Praktikum 8 IF207 Kelas B Malam';
        $this->tugasDibuat($tugasIf207, 'IF207', '2026-03-03 08:00:00');
        $this->kumpulkan($tugasIf207, 'IF207', '3312501004', '2026-03-04 09:00:00'); // tepat waktu
    }

    private function kaprodi(): User
    {
        return User::create([
            'nama' => 'Kaprodi Uji',
            'email' => 'kaprodi-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'kaprodi',
            'prodi_id' => $this->prodi->id,
        ]);
    }

    private function dosen(): User
    {
        return User::create([
            'nama' => 'Dosen Pengampu',
            'email' => 'dosen-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'dosen',
            'prodi_id' => $this->prodi->id,
        ]);
    }

    private function mhs(Kelas $kelas, string $nim, string $nama): void
    {
        Enrollment::create([
            'kelas_id' => $kelas->id,
            'nim' => $nim,
            'nama' => $nama,
        ]);
    }

    private function tugasDibuat(string $nama, string $kodeMk, string $tanggal): void
    {
        LogAktivitas::create([
            'import_batch_id' => $this->batchId,
            'occurred_at' => $tanggal,
            'actor_name' => 'Dosen',
            'event_name' => LogAktivitas::EVENT_TUGAS_DIBUAT,
            'context_type' => LogAktivitas::KONTEKS_TUGAS,
            'context_name' => $nama,
            'kode_mata_kuliah' => $kodeMk,
            'periode' => substr($tanggal, 0, 7),
            'sidik_jari' => uniqid('sj', true),
        ]);
    }

    private function kumpulkan(string $namaTugas, string $kodeMk, string $nim, string $tanggal): void
    {
        LogAktivitas::create([
            'import_batch_id' => $this->batchId,
            'occurred_at' => $tanggal,
            'actor_name' => 'Mahasiswa ' . $nim,
            'actor_identifier' => $nim,
            'actor_role' => LogAktivitas::PERAN_MAHASISWA,
            'event_name' => LogAktivitas::EVENT_TUGAS_DIKUMPULKAN,
            'context_type' => LogAktivitas::KONTEKS_TUGAS,
            'context_name' => $namaTugas,
            'kode_mata_kuliah' => $kodeMk,
            'periode' => substr($tanggal, 0, 7),
            'sidik_jari' => uniqid('sj', true),
        ]);
    }

    private function fakeAnalitikNetral(): void
    {
        Http::fake(function (ClientRequest $request) {
            $data = $request->data();
            $results = [];

            foreach ($data['students'] ?? [] as $siswa) {
                $results[] = [
                    'nim' => $siswa['nim'],
                    'kelas_id' => $siswa['kelas_id'],
                    'engagement_rate' => 0.80,
                    'engagement_score' => 80.0,
                    'komponen' => ['aktifitas' => 0.80],
                    'cluster' => 0,
                    'cluster_label' => 'Aktif',
                    'risk_score' => 0.10,
                    'risk_level' => 'low',
                    'confidence' => 0.9,
                ];
            }

            return Http::response([
                'batch_id' => $data['batch_id'] ?? 1,
                'period' => $data['period'] ?? '2026-02..2026-07',
                'results' => $results,
                'clusters' => [],
                'meta' => [
                    'api_version' => '3.1',
                    'algorithm' => 'kmeans',
                    'jumlah_mahasiswa' => count($results),
                    'silhouette_score' => 0.5,
                    'fallback_used' => false,
                    'warning' => null,
                    'kalibrasi' => [],
                ],
            ], 200);
        });
    }

    /** Potongan HTML di dalam tab Mahasiswa. */
    private function segmenMahasiswa(string $html): string
    {
        $awal = strpos($html, 'id="content-mahasiswa"');
        $akhir = strpos($html, 'id="content-dosen"');
        $this->assertNotFalse($awal);
        $this->assertNotFalse($akhir);

        return substr($html, $awal, $akhir - $awal);
    }

    public function test_kaprodi_melihat_matriks_pengumpulan_tugas_dari_menu_mahasiswa(): void
    {
        $kaprodi = $this->kaprodi();

        $respons = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas');

        $respons->assertOk();
        $respons->assertSee('Pengumpulan Tugas Mahasiswa');
        $respons->assertSee('Daftar Mahasiswa');
        $respons->assertSee('Pengumpulan Tugas');
        $respons->assertSee('Tepat waktu');
        $respons->assertSee('Terlambat');
        $respons->assertSee('Tidak mengumpulkan');
        $respons->assertSee('Ririn Anisa');
        $respons->assertSee('Bunga Lestari');
        $respons->assertSee('Dedi Kurniawan');
        $respons->assertSee('data-filter-kelas', false);
        $respons->assertSee('data-field="jenis"', false);
        $respons->assertSee('data-mk="IF207"', false);
        $respons->assertSee('data-jenis="Malam"', false);

        $rekap = $respons->viewData('rekapTugasKaprodi');
        $this->assertIsArray($rekap);
        $this->assertFalse($rekap['kosong']);
        // Tiap mahasiswa hanya dinilai untuk tugas kelasnya sendiri; tugas
        // kelas lain tidak dihitung "tidak mengumpulkan".
        $this->assertSame(2, $rekap['ringkasan']['tugas']);
        $this->assertSame(2, $rekap['ringkasan']['tepat']);
        $this->assertSame(1, $rekap['ringkasan']['terlambat']);
        $this->assertSame(1, $rekap['ringkasan']['tidak']);
        $this->assertSame(4, $rekap['ringkasan']['sel']);
        $this->assertCount(4, $rekap['baris']);

        // Diurutkan dari yang paling banyak menunggak.
        $this->assertSame('Bunga Lestari', $rekap['baris'][0]['nama']);
        $this->assertSame(1, $rekap['baris'][0]['tidak']);

        $perNim = collect($rekap['baris'])->keyBy('nim');
        $this->assertSame(1, $perNim['3312501001']['tepat']);
        $this->assertSame(0, $perNim['3312501001']['tidak']);
        $this->assertSame(1, $perNim['3312501002']['terlambat']);
        $this->assertSame(0, $perNim['3312501002']['tidak']);
        $this->assertSame(1, $perNim['3312501003']['tidak']);
        $this->assertSame(1, $perNim['3312501004']['tepat']);
        $this->assertSame(0, $perNim['3312501004']['tidak']);

        // Kolom minggu tugas kelas lain berstatus "tidak ada tugas" (abu-abu)
        // untuk mahasiswa yang tidak mengikuti kelas tersebut.
        $mingguIf207 = collect($rekap['minggu'])->firstWhere('label', 'Minggu 8')['minggu'];
        $mingguIf209 = collect($rekap['minggu'])->firstWhere('label', 'Minggu 7')['minggu'];
        $this->assertSame('tidak_ada_tugas', $perNim['3312501001']['sel'][$mingguIf207]['status']);
        $this->assertSame('tepat', $perNim['3312501001']['sel'][$mingguIf209]['status']);
        $this->assertSame('tidak_ada_tugas', $perNim['3312501004']['sel'][$mingguIf209]['status']);
        $this->assertSame('tepat', $perNim['3312501004']['sel'][$mingguIf207]['status']);
    }

    public function test_filter_mata_kuliah_jenis_kelas_dan_pencarian(): void
    {
        $kaprodi = $this->kaprodi();

        $perMk = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&mata_kuliah=IF207');
        $perMk->assertOk();
        $rekapMk = $perMk->viewData('rekapTugasKaprodi');
        $this->assertSame(1, $rekapMk['ringkasan']['tugas']);
        $this->assertSame(['3312501004'], array_column($rekapMk['baris'], 'nim'));
        $segmenMk = $this->segmenMahasiswa($perMk->getContent());
        $this->assertStringContainsString('Dedi Kurniawan', $segmenMk);
        $this->assertStringNotContainsString('Bunga Lestari', $segmenMk);

        $perJenis = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&jenis=Malam');
        $rekapJenis = $perJenis->viewData('rekapTugasKaprodi');
        $this->assertSame(['3312501004'], array_column($rekapJenis['baris'], 'nim'));

        $perKelas = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&kelas_id=' . $this->kelasIf209->id);
        $rekapKelas = $perKelas->viewData('rekapTugasKaprodi');
        $this->assertCount(3, $rekapKelas['baris']);
        $this->assertSame(1, $rekapKelas['ringkasan']['tugas']);

        $cari = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&q=Ririn');
        $rekapCari = $cari->viewData('rekapTugasKaprodi');
        $this->assertSame(['3312501001'], array_column($rekapCari['baris'], 'nim'));
        $segmenCari = $this->segmenMahasiswa($cari->getContent());
        $this->assertStringContainsString('Ririn Anisa', $segmenCari);
        $this->assertStringNotContainsString('Dedi Kurniawan', $segmenCari);

        $kosong = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&q=TidakAdaOrang');
        $kosong->assertOk();
        $kosong->assertSee('Belum ada data pengumpulan tugas untuk pilihan ini.');
        $this->assertTrue($kosong->viewData('rekapTugasKaprodi')['kosong']);
    }

    public function test_tampilan_pengumpulan_tugas_kaprodi_sepenuhnya_read_only(): void
    {
        $kaprodi = $this->kaprodi();
        $jumlahLog = DB::table('log_aktivitas')->count();

        $respons = $this->actingAs($kaprodi)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas&q=Ririn');
        $respons->assertOk();

        $segmen = strtolower($this->segmenMahasiswa($respons->getContent()));

        // Tidak ada form tulis/CSRF dan tidak ada pratinjau pesan pengingat
        // milik Dosen.
        $this->assertStringNotContainsString('_token', $segmen);
        $this->assertStringNotContainsString('method="post"', $segmen);
        $this->assertStringNotContainsString('contoh pesan yang bisa dikirim', $segmen);
        $this->assertStringNotContainsString('/dosen/ews/tindak-lanjut', $segmen);
        $this->assertStringNotContainsString('simpan tindak lanjut', $segmen);

        // Yang ada hanya form filter GET dan keterangan mode pantau.
        $respons->assertSee('Mode pantau (hanya baca)');
        $respons->assertSee('Pengumpulan Tugas Mahasiswa');
        $respons->assertSee('name="bagian" value="tugas"', false);
        $respons->assertSee('name="tab" value="mahasiswa"', false);

        // Tidak ada perubahan data apa pun.
        $this->assertSame($jumlahLog, DB::table('log_aktivitas')->count());
    }

    public function test_default_menu_mahasiswa_tetap_menampilkan_daftar_mahasiswa(): void
    {
        $kaprodi = $this->kaprodi();

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa');

        $respons->assertOk();
        $respons->assertSee('Mahasiswa Program Studi');
        $respons->assertDontSee('Pengumpulan Tugas Mahasiswa');
        $this->assertNull($respons->viewData('rekapTugasKaprodi'));
        // Sub-tab tetap tersedia sebagai tautan.
        $respons->assertSee('Pengumpulan Tugas');
        $respons->assertSee('bagian=tugas', false);
    }

    public function test_hanya_kaprodi_yang_bisa_mengakses(): void
    {
        $this->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas')
            ->assertRedirect('/login');

        $this->actingAs($this->dosen())
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas')
            ->assertForbidden();

        $admin = User::create([
            'nama' => 'Admin Dua',
            'email' => 'admin-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'admin',
        ]);
        $this->actingAs($admin)
            ->get('/kaprodi/dashboard?tab=mahasiswa&bagian=tugas')
            ->assertForbidden();
    }
}
