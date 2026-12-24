<?php

namespace Tests\Feature;

use App\Models\EwsThreshold;
use App\Models\User;
use App\Services\PenentuStatusEws;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

/**
 * Ambang EWS resmi (FR-17 / FRK-13).
 *
 * Yang diuji:
 *   - nilai bawaan tersedia untuk Dosen dan Kaprodi;
 *   - skor risiko diterjemahkan dengan ambang peran, bukan config;
 *   - Admin dapat mengubah keduanya, Kaprodi hanya perannya sendiri;
 *   - ambang terbalik ditolak;
 *   - halaman pengaturan benar-benar tampil.
 */
class EwsThresholdTest extends TestCase
{
    use RefreshDatabase;

    private User $admin;

    private User $dosen;

    private User $kaprodi;

    protected function setUp(): void
    {
        parent::setUp();

        $this->admin = User::create([
            'nama' => 'Admin', 'email' => 'admin-'.uniqid().'@test.local',
            'password' => 'rahasia123', 'role' => 'admin',
        ]);

        $this->dosen = User::create([
            'nama' => 'Dosen', 'email' => 'dosen-'.uniqid().'@test.local',
            'password' => 'rahasia123', 'role' => 'dosen',
        ]);

        $this->kaprodi = User::create([
            'nama' => 'Kaprodi', 'email' => 'kaprodi-'.uniqid().'@test.local',
            'password' => 'rahasia123', 'role' => 'kaprodi',
        ]);
    }

    public function test_nilai_bawaan_tersedia_untuk_kedua_peran(): void
    {
        $this->assertEqualsWithDelta(0.400, EwsThreshold::untuk('dosen')->perhatian, 0.0001);
        $this->assertEqualsWithDelta(0.650, EwsThreshold::untuk('dosen')->at_risk, 0.0001);
        $this->assertEqualsWithDelta(0.400, EwsThreshold::untuk('kaprodi')->perhatian, 0.0001);
        $this->assertEqualsWithDelta(0.650, EwsThreshold::untuk('kaprodi')->at_risk, 0.0001);

        $this->assertCount(2, EwsThreshold::semua());
    }

    public function test_skor_risiko_memakai_ambang_peran_yang_berbeda(): void
    {
        EwsThreshold::untuk('dosen')->update(['perhatian' => 0.300, 'at_risk' => 0.700]);
        EwsThreshold::untuk('kaprodi')->update(['perhatian' => 0.500, 'at_risk' => 0.900]);

        $penentu = app(PenentuStatusEws::class);

        // Risiko 0,40: Dosen sudah Perhatian, Kaprodi masih Aman.
        $this->assertSame('medium', $penentu->status(null, 0.400, 'dosen')['kode']);
        $this->assertSame('low', $penentu->status(null, 0.400, 'kaprodi')['kode']);

        // Risiko 0,75: Dosen sudah At-Risk, Kaprodi baru Perhatian.
        $this->assertSame('high', $penentu->status(null, 0.750, 'dosen')['kode']);
        $this->assertSame('medium', $penentu->status(null, 0.750, 'kaprodi')['kode']);
    }

    public function test_skor_risiko_menang_atas_level_analytics(): void
    {
        EwsThreshold::untuk('dosen')->update(['perhatian' => 0.300, 'at_risk' => 0.700]);

        // Level analytics mengatakan high, tetapi skor 0,45 hanya Perhatian
        // menurut ambang Dosen. Skor yang harus dipakai.
        $status = app(PenentuStatusEws::class)->status('high', 0.450, 'dosen');

        $this->assertSame('medium', $status['kode']);
        $this->assertSame('Perhatian', $status['label']);
    }

    public function test_level_analytics_dipakai_bila_skor_belum_ada(): void
    {
        $penentu = app(PenentuStatusEws::class);

        $this->assertSame('high', $penentu->status('high', null, 'dosen')['kode']);
        $this->assertSame('belum', $penentu->status(null, null, 'dosen')['kode']);
        $this->assertSame('Belum dihitung', $penentu->status(null, null, 'dosen')['label']);
    }

    public function test_admin_dapat_mengubah_ambang_dosen_dan_kaprodi(): void
    {
        $respons = $this->actingAs($this->admin)->put(route('admin.threshold-ews.update'), [
            'dosen_perhatian' => 0.300,
            'dosen_at_risk' => 0.700,
            'kaprodi_perhatian' => 0.450,
            'kaprodi_at_risk' => 0.800,
        ]);

        $respons->assertRedirect(route('admin.ambang-ews'));

        $this->assertEqualsWithDelta(0.300, EwsThreshold::untuk('dosen')->perhatian, 0.0001);
        $this->assertEqualsWithDelta(0.700, EwsThreshold::untuk('dosen')->at_risk, 0.0001);
        $this->assertEqualsWithDelta(0.450, EwsThreshold::untuk('kaprodi')->perhatian, 0.0001);
        $this->assertEqualsWithDelta(0.800, EwsThreshold::untuk('kaprodi')->at_risk, 0.0001);
        $this->assertSame($this->admin->id, EwsThreshold::untuk('dosen')->updated_by);
    }

    public function test_kaprodi_hanya_mengubah_ambang_perannya(): void
    {
        $dosenAwal = EwsThreshold::untuk('dosen')->at_risk;

        $respons = $this->actingAs($this->kaprodi)->put(route('kaprodi.threshold-ews.update'), [
            'perhatian' => 0.500,
            'at_risk' => 0.850,
        ]);

        $respons->assertRedirect(route('kaprodi.dashboard', ['tab' => 'settings']));

        $this->assertEqualsWithDelta(0.500, EwsThreshold::untuk('kaprodi')->perhatian, 0.0001);
        $this->assertEqualsWithDelta(0.850, EwsThreshold::untuk('kaprodi')->at_risk, 0.0001);
        $this->assertEqualsWithDelta($dosenAwal, EwsThreshold::untuk('dosen')->at_risk, 0.0001);
    }

    public function test_ambang_at_risk_harus_lebih_besar_dari_perhatian(): void
    {
        $respons = $this->actingAs($this->admin)->put(route('admin.threshold-ews.update'), [
            'dosen_perhatian' => 0.700,
            'dosen_at_risk' => 0.600,
            'kaprodi_perhatian' => 0.400,
            'kaprodi_at_risk' => 0.650,
        ]);

        $respons->assertSessionHasErrors('dosen_at_risk');
        $this->assertEqualsWithDelta(0.400, EwsThreshold::untuk('dosen')->perhatian, 0.0001);
    }

    public function test_dosen_tidak_boleh_membuka_pengaturan_ambang(): void
    {
        $this->actingAs($this->dosen)->put(route('admin.threshold-ews.update'), [
            'dosen_perhatian' => 0.300,
            'dosen_at_risk' => 0.700,
            'kaprodi_perhatian' => 0.300,
            'kaprodi_at_risk' => 0.700,
        ])->assertForbidden();

        $this->actingAs($this->dosen)->put(route('kaprodi.threshold-ews.update'), [
            'perhatian' => 0.300,
            'at_risk' => 0.700,
        ])->assertForbidden();
    }

    public function test_form_ambang_tampil_di_tab_ambang_ews_dan_settings_kaprodi(): void
    {
        $adminHtml = $this->actingAs($this->admin)->get('/admin/dashboard')->assertOk()->getContent();
        $this->assertStringContainsString('Ambang Early Warning System', $adminHtml);
        $this->assertStringContainsString('name="dosen_perhatian"', $adminHtml);
        $this->assertStringContainsString('name="kaprodi_at_risk"', $adminHtml);
        $this->assertStringContainsString('data-target="ambang-ews"', $adminHtml);
        $this->assertStringContainsString('id="content-ambang-ews"', $adminHtml);

        $tabHtml = $this->actingAs($this->admin)->get('/admin/ambang-ews')->assertOk()->getContent();
        $this->assertStringContainsString('window.tabAwal = "ambang-ews"', $tabHtml);
        $this->assertStringContainsString('name="dosen_perhatian"', $tabHtml);

        $kaprodiHtml = $this->actingAs($this->kaprodi)
            ->get('/kaprodi/dashboard?tab=settings')
            ->assertOk()
            ->getContent();
        $this->assertStringContainsString('Ambang Kaprodi', $kaprodiHtml);
        $this->assertStringContainsString('name="perhatian"', $kaprodiHtml);
        $this->assertStringContainsString('name="at_risk"', $kaprodiHtml);
    }
}
