<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\EwsThreshold;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\View\View;

/**
 * Pengaturan ambang EWS (FR-17 / FRK-13).
 *
 * Admin mengubah ambang Dosen dan Kaprodi sekaligus; Kaprodi hanya boleh
 * mengubah ambang perannya sendiri. Validasi memastikan `at_risk` selalu
 * lebih besar dari `perhatian`, karena ambang yang terbalik akan membuat
 * satu status tidak pernah muncul.
 */
class ThresholdEwsController extends Controller
{
    /**
     * Tab "Ambang EWS" di dalam halaman dashboard Admin.
     */
    public function index(): View
    {
        return view('Admin.AdminDashboard', [
            'user' => Auth::user(),
            'tabAktif' => 'ambang-ews',
        ]);
    }

    public function update(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'dosen_perhatian' => ['required', 'numeric', 'min:0', 'max:1'],
            'dosen_at_risk' => ['required', 'numeric', 'min:0', 'max:1', 'gt:dosen_perhatian'],
            'kaprodi_perhatian' => ['required', 'numeric', 'min:0', 'max:1'],
            'kaprodi_at_risk' => ['required', 'numeric', 'min:0', 'max:1', 'gt:kaprodi_perhatian'],
        ], [
            'gt' => 'Nilai At-Risk harus lebih besar daripada nilai Perhatian.',
        ]);

        $this->simpan('dosen', (float) $data['dosen_perhatian'], (float) $data['dosen_at_risk']);
        $this->simpan('kaprodi', (float) $data['kaprodi_perhatian'], (float) $data['kaprodi_at_risk']);

        return redirect()
            ->route('admin.ambang-ews')
            ->with('success', 'Ambang EWS Dosen dan Kaprodi berhasil diperbarui.');
    }

    public function updateKaprodi(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'perhatian' => ['required', 'numeric', 'min:0', 'max:1'],
            'at_risk' => ['required', 'numeric', 'min:0', 'max:1', 'gt:perhatian'],
        ], [
            'gt' => 'Nilai At-Risk harus lebih besar daripada nilai Perhatian.',
        ]);

        $this->simpan('kaprodi', (float) $data['perhatian'], (float) $data['at_risk']);

        return redirect()
            ->route('kaprodi.dashboard', ['tab' => 'settings'])
            ->with('success', 'Ambang EWS Kaprodi berhasil diperbarui.');
    }

    private function simpan(string $peran, float $perhatian, float $atRisk): void
    {
        EwsThreshold::updateOrCreate(
            ['role' => $peran],
            [
                'perhatian' => $perhatian,
                'at_risk' => $atRisk,
                'updated_by' => Auth::id(),
            ],
        );
    }
}
