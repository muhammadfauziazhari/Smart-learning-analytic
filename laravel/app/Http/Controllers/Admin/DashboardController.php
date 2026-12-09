<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\EwsThreshold;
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
        'dashboard', 'pengumpulan-tugas', 'keaktifan', 'ews', 'tindak-lanjut', 'settings',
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
            'ewsThresholds' => EwsThreshold::semua(),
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
            ->when($filter['periode'] ?? null, fn ($q, $value) => $q->untukPeriode($value))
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

        $logDosen = $this->ringkasanLogDosen($dosen);

        return compact('kelas', 'mahasiswa', 'dosen', 'mataKuliah', 'logDosen') + [
            'semesterOptions' => Kelas::query()->untukPengguna($kaprodi)->distinct()->orderBy('semester')->pluck('semester')->filter()->values(),
            'kelasOptions' => Kelas::query()->untukPengguna($kaprodi)->with('mataKuliah')->orderBy('kode')->get(),
            'mataKuliahOptions' => MataKuliah::query()->untukPengguna($kaprodi)->orderBy('kode')->get(),
        ];
    }

    /**
     * Ringkasan log LMS untuk daftar dosen pada tab Kaprodi > Dosen.
     *
     * Kunci utama: actor_user_id. Cadangan: actor_identifier yang sama dengan
     * nomor_induk dosen. Hanya log dengan actor_role=dosen yang dihitung.
     *
     * @param  \Illuminate\Support\Collection<int, User>  $dosen
     * @return array<int, array{total_event:int,hari_aktif:int,terakhir_aktif:?string,aksi_utama:?string,aksi_teratas:list<array{event_name:string,jumlah:int}>}>
     */
    private function ringkasanLogDosen($dosen): array
    {
        $dosenIds = $dosen->pluck('id')->filter()->values()->all();
        $nomorInduk = $dosen->pluck('nomor_induk')->filter()->values()->all();

        if ($dosenIds === [] && $nomorInduk === []) {
            return [];
        }

        $cocok = function ($q) use ($dosenIds, $nomorInduk) {
            $q->where(function ($inner) use ($dosenIds, $nomorInduk) {
                if ($dosenIds !== []) {
                    $inner->whereIn('actor_user_id', $dosenIds);
                }
                if ($nomorInduk !== []) {
                    $inner->orWhereIn('actor_identifier', $nomorInduk);
                }
            });
        };

        $rows = \App\Models\LogAktivitas::query()
            ->where('actor_role', \App\Models\LogAktivitas::PERAN_DOSEN)
            ->where($cocok)
            ->selectRaw('actor_user_id, actor_identifier, COUNT(*) as total_event, COUNT(DISTINCT DATE(occurred_at)) as hari_aktif, MAX(occurred_at) as terakhir_aktif')
            ->groupBy('actor_user_id', 'actor_identifier')
            ->get();

        $aksi = \App\Models\LogAktivitas::query()
            ->where('actor_role', \App\Models\LogAktivitas::PERAN_DOSEN)
            ->where($cocok)
            ->selectRaw('actor_user_id, actor_identifier, event_name, COUNT(*) as n')
            ->groupBy('actor_user_id', 'actor_identifier', 'event_name')
            ->orderByDesc('n')
            ->get();

        $aksiPerDosen = [];
        foreach ($aksi as $row) {
            if (! $row->event_name) {
                continue;
            }
            foreach ([$row->actor_user_id ? 'id:' . $row->actor_user_id : null, $row->actor_identifier ? 'nidn:' . $row->actor_identifier : null] as $key) {
                if ($key === null) {
                    continue;
                }
                $aksiPerDosen[$key] ??= [];
                if (count($aksiPerDosen[$key]) < 5) {
                    $aksiPerDosen[$key][] = ['event_name' => (string) $row->event_name, 'jumlah' => (int) $row->n];
                }
            }
        }

        $hasil = [];
        foreach ($rows as $row) {
            $aksiTeratas = [];
            foreach ([$row->actor_user_id ? 'id:' . $row->actor_user_id : null, $row->actor_identifier ? 'nidn:' . $row->actor_identifier : null] as $key) {
                if ($key !== null && isset($aksiPerDosen[$key])) {
                    $aksiTeratas = $aksiPerDosen[$key];
                    break;
                }
            }

            $payload = [
                'total_event' => (int) $row->total_event,
                'hari_aktif' => (int) $row->hari_aktif,
                'terakhir_aktif' => $row->terakhir_aktif ? (string) $row->terakhir_aktif : null,
                'aksi_utama' => $aksiTeratas[0]['event_name'] ?? null,
                'aksi_teratas' => $aksiTeratas,
            ];
            if ($row->actor_user_id) {
                $hasil['id:' . $row->actor_user_id] = $payload;
            }
            if ($row->actor_identifier) {
                $hasil['nidn:' . $row->actor_identifier] = $payload;
            }
        }

        return $hasil;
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

    public function exportEws(Request $request)
    {
        $user = Auth::user();

        $filter = [
            'mata_kuliah' => $request->string('mata_kuliah')->trim()->value() ?: null,
            'jenis' => $request->string('jenis')->trim()->value() ?: null,
            'asal' => $request->string('asal')->trim()->value() ?: null,
        ];

        $statistik = $this->statistikDosen->untuk($user, $filter);

        $filterTabel = $filter + [
            'kelas_id' => $request->integer('kelas_id') ?: null,
            'q' => $request->string('q')->trim()->value() ?: null,
        ];

        $keaktifan = $this->statistikKeaktifan->untuk(
            $user,
            $filterTabel + [
                'dari' => $request->string('dari')->trim()->value() ?: null,
                'sampai' => $request->string('sampai')->trim()->value() ?: null,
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

        $baris = collect($keaktifan['baris'] ?? [])->map(function ($baris) use ($tindakLanjut) {
            $tl = $tindakLanjut->get($baris['nim']);
            $baris['tindak_lanjut'] = [
                'status' => $tl?->status ?? 'belum',
                'catatan' => $tl?->catatan,
                'ditindaklanjuti_at' => $tl?->ditindaklanjuti_at?->format('d/m/Y H:i'),
            ];
            return $baris;
        })->all();

        $statusEwsFilter = $request->string('status_ews')->trim()->value() ?: 'prioritas';
        if (! in_array($statusEwsFilter, ['prioritas', 'high', 'medium', 'low', 'belum', 'semua'], true)) {
            $statusEwsFilter = 'prioritas';
        }

        $baris = array_values(array_filter($baris, function ($mhs) use ($statusEwsFilter) {
            $kode = $mhs['ews']['kode'] ?? 'belum';
            return match ($statusEwsFilter) {
                'prioritas' => in_array($kode, ['high', 'medium'], true),
                'semua' => true,
                default => $kode === $statusEwsFilter,
            };
        }));

        $namaFile = 'ews-dosen-' . now()->format('Ymd-His') . '.csv';

        return response()->streamDownload(function () use ($baris) {
            $out = fopen('php://output', 'w');
            // BOM untuk Excel agar UTF-8 terbaca benar
            fwrite($out, "\xEF\xBB\xBF");
            fputcsv($out, [
                'No', 'NIM', 'Nama', 'Kelas', 'Engagement (%)', 'Risiko (%)', 'Status EWS',
                'Klaster', 'Tindak Lanjut', 'Catatan Tindak Lanjut', 'Terakhir Ditindaklanjuti',
                'Akses Course', 'Akses Materi', 'Forum', 'Submission', 'Tepat Waktu', 'Terlambat', 'Hari Aktif',
            ]);
            foreach ($baris as $i => $mhs) {
                fputcsv($out, [
                    $i + 1,
                    $mhs['nim'] ?? '',
                    $mhs['nama'] ?? '',
                    $mhs['kelas'] ?? '',
                    $mhs['engagement'] === null ? '' : round($mhs['engagement'] * 100),
                    $mhs['risk'] === null ? '' : number_format($mhs['risk'] * 100, 1, '.', ''),
                    $mhs['ews']['label'] ?? '',
                    $mhs['klaster'] ?? '',
                    ($mhs['tindak_lanjut']['status'] ?? 'belum') === 'dihubungi' ? 'Dihubungi' : 'Belum',
                    $mhs['tindak_lanjut']['catatan'] ?? '',
                    $mhs['tindak_lanjut']['ditindaklanjuti_at'] ?? '',
                    $mhs['course'] ?? 0,
                    $mhs['materi'] ?? 0,
                    $mhs['forum'] ?? 0,
                    $mhs['submission'] ?? 0,
                    $mhs['tepat'] ?? 0,
                    $mhs['terlambat'] ?? 0,
                    $mhs['hari'] ?? 0,
                ]);
            }
            fclose($out);
        }, $namaFile, [
            'Content-Type' => 'text/csv; charset=UTF-8',
        ]);
    }

    public function exportEwsPdf(Request $request)
    {
        $user = Auth::user();

        $filter = [
            'mata_kuliah' => $request->string('mata_kuliah')->trim()->value() ?: null,
            'jenis' => $request->string('jenis')->trim()->value() ?: null,
            'asal' => $request->string('asal')->trim()->value() ?: null,
        ];

        $statistik = $this->statistikDosen->untuk($user, $filter);

        $filterTabel = $filter + [
            'kelas_id' => $request->integer('kelas_id') ?: null,
            'q' => $request->string('q')->trim()->value() ?: null,
        ];

        $keaktifan = $this->statistikKeaktifan->untuk(
            $user,
            $filterTabel + [
                'dari' => $request->string('dari')->trim()->value() ?: null,
                'sampai' => $request->string('sampai')->trim()->value() ?: null,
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

        $baris = collect($keaktifan['baris'] ?? [])->map(function ($baris) use ($tindakLanjut) {
            $tl = $tindakLanjut->get($baris['nim']);
            $baris['tindak_lanjut'] = [
                'status' => $tl?->status ?? 'belum',
                'catatan' => $tl?->catatan,
                'ditindaklanjuti_at' => $tl?->ditindaklanjuti_at?->format('d/m/Y H:i'),
            ];
            return $baris;
        })->all();

        $statusEwsFilter = $request->string('status_ews')->trim()->value() ?: 'prioritas';
        $labelStatus = [
            'prioritas' => 'Prioritas (At-Risk & Perhatian)',
            'high' => 'At-Risk',
            'medium' => 'Perhatian',
            'low' => 'Aman',
            'belum' => 'Belum dihitung',
            'semua' => 'Semua status',
        ];
        if (! array_key_exists($statusEwsFilter, $labelStatus)) {
            $statusEwsFilter = 'prioritas';
        }

        $baris = array_values(array_filter($baris, function ($mhs) use ($statusEwsFilter) {
            $kode = $mhs['ews']['kode'] ?? 'belum';
            return match ($statusEwsFilter) {
                'prioritas' => in_array($kode, ['high', 'medium'], true),
                'semua' => true,
                default => $kode === $statusEwsFilter,
            };
        }));

        $konteks = [];
        if ($filter['mata_kuliah']) $konteks[] = 'MK: '.$filter['mata_kuliah'];
        if ($filter['jenis']) $konteks[] = 'Jenis: '.$filter['jenis'];
        if ($filterTabel['kelas_id']) $konteks[] = 'Kelas ID: '.$filterTabel['kelas_id'];
        if ($filterTabel['q']) $konteks[] = 'Cari: '.$filterTabel['q'];
        $konteks[] = 'Rentang: '.($keaktifan['rentang']['label'] ?? '-');

        $pdf = \Barryvdh\DomPDF\Facade\Pdf::loadView('exports.ews-pdf', [
            'dosen' => $user,
            'baris' => $baris,
            'ringkasan' => $keaktifan['ringkasan']['ews'] ?? ['high' => 0, 'medium' => 0, 'low' => 0, 'belum' => 0],
            'filterLabel' => $labelStatus[$statusEwsFilter],
            'konteksFilter' => implode(' · ', $konteks),
            'tanggalCetak' => now()->format('d/m/Y H:i'),
            'ambangEws' => $keaktifan['ambangEws'] ?? ['perhatian' => 0.400, 'at_risk' => 0.650],
        ])->setPaper('a4', 'landscape');

        return $pdf->download('ews-dosen-' . now()->format('Ymd-His') . '.pdf');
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
