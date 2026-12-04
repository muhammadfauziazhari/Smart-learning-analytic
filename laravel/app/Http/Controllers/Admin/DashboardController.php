<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\EwsTindakLanjut;
use App\Models\Kelas;
use App\Models\MataKuliah;
use App\Models\User;
use App\Services\RekapTugas;
use App\Services\StatistikAktivitas;
use App\Services\StatistikDosen;
use App\Services\StatistikKaprodi;
use App\Services\StatistikKeaktifan;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class DashboardController extends Controller
{
    /**
     * Tab yang boleh dibuka lewat `?tab=` pada dashboard Dosen/Kaprodi.
     *
     * Kaprodi dan Dosen memiliki dashboard tab yang berbeda.
     *
     * @var list<string>
     */
    private const TAB_KAPRODI = [
        'dashboard', 'mahasiswa', 'dosen', 'mata-kuliah', 'ews', 'laporan', 'settings',
    ];

    private const TAB_DOSEN = [
        'dashboard', 'pengumpulan-tugas', 'keaktifan', 'ews', 'settings',
    ];

    public function __construct(
        private StatistikKaprodi $statistikKaprodi,
        private StatistikDosen $statistikDosen,
        private StatistikAktivitas $statistikAktivitas,
        private RekapTugas $rekapTugas,
        private StatistikKeaktifan $statistikKeaktifan,
    ) {}

    /**
     * Menampilkan dashboard utama berdasarkan role pengguna yang sedang login.
     */
    public function index()
    {
        $user = Auth::user();

        // Arahkan ke view atau logika masing-masing role
        if ($user->role === 'admin') {
            return $this->adminDashboard();
        } elseif ($user->role === 'kaprodi') {
            return $this->kaprodiDashboard();
        } elseif ($user->role === 'dosen') {
            return $this->dosenDashboard();
        }

        // Jika role tidak dikenali, lakukan logout
        Auth::logout();

        return redirect()->route('login')->withErrors(['email' => 'Role akun tidak valid.']);
    }

    /**
     * Cangkang dashboard Admin dengan tab "dashboard" terbuka.
     *
     * Angka ringkasannya disuntikkan RingkasanAdminComposer, bukan di sini,
     * supaya tab Dashboard tetap terisi walau halaman dibuka lewat URL tab
     * lain (/admin/akun, /admin/penugasan).
     */
    public function adminDashboard()
    {
        return view('Admin.AdminDashboard', [
            'user' => Auth::user(),
            'tabAktif' => 'dashboard',
        ]);
    }

    public function kaprodiDashboard()
    {
        $user = Auth::user();
        $filter = [
            'semester' => request()->integer('semester') ?: null,
            'mata_kuliah' => request()->string('mata_kuliah')->trim()->value() ?: null,
            'kelas_id' => request()->integer('kelas_id') ?: null,
            'periode' => request()->string('periode')->trim()->value() ?: null,
        ];
        $statistik = $this->statistikKaprodi->untuk($user, $filter);
        $ews = ['high' => 0, 'medium' => 0, 'low' => 0];
        foreach ($statistik['kelas'] ?? [] as $kelas) {
            foreach ($kelas['mahasiswa'] ?? [] as $mahasiswa) {
                $level = $mahasiswa['level'] ?? null;
                if (array_key_exists($level, $ews)) {
                    $ews[$level]++;
                }
            }
        }

        return view('Kaprodi.Dashboard', [
            'user' => $user,
            'tabAktif' => $this->tabAktif(),
            'kaprodiData' => $this->dataKaprodi($user, $filter) + ['ews' => $ews, 'filter' => $filter],
        ] + $statistik);
    }

    /** Data pemantauan non-analitik untuk tab Kaprodi. */
    private function dataKaprodi(User $kaprodi, array $filter = []): array
    {
        $kelas = Kelas::query()
            ->untukPengguna($kaprodi)
            ->with(['mataKuliah', 'dosen', 'mahasiswa.kelas.mataKuliah'])
            ->when($filter['semester'] ?? null, fn ($q, $value) => $q->where('semester', $value))
            ->when($filter['kelas_id'] ?? null, fn ($q, $value) => $q->whereKey($value))
            ->when($filter['mata_kuliah'] ?? null, fn ($q, $value) => $q->whereHas('mataKuliah', fn ($mk) => $mk->where('kode', $value)))
            ->when($filter['periode'] ?? null, fn ($q, $value) => $q->whereHas('aktivitas', fn ($log) => $log->where('periode', $value)))
            ->orderBy('kode')
            ->get();

        $mahasiswa = $kelas->flatMap->mahasiswa
            ->unique('nim')
            ->sortBy('nama')
            ->values();

        $dosen = User::query()
            ->where('role', 'dosen')
            ->when($kaprodi->prodi_id === null,
                fn ($query) => $query->whereRaw('1 = 0'),
                fn ($query) => $query->where('prodi_id', $kaprodi->prodi_id))
            ->with(['kelasDiampu' => fn ($query) => $query->whereIn('kelas.id', $kelas->modelKeys())])
            ->orderBy('nama')
            ->get();

        $mataKuliah = MataKuliah::query()
            ->untukPengguna($kaprodi)
            ->with(['kelas.dosen', 'kelas.mahasiswa'])
            ->when($filter['mata_kuliah'] ?? null, fn ($q, $value) => $q->where('kode', $value))
            ->when($filter['semester'] ?? null, fn ($q, $value) => $q->whereHas('kelas', fn ($kelas) => $kelas->where('semester', $value)))
            ->when($filter['kelas_id'] ?? null, fn ($q, $value) => $q->whereHas('kelas', fn ($kelas) => $kelas->whereKey($value)))
            ->orderBy('kode')
            ->get();

        return compact('kelas', 'mahasiswa', 'dosen', 'mataKuliah') + [
            'semesterOptions' => Kelas::query()->untukPengguna($kaprodi)->distinct()->orderBy('semester')->pluck('semester')->filter()->values(),
            'kelasOptions' => Kelas::query()->untukPengguna($kaprodi)->with('mataKuliah')->orderBy('kode')->get(),
            'mataKuliahOptions' => MataKuliah::query()->untukPengguna($kaprodi)->orderBy('kode')->get(),
        ];
    }

    /**
     * Dashboard Dosen (FR-20).
     *
     * Angkanya dihitung StatistikDosen, yang memakai mesin per kelas yang
     * sama dengan Kaprodi (StatistikKelas) tetapi membatasi kelas sesuai
     * izin Dosen ini (FR-05).
     */
    public function dosenDashboard()
    {
        $user = Auth::user();

        // Penyaring bersama seluruh tab: mata kuliah, kelas asal, dan jenis
        // (Pagi/Malam), dari daftar yang diminta pengguna. Nilai tidak sah
        // tidak di sini; penyaringan dan validasinya dilakukan
        // StatistikDosen terhadap kelas Dosen ini.
        $filter = [
            'mata_kuliah' => request()->string('mata_kuliah')->trim()->value() ?: null,
            'jenis' => request()->string('jenis')->trim()->value() ?: null,
            'asal' => request()->string('asal')->trim()->value() ?: null,
        ];

        $statistik = $this->statistikDosen->untuk($user, $filter);

        // Kartu ringkasan aktivitas (login, akses materi, clustering) dan
        // daftar materi paling sering/jarang diakses. Sumbernya log yang sama
        // dengan blok kelas, dengan jendela semester yang sama pula.
        $aktivitas = $this->statistikAktivitas->untuk($statistik['kelas'] ?? []);

        // Tab "Pengumpulan Tugas" dan "Keaktifan" memakai penyaring yang
        // lebih rinci: satu kelas bisa dipilih sekaligus, dan Keaktifan
        // menambah rentang tanggal.
        $filterTabel = $filter + [
            'kelas_id' => request()->integer('kelas_id') ?: null,
            'q' => request()->string('q')->trim()->value() ?: null,
        ];

        $rekapTugas = $this->rekapTugas->untuk($user, $filterTabel);

        // Engagement, klaster, dan risiko sudah dihitung untuk tab Dashboard.
        // Disampaikan lewat peta NIM supaya tab Keaktifan tidak memanggil
        // layanan analytics kedua kali.
        $keaktifan = $this->statistikKeaktifan->untuk(
            $user,
            $filterTabel + [
                'dari' => request()->string('dari')->trim()->value() ?: null,
                'sampai' => request()->string('sampai')->trim()->value() ?: null,
            ],
            $this->petaAnalitik($statistik),
        );

        $nimKeaktifan = collect($keaktifan['baris'] ?? [])->pluck('nim')->filter()->values()->all();
        $tindakLanjut = $nimKeaktifan === []
            ? collect()
            : EwsTindakLanjut::query()
                ->where('dosen_id', $user->id)
                ->whereIn('nim', $nimKeaktifan)
                ->get()
                ->keyBy('nim');

        $keaktifan['baris'] = collect($keaktifan['baris'] ?? [])->map(function ($baris) use ($tindakLanjut) {
            $tl = $tindakLanjut->get($baris['nim']);
            $baris['tindak_lanjut'] = [
                'status' => $tl?->status ?? 'belum',
                'catatan' => $tl?->catatan,
                'ditindaklanjuti_at' => $tl?->ditindaklanjuti_at?->format('d/m/Y H:i'),
            ];

            return $baris;
        })->all();

        return view('Dosen.Dashboard', [
            'user' => $user,
            'tabAktif' => $this->tabAktif(),
            'rekapTugas' => $rekapTugas,
            'keaktifan' => $keaktifan,
            'aktivitas' => $aktivitas,
        ] + $statistik);
    }

    /**
     * Peta NIM ke data analitik dari tab Dashboard.
     *
     * Kunci berawalan "_" karena NIM yang isinya angka murni akan diubah
     * PHP menjadi integer, dan pencarian dengan kunci string lalu gagal
     * senyap.
     *
     * @param  array<string, mixed>  $statistik
     * @return array<string, array{engagement: ?float, klaster: ?string, level: ?string, risk: ?float}>
     */
    private function petaAnalitik(array $statistik): array
    {
        $peta = [];

        foreach ($statistik['kelas'] ?? [] as $kelas) {
            foreach ($kelas['mahasiswa'] ?? [] as $mhs) {
                $peta['_'.$mhs['nim']] = [
                    'engagement' => $mhs['engagement'] ?? null,
                    'komponen' => $mhs['komponen'] ?? [],
                    'klaster' => $mhs['klaster'] ?? null,
                    'level' => $mhs['level'] ?? null,
                    'risk' => $mhs['risk'] ?? null,
                ];
            }
        }

        return $peta;
    }

    /**
     * Tab yang harus dibuka saat halaman dimuat.
     *
     * Semua isi dashboard ada di satu halaman sebagai tab (lihat
     * partials/tab-switcher), jadi `?tab=settings` dipakai untuk kembali
     * ke tab Settings setelah form ganti password gagal atau berhasil.
     * Tanpa itu, pesannya muncul di tab yang sedang tersembunyi dan
     * pengguna mengira tidak ada yang terjadi.
     *
     * Nilai dari query string tidak dipercaya begitu saja: kalau tidak
     * ada di daftar tab, diabaikan dan kembali ke dashboard.
     */
    private function tabAktif(string $bawaan = 'dashboard'): string
    {
        $diminta = request()->string('tab')->trim()->value();

        $allowed = Auth::user()?->role === 'kaprodi' ? self::TAB_KAPRODI : self::TAB_DOSEN;

        return in_array($diminta, $allowed, true) ? $diminta : $bawaan;
    }

    public function simpanTindakLanjutEws(Request $request)
    {
        $data = $request->validate([
            'nim' => ['required', 'string', 'max:32'],
            'kode_mata_kuliah' => ['nullable', 'string', 'max:32'],
            'status' => ['required', 'in:belum,dihubungi'],
            'catatan' => ['nullable', 'string', 'max:1000'],
        ]);

        $dosen = Auth::user();

        EwsTindakLanjut::updateOrCreate(
            [
                'dosen_id' => $dosen->id,
                'nim' => $data['nim'],
            ],
            [
                'kode_mata_kuliah' => $data['kode_mata_kuliah'] ?? null,
                'status' => $data['status'],
                'catatan' => $data['catatan'] ?? null,
                'ditindaklanjuti_at' => $data['status'] === 'dihubungi' ? now() : null,
            ],
        );

        return redirect()->route('dosen.dashboard', array_filter([
            'tab' => 'ews',
            'mata_kuliah' => $request->input('filter_mata_kuliah'),
            'jenis' => $request->input('filter_jenis'),
            'kelas_id' => $request->input('filter_kelas_id'),
            'status_ews' => $request->input('filter_status_ews'),
            'dari' => $request->input('filter_dari'),
            'sampai' => $request->input('filter_sampai'),
            'q' => $request->input('filter_q'),
        ], fn ($v) => $v !== null && $v !== ''))->with('status', $data['status'] === 'dihubungi'
            ? 'Tindak lanjut EWS berhasil ditandai.'
            : 'Status tindak lanjut EWS diperbarui.');
    }
}
