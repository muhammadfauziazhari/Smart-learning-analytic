<?php

namespace Tests\Feature;

use App\Models\Enrollment;
use App\Models\EwsThreshold;
use App\Models\Fakultas;
use App\Models\ImportBatch;
use App\Models\Kelas;
use App\Models\LogAktivitas;
use App\Models\MataKuliah;
use App\Models\Prodi;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\Request as ClientRequest;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

/**
 * Uji tab "Mahasiswa" dashboard Kaprodi (FR-21 / FRK-15).
 *
 * Fokusnya: mahasiswa dihitung unik per NIM, filter/pencarian/status EWS
 * bekerja, detail bersifat read-only, tindak lanjut dosen hanya dipantau,
 * ambang Kaprodi yang dipakai, dan ekspor CSV mengikuti filter.
 */
class KaprodiMahasiswaTest extends TestCase
{
    use RefreshDatabase;

    private Prodi $prodi;

    private Prodi $prodiLain;

    private int $batchId;

    protected function setUp(): void
    {
        parent::setUp();

        $fakultas = Fakultas::create(['kode' => 'FIK', 'nama' => 'Ilmu Komputer']);
        $this->prodi = Prodi::create([
            'kode' => 'TI', 'nama' => 'Teknik Informatika', 'fakultas_id' => $fakultas->id,
        ]);
        $this->prodiLain = Prodi::create([
            'kode' => 'SI', 'nama' => 'Sistem Informasi', 'fakultas_id' => $fakultas->id,
        ]);

        $admin = User::create([
            'nama' => 'Admin', 'email' => 'admin-' . uniqid() . '@test.local',
            'password' => 'rahasia123', 'role' => 'admin',
        ]);
        $this->batchId = ImportBatch::create([
            'admin_id' => $admin->id,
            'nama_file' => 'log-lms.csv',
            'status' => ImportBatch::STATUS_BERHASIL,
        ])->id;
    }

    private function kaprodi(?string $prodiId = null): User
    {
        return User::create([
            'nama' => 'Kaprodi Uji',
            'email' => 'kaprodi-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'kaprodi',
            'prodi_id' => $prodiId ?? $this->prodi->id,
        ]);
    }

    private function dosen(string $nama = 'Dosen Pengampu'): User
    {
        return User::create([
            'nama' => $nama,
            'email' => 'dosen-' . uniqid() . '@test.local',
            'password' => 'rahasia123',
            'role' => 'dosen',
            'prodi_id' => $this->prodi->id,
        ]);
    }

    /**
     * Buat kelas beserta enrollment dan log aktivitas untuk tiap mahasiswa.
     *
     * @param  array<string, string>  $mahasiswa  nim => nama
     */
    private function buatKelas(
        Prodi $prodi,
        string $kodeMk,
        string $namaMk,
        string $kodeKelas,
        array $mahasiswa,
        int $semester = 2,
    ): Kelas {
        $mk = MataKuliah::firstOrCreate(
            ['kode' => $kodeMk, 'prodi_id' => $prodi->id],
            ['nama' => $namaMk, 'sks' => 3],
        );

        $kelas = Kelas::create([
            'kode' => $kodeKelas,
            'nama' => 'Kelas ' . $kodeKelas,
            'mata_kuliah_id' => $mk->id,
            'prodi_id' => $prodi->id,
            'tahun_akademik' => '2025/2026',
            'semester' => $semester,
        ]);

        // Semester genap 2025/2026: Februari-Juli 2026; ganjil: Agustus 2025-Januari 2026.
        $periode = $semester === 2 ? '2026-03' : '2025-09';
        $tanggal = $semester === 2 ? '2026-03-10 09:00:00' : '2025-09-10 09:00:00';

        foreach ($mahasiswa as $nim => $nama) {
            Enrollment::create([
                'kelas_id' => $kelas->id,
                'nim' => (string) $nim,
                'nama' => $nama,
            ]);

            LogAktivitas::create([
                'import_batch_id' => $this->batchId,
                'occurred_at' => $tanggal,
                'periode' => $periode,
                'actor_name' => $nama . ' ' . $nim,
                'actor_identifier' => (string) $nim,
                'actor_role' => LogAktivitas::PERAN_MAHASISWA,
                'event_name' => 'Course viewed',
                'kode_mata_kuliah' => $kodeMk,
                'sidik_jari' => uniqid('sj', true),
            ]);
        }

        return $kelas;
    }

    /**
     * Fake layanan analytics berdasarkan kelas_id + NIM.
     *
     * @param  array<string, array{engagement: float, risk: float, klaster?: string, komponen?: array<string, float>}>  $profil
     */
    private function fakeAnalitik(array $profil): void
    {
        Http::fake(function (ClientRequest $request) use ($profil) {
            $data = $request->data();
            $results = [];

            foreach ($data['students'] ?? [] as $siswa) {
                $p = $profil[$siswa['kelas_id'] . '|' . $siswa['nim']]
                    ?? $profil[$siswa['nim']]
                    ?? ['engagement' => 0.75, 'risk' => 0.10, 'klaster' => 'Aktif'];

                $results[] = [
                    'nim' => $siswa['nim'],
                    'kelas_id' => $siswa['kelas_id'],
                    'engagement_rate' => $p['engagement'],
                    'engagement_score' => $p['engagement'] * 100,
                    'komponen' => $p['komponen'] ?? ['aktifitas' => $p['engagement']],
                    'cluster' => 0,
                    'cluster_label' => $p['klaster'] ?? 'Aktif',
                    'risk_score' => $p['risk'],
                    'risk_level' => $p['risk'] >= 0.65 ? 'high' : ($p['risk'] >= 0.40 ? 'medium' : 'low'),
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

    public function test_mahasiswa_unik_dihitung_sekali_dan_ringkasan_sesuai(): void
    {
        $kaprodi = $this->kaprodi();

        $kelasIf209 = $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501008' => 'Yohana Abigail',
        ], 2);
        $kelasIf207 = $this->buatKelas($this->prodi, 'IF207', 'Proyek Prototipe', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501014' => 'Budi Santoso',
        ], 2);

        $this->fakeAnalitik([
            $kelasIf209->id . '|3312501013' => ['engagement' => 0.40, 'risk' => 0.72, 'klaster' => 'Berisiko', 'komponen' => ['tugas' => 0.30, 'aktifitas' => 0.40]],
            $kelasIf209->id . '|3312501008' => ['engagement' => 0.80, 'risk' => 0.20, 'klaster' => 'Aktif'],
            $kelasIf207->id . '|3312501013' => ['engagement' => 0.50, 'risk' => 0.30, 'klaster' => 'Sedang'],
            $kelasIf207->id . '|3312501014' => ['engagement' => 0.60, 'risk' => 0.50, 'klaster' => 'Perhatian', 'komponen' => ['aktifitas' => 0.60]],
        ]);

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa');

        $respons->assertOk();
        $respons->assertSee('Mahasiswa Program Studi');
        $respons->assertSee('Halaman pemantauan (hanya baca)');
        $respons->assertSee('Total mahasiswa unik');
        $respons->assertSee('Ririn Anisa');
        $respons->assertSee('Yohana Abigail');
        $respons->assertSee('Budi Santoso');
        $respons->assertSee('data-filter-kelas', false);
        $respons->assertSee('data-field="kelas"', false);

        $data = $respons->viewData('mahasiswaKaprodi');
        $this->assertSame(3, $data['ringkasan']['total']);
        $this->assertSame(1, $data['ringkasan']['high']);
        $this->assertSame(1, $data['ringkasan']['medium']);
        $this->assertSame(1, $data['ringkasan']['low']);
        $this->assertSame(0, $data['ringkasan']['belum']);
        $this->assertCount(3, $data['baris']);

        // Urut risiko tertinggi lebih dulu.
        $this->assertSame(['Ririn Anisa', 'Budi Santoso', 'Yohana Abigail'], array_column($data['baris'], 'nama'));

        $ririn = $data['baris'][0];
        $this->assertSame(2, $ririn['jumlah_kelas']);
        $this->assertSame('high', $ririn['ews']['kode']);
        $this->assertEqualsWithDelta(0.72, $ririn['risk'], 0.0001);
        // Rata-rata engagement lintas kelas: (0.40 + 0.50) / 2.
        $this->assertEqualsWithDelta(0.45, $ririn['engagement'], 0.0001);
        $this->assertSame(1, $ririn['hari']);
        $this->assertSame(2, $ririn['event']);
        $this->assertStringContainsString('ambang At-Risk', implode(' ', $ririn['alasan']));
    }

    public function test_filter_pencarian_status_semester_mk_dan_kelas(): void
    {
        $kaprodi = $this->kaprodi();

        $kelasIf209 = $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501008' => 'Yohana Abigail',
        ], 2);
        $kelasIf207 = $this->buatKelas($this->prodi, 'IF207', 'Proyek Prototipe', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501014' => 'Budi Santoso',
        ], 1);

        $this->fakeAnalitik([
            $kelasIf209->id . '|3312501013' => ['engagement' => 0.40, 'risk' => 0.72],
            $kelasIf209->id . '|3312501008' => ['engagement' => 0.80, 'risk' => 0.20],
            $kelasIf207->id . '|3312501013' => ['engagement' => 0.50, 'risk' => 0.30],
            $kelasIf207->id . '|3312501014' => ['engagement' => 0.60, 'risk' => 0.50],
        ]);

        // Pencarian nama/NIM.
        $cari = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&q=ririn');
        $cari->assertOk();
        $cariData = $cari->viewData('mahasiswaKaprodi');
        $this->assertCount(1, $cariData['baris']);
        $this->assertSame('3312501013', $cariData['baris'][0]['nim']);
        $this->assertSame(1, $cariData['ringkasan']['total']);
        $this->assertSame(1, $cariData['ringkasan']['high']);

        // Filter status EWS: kartu ringkasan tetap sebaran sebelum filter status.
        $status = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&status_ews=medium');
        $status->assertOk();
        $statusData = $status->viewData('mahasiswaKaprodi');
        $this->assertCount(1, $statusData['baris']);
        $this->assertSame('Budi Santoso', $statusData['baris'][0]['nama']);
        $this->assertSame(3, $statusData['ringkasan']['total']);
        $this->assertSame(1, $statusData['ringkasan']['high']);
        $this->assertSame(1, $statusData['ringkasan']['medium']);
        $this->assertSame(1, $statusData['ringkasan']['low']);

        // Filter semester 2 hanya mengambil kelas semester genap.
        $semester = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&semester=2');
        $semester->assertOk();
        $semesterData = $semester->viewData('mahasiswaKaprodi');
        $this->assertSame(2, $semesterData['ringkasan']['total']);
        $this->assertSame(1, $semesterData['ringkasan']['high']);
        $this->assertSame(0, $semesterData['ringkasan']['medium']);
        $this->assertSame(1, $semesterData['ringkasan']['low']);
        $this->assertSame(['3312501013', '3312501008'], array_column($semesterData['baris'], 'nim'));

        // Filter mata kuliah + kelas saling mengikuti.
        $mk = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&mata_kuliah=IF207');
        $mk->assertOk();
        $mkData = $mk->viewData('mahasiswaKaprodi');
        $this->assertSame(2, $mkData['ringkasan']['total']);
        $this->assertSame(1, $mkData['ringkasan']['medium']);
        $this->assertSame(1, $mkData['ringkasan']['low']);
        $this->assertSame(['3312501014', '3312501013'], array_column($mkData['baris'], 'nim'));
        // Ririn hanya dari IF207: engagement 0.50, risiko 0.30 (bukan 0.72).
        $ririnIf207 = collect($mkData['baris'])->firstWhere('nim', '3312501013');
        $this->assertEqualsWithDelta(0.50, $ririnIf207['engagement'], 0.0001);
        $this->assertSame('low', $ririnIf207['ews']['kode']);

        $kelas = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&mata_kuliah=IF207&kelas_id=' . $kelasIf207->id);
        $kelas->assertOk();
        $this->assertSame(2, $kelas->viewData('mahasiswaKaprodi')['ringkasan']['total']);

        // Kombinasi yang tidak cocok menghasilkan daftar kosong, bukan error.
        $kosong = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&mata_kuliah=IF209&semester=1');
        $kosong->assertOk();
        $kosongData = $kosong->viewData('mahasiswaKaprodi');
        $this->assertSame(0, $kosongData['ringkasan']['total']);
        $this->assertSame([], $kosongData['baris']);
        $kosong->assertSee('Tidak ada mahasiswa yang sesuai dengan filter ini.');

        // Status tak dikenal diabaikan, tidak membuat error.
        $asing = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&status_ews=entah');
        $asing->assertOk();
        $this->assertCount(3, $asing->viewData('mahasiswaKaprodi')['baris']);
    }

    public function test_detail_mahasiswa_read_only_dan_tindak_lanjut_dosen(): void
    {
        $kaprodi = $this->kaprodi();
        $dosenA = $this->dosen('Dosen Satu');
        $dosenB = $this->dosen('Dosen Dua');

        $kelasIf209 = $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501008' => 'Yohana Abigail',
            '3312501014' => 'Budi Santoso',
        ], 2);
        $kelasIf207 = $this->buatKelas($this->prodi, 'IF207', 'Proyek Prototipe', 'A', [
            '3312501013' => 'Ririn Anisa',
        ], 2);

        $this->fakeAnalitik([
            $kelasIf209->id . '|3312501013' => ['engagement' => 0.40, 'risk' => 0.72, 'klaster' => 'Berisiko', 'komponen' => ['tugas' => 0.30]],
            $kelasIf209->id . '|3312501008' => ['engagement' => 0.80, 'risk' => 0.20, 'klaster' => 'Aktif'],
            $kelasIf209->id . '|3312501014' => ['engagement' => 0.65, 'risk' => 0.35, 'klaster' => 'Cukup'],
            $kelasIf207->id . '|3312501013' => ['engagement' => 0.50, 'risk' => 0.30, 'klaster' => 'Sedang'],
        ]);

        DB::table('ews_tindak_lanjut')->insert([
            [
                'dosen_id' => $dosenA->id,
                'nim' => '3312501013',
                'kode_mata_kuliah' => 'IF209',
                'status' => 'dihubungi',
                'catatan' => 'Sudah dihubungi via WhatsApp, janji mengumpulkan tugas.',
                'ditindaklanjuti_at' => '2026-05-12 10:30:00',
                'created_at' => now(),
                'updated_at' => now(),
            ],
            [
                'dosen_id' => $dosenB->id,
                'nim' => '3312501013',
                'kode_mata_kuliah' => 'IF207',
                'status' => 'belum',
                'catatan' => 'Menunggu jadwal bimbingan.',
                'ditindaklanjuti_at' => null,
                'created_at' => now(),
                'updated_at' => now(),
            ],
            [
                'dosen_id' => $dosenA->id,
                'nim' => '3312501008',
                'kode_mata_kuliah' => 'IF209',
                'status' => 'belum',
                'catatan' => 'Belum sempat dihubungi.',
                'ditindaklanjuti_at' => null,
                'created_at' => now(),
                'updated_at' => now(),
            ],
        ]);

        $sebelum = [
            DB::table('ews_tindak_lanjut')->count(),
            DB::table('kelas_mahasiswa')->count(),
            DB::table('users')->count(),
        ];

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&detail=3312501013');

        $respons->assertOk();
        $respons->assertSee('Engagement & Komponen', false);
        $respons->assertSee('Klaster & Risiko', false);
        $respons->assertSee('Alasan / Insight');
        $respons->assertSee('Rincian Kelas & Mata Kuliah', false);
        $respons->assertSee('Tindak Lanjut Dosen');
        $respons->assertSee('Hanya baca');
        $respons->assertSee('Dosen Satu');
        $respons->assertSee('Dosen Dua');
        $respons->assertSee('Sudah dihubungi');
        $respons->assertSee('Belum ditindaklanjuti');
        $respons->assertSee('Sudah dihubungi via WhatsApp, janji mengumpulkan tugas.');
        $respons->assertSee('Menunggu jadwal bimbingan.');
        $respons->assertSee('Tutup detail');

        // Tidak ada aksi tulis untuk tindak lanjut/akun mahasiswa di tab ini.
        $respons->assertDontSee('Simpan Tindak Lanjut');
        $respons->assertDontSee('Tambah Mahasiswa');
        $respons->assertDontSee('Reset Password');
        $respons->assertDontSee('Hapus Mahasiswa');

        // Seluruh konten tab Mahasiswa tidak memuat form tulis/CSRF; hanya
        // form filter GET yang memang disengaja.
        $konten = $respons->getContent();
        $awalTab = strpos($konten, 'id="content-mahasiswa"');
        $akhirTab = strpos($konten, 'id="content-dosen"');
        $this->assertNotFalse($awalTab);
        $this->assertNotFalse($akhirTab);
        $segmenTab = substr($konten, $awalTab, $akhirTab - $awalTab);
        $this->assertStringNotContainsString('method="POST"', $segmenTab);
        $this->assertStringNotContainsString('method="PUT"', $segmenTab);
        $this->assertStringNotContainsString('_token', $segmenTab);
        $this->assertStringNotContainsString('tindak-lanjut', $segmenTab);
        $this->assertStringContainsString('id="filterMahasiswa"', $segmenTab);

        $data = $respons->viewData('mahasiswaKaprodi');
        $this->assertNotNull($data['detail']);
        $this->assertSame('3312501013', $data['detail']['nim']);
        $this->assertCount(2, $data['detail']['kelas_list']);
        $this->assertSame('dihubungi', $data['detail']['tindak_lanjut']['status']);
        $this->assertSame(2, $data['detail']['tindak_lanjut']['jumlah']);

        // Tindak lanjut ringkas per mahasiswa.
        $baris = collect($data['baris'])->keyBy('nim');
        $this->assertSame('dihubungi', $baris['3312501013']['tindak_lanjut']['status']);
        $this->assertSame('belum', $baris['3312501008']['tindak_lanjut']['status']);
        $this->assertStringContainsString('Sudah dihubungi', $respons->getContent());
        $this->assertStringContainsString('Belum ditindaklanjuti', $respons->getContent());
        $this->assertStringContainsString('Belum ada catatan', $respons->getContent());

        // Detail tetap menghormati filter pencarian yang aktif.
        $tersaring = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa&q=Yohana&detail=3312501013');
        $tersaring->assertOk();
        $this->assertNull($tersaring->viewData('mahasiswaKaprodi')['detail']);

        // Hanya baca: jumlah baris database tidak berubah setelah membuka detail.
        $this->assertSame($sebelum, [
            DB::table('ews_tindak_lanjut')->count(),
            DB::table('kelas_mahasiswa')->count(),
            DB::table('users')->count(),
        ]);
    }

    public function test_ambang_kaprodi_dipakai_bukan_ambang_dosen(): void
    {
        $kaprodi = $this->kaprodi();

        EwsThreshold::where('role', 'kaprodi')->update([
            'perhatian' => 0.300,
            'at_risk' => 0.500,
        ]);

        $kelas = $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501008' => 'Yohana Abigail',
        ], 2);

        // Risiko 0,35: Dosen masih Aman (<0,40), Kaprodi sudah Perhatian (>=0,30).
        // Risiko 0,55: Dosen Perhatian (>=0,40), Kaprodi At-Risk (>=0,50).
        $this->fakeAnalitik([
            $kelas->id . '|3312501013' => ['engagement' => 0.55, 'risk' => 0.35],
            $kelas->id . '|3312501008' => ['engagement' => 0.45, 'risk' => 0.55],
        ]);

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa');
        $respons->assertOk();

        $data = $respons->viewData('mahasiswaKaprodi');
        $this->assertSame(2, $data['ringkasan']['total']);
        $this->assertSame(1, $data['ringkasan']['high']);
        $this->assertSame(1, $data['ringkasan']['medium']);
        $this->assertSame(0, $data['ringkasan']['low']);

        $baris = collect($data['baris'])->keyBy('nim');
        $this->assertSame('high', $baris['3312501008']['ews']['kode']);
        $this->assertSame('At-Risk', $baris['3312501008']['ews']['label']);
        $this->assertSame('medium', $baris['3312501013']['ews']['kode']);
        $this->assertSame('Perhatian', $baris['3312501013']['ews']['label']);
        $this->assertEqualsWithDelta(0.300, $data['ambang']['perhatian'], 0.0001);
        $this->assertEqualsWithDelta(0.500, $data['ambang']['at_risk'], 0.0001);
        $respons->assertSee('30,0%');
        $respons->assertSee('50,0%');
    }

    public function test_mahasiswa_belum_dianalisis_dihitung_belum_bukan_aman(): void
    {
        $kaprodi = $this->kaprodi();

        $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
        ], 2);

        Http::fake(fn () => throw new ConnectionException('layanan mati'));

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/dashboard?tab=mahasiswa');
        $respons->assertOk();

        $data = $respons->viewData('mahasiswaKaprodi');
        $this->assertSame(1, $data['ringkasan']['total']);
        $this->assertSame(0, $data['ringkasan']['high']);
        $this->assertSame(0, $data['ringkasan']['medium']);
        $this->assertSame(0, $data['ringkasan']['low']);
        $this->assertSame(1, $data['ringkasan']['belum']);
        $this->assertSame('belum', $data['baris'][0]['ews']['kode']);
        $this->assertSame('Belum dihitung', $data['baris'][0]['ews']['label']);
        $this->assertNull($data['baris'][0]['engagement']);
        $this->assertNull($data['baris'][0]['risk']);
        $this->assertStringContainsString('belum tersedia', implode(' ', $data['baris'][0]['alasan']));
    }

    public function test_export_csv_mengikuti_filter_dan_hanya_bisa_diakses_kaprodi(): void
    {
        $kaprodi = $this->kaprodi();
        $dosen = $this->dosen();

        $kelas = $this->buatKelas($this->prodi, 'IF209', 'Jaringan Komputer', 'A', [
            '3312501013' => 'Ririn Anisa',
            '3312501008' => 'Yohana Abigail',
        ], 2);

        $this->fakeAnalitik([
            $kelas->id . '|3312501013' => ['engagement' => 0.40, 'risk' => 0.72, 'klaster' => 'Berisiko'],
            $kelas->id . '|3312501008' => ['engagement' => 0.80, 'risk' => 0.20, 'klaster' => 'Aktif'],
        ]);

        $respons = $this->actingAs($kaprodi)->get('/kaprodi/mahasiswa/export?tab=mahasiswa&status_ews=high');
        $respons->assertOk();
        $this->assertStringContainsString('text/csv', (string) $respons->headers->get('Content-Type'));
        $this->assertStringContainsString('attachment', (string) $respons->headers->get('Content-Disposition'));
        $this->assertStringContainsString('mahasiswa-kaprodi-', (string) $respons->headers->get('Content-Disposition'));

        $isi = $respons->streamedContent();
        $this->assertStringStartsWith("\xEF\xBB\xBF", $isi);
        $this->assertStringContainsString('NIM', $isi);
        $this->assertStringContainsString('Status EWS', $isi);
        $this->assertStringContainsString('Ririn Anisa', $isi);
        $this->assertStringContainsString('At-Risk', $isi);
        $this->assertStringNotContainsString('Yohana Abigail', $isi);

        // Pencarian ikut diterapkan di ekspor.
        $cari = $this->actingAs($kaprodi)->get('/kaprodi/mahasiswa/export?tab=mahasiswa&q=yohana');
        $cari->assertOk();
        $isiCari = $cari->streamedContent();
        $this->assertStringContainsString('Yohana Abigail', $isiCari);
        $this->assertStringNotContainsString('Ririn Anisa', $isiCari);
        $this->assertStringContainsString('Aman', $isiCari);

        // Hanya Kaprodi yang boleh mengekspor.
        $this->actingAs($dosen)->get('/kaprodi/mahasiswa/export')->assertForbidden();
        auth()->logout();
        $this->get('/kaprodi/mahasiswa/export')->assertRedirect('/login');
    }
}
