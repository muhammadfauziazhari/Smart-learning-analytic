<?php

namespace App\Services;

use Illuminate\Support\Facades\DB;

/**
 * Data tab "Mahasiswa" untuk dashboard Kaprodi (FR-21 / FRK-15).
 *
 * Tab ini bersifat pemantauan (read-only): Kaprodi melihat daftar mahasiswa
 * program studi beserta engagement, klaster, risiko, status EWS, dan status
 * tindak lanjut dosen. Tidak ada aksi tulis di sini.
 *
 * Sumber data adalah blok kelas yang sudah dihitung StatistikKaprodi
 * (`untuk()['kelas']`) supaya layanan analytics tidak dipanggil dua kali
 * dan angkanya konsisten dengan dashboard. Satu mahasiswa bisa terdaftar
 * di beberapa kelas/mata kuliah; karena itu semua hitungan di sini dikunci
 * per NIM (memakai risiko/level terberat) agar tidak dobel.
 */
class StatistikMahasiswaKaprodi
{
    public function __construct(private PenentuStatusEws $penentuEws) {}

    /**
     * @param  list<array<string, mixed>>  $daftarKelas  hasil StatistikKaprodi::untuk()['kelas']
     * @param  array{q?: ?string, status_ews?: ?string, detail?: ?string}  $filter
     * @return array<string, mixed>
     */
    public function untuk(array $daftarKelas, array $filter = []): array
    {
        $unik = [];

        foreach ($daftarKelas as $kelas) {
            $kelasId = (int) ($kelas['id'] ?? 0);
            $kodeMk = (string) ($kelas['kode'] ?? '-');
            $namaMk = (string) ($kelas['nama'] ?? '-');
            $kelasNama = (string) ($kelas['kelasNama'] ?? '');
            $labelKelas = (string) ($kelas['labelKelas'] ?? trim($kodeMk.' - '.$kelasNama));

            foreach ($kelas['mahasiswa'] ?? [] as $mhs) {
                $nim = trim((string) ($mhs['nim'] ?? ''));

                if ($nim === '') {
                    continue;
                }

                $kunci = '_'.$nim;
                $nama = trim((string) ($mhs['nama'] ?? ''));

                if (! isset($unik[$kunci])) {
                    $unik[$kunci] = [
                        'nim' => $nim,
                        'nama' => $nama !== '' ? $nama : $nim,
                        'kelasList' => [],
                        'kelasIds' => [],
                        'engagementList' => [],
                        'event' => 0,
                        'hari' => 0,
                        'tugas' => 0,
                    ];
                } elseif ($unik[$kunci]['nama'] === $nim && $nama !== '') {
                    $unik[$kunci]['nama'] = $nama;
                }

                if (isset($unik[$kunci]['kelasIds'][$kelasId])) {
                    continue;
                }
                $unik[$kunci]['kelasIds'][$kelasId] = true;

                $engagement = isset($mhs['engagement']) ? (float) $mhs['engagement'] : null;
                $risiko = isset($mhs['risk']) ? (float) $mhs['risk'] : null;
                $levelMentah = $mhs['level'] ?? null;
                $statusKelas = $this->penentuEws->status(
                    in_array($levelMentah, ['high', 'medium', 'low'], true) ? $levelMentah : null,
                    $risiko,
                    'kaprodi',
                );

                $komponen = is_array($mhs['komponen'] ?? null) ? $mhs['komponen'] : [];

                $unik[$kunci]['kelasList'][] = [
                    'kelas_id' => $kelasId,
                    'kode_mata_kuliah' => $kodeMk,
                    'nama_mata_kuliah' => $namaMk,
                    'kelas_nama' => $kelasNama,
                    'label_kelas' => $labelKelas,
                    'engagement' => $engagement,
                    'komponen' => $komponen,
                    'klaster' => $mhs['klaster'] ?? null,
                    'risk' => $risiko,
                    'level' => $statusKelas['kode'] === 'belum' ? null : $statusKelas['kode'],
                    'ews' => $statusKelas,
                    'event' => (int) ($mhs['event'] ?? 0),
                    'hari' => (int) ($mhs['hari'] ?? 0),
                    'tugas' => (int) ($mhs['tugas'] ?? 0),
                ];

                if ($engagement !== null) {
                    $unik[$kunci]['engagementList'][] = $engagement;
                }

                $unik[$kunci]['event'] += (int) ($mhs['event'] ?? 0);
                $unik[$kunci]['hari'] = max($unik[$kunci]['hari'], (int) ($mhs['hari'] ?? 0));
                $unik[$kunci]['tugas'] += (int) ($mhs['tugas'] ?? 0);
            }
        }

        // Status tindak lanjut dosen (hanya dibaca) untuk semua NIM yang tampil.
        $nimList = array_map(fn ($kunci) => ltrim((string) $kunci, '_'), array_keys($unik));
        $petaTindakLanjut = $this->petaTindakLanjut($nimList);
        $ambang = $this->penentuEws->ambang('kaprodi');

        $semua = [];

        foreach ($unik as $kunci => $siswa) {
            $kelasList = $siswa['kelasList'];
            $engagementList = $siswa['engagementList'];

            $engagement = $engagementList === []
                ? null
                : round(array_sum($engagementList) / count($engagementList), 4);

            // Baris terburuk = risiko tertinggi. Kalau tidak ada skor sama
            // sekali, statusnya belum dihitung (bukan Aman).
            $terburuk = null;

            foreach ($kelasList as $barisKelas) {
                if ($barisKelas['risk'] === null) {
                    continue;
                }

                if ($terburuk === null || $barisKelas['risk'] > $terburuk['risk']) {
                    $terburuk = $barisKelas;
                }
            }

            $risiko = $terburuk['risk'] ?? null;
            $levelTersimpan = $terburuk['level'] ?? null;
            $ews = $this->penentuEws->status($levelTersimpan, $risiko, 'kaprodi');
            $komponen = $terburuk['komponen'] ?? [];

            $semua[$kunci] = [
                'nim' => $siswa['nim'],
                'nama' => $siswa['nama'],
                'kelas_list' => $kelasList,
                'jumlah_kelas' => count($kelasList),
                'engagement' => $engagement,
                'komponen' => $komponen,
                'klaster' => $terburuk['klaster'] ?? null,
                'risk' => $risiko,
                'level' => $terburuk['level'] ?? null,
                'ews' => $ews,
                'event' => $siswa['event'],
                'hari' => $siswa['hari'],
                'tugas' => $siswa['tugas'],
                'tindak_lanjut' => $this->ringkasTindakLanjut($petaTindakLanjut[$siswa['nim']] ?? []),
                'alasan' => $this->alasan(
                    $ews,
                    $risiko,
                    $engagement,
                    $komponen,
                    $siswa['event'],
                    $ambang,
                ),
            ];
        }

        // Pencarian nama/NIM.
        $q = trim((string) ($filter['q'] ?? ''));
        $qLower = mb_strtolower($q);

        $tersaring = array_filter($semua, function ($siswa) use ($qLower) {
            if ($qLower === '') {
                return true;
            }

            return str_contains(mb_strtolower($siswa['nama']), $qLower)
                || str_contains(mb_strtolower($siswa['nim']), $qLower);
        });

        // Ringkasan dihitung sebelum filter status EWS supaya kartu tetap
        // menunjukkan sebaran status untuk filter kelas/pencarian aktif.
        $ringkasan = [
            'total' => count($tersaring),
            'high' => 0,
            'medium' => 0,
            'low' => 0,
            'belum' => 0,
        ];

        foreach ($tersaring as $siswa) {
            $kode = $siswa['ews']['kode'];
            $ringkasan[$kode] = ($ringkasan[$kode] ?? 0) + 1;
        }

        $statusEws = trim((string) ($filter['status_ews'] ?? ''));

        if (! in_array($statusEws, ['high', 'medium', 'low', 'belum'], true)) {
            $statusEws = '';
        }

        $baris = array_values(array_filter(
            $tersaring,
            fn ($siswa) => $statusEws === '' || $siswa['ews']['kode'] === $statusEws,
        ));

        usort($baris, function ($a, $b) {
            $risikoA = $a['risk'] ?? -1;
            $risikoB = $b['risk'] ?? -1;

            if ($risikoA !== $risikoB) {
                return $risikoB <=> $risikoA;
            }

            return strcmp($a['nama'], $b['nama']);
        });

        $detailNim = trim((string) ($filter['detail'] ?? ''));
        $detail = $detailNim !== '' ? ($tersaring['_'.$detailNim] ?? null) : null;

        return [
            'ringkasan' => $ringkasan,
            'baris' => $baris,
            'detail' => $detail,
            'ambang' => $ambang,
            'filter' => [
                'q' => $q !== '' ? $q : null,
                'status_ews' => $statusEws !== '' ? $statusEws : null,
            ],
            'adaFilter' => $q !== '' || $statusEws !== '' || $detailNim !== '',
        ];
    }

    /**
     * @param  list<string>  $nimList
     * @return array<string, list<array<string, mixed>>>
     */
    private function petaTindakLanjut(array $nimList): array
    {
        if ($nimList === []) {
            return [];
        }

        $peta = [];

        $rows = DB::table('ews_tindak_lanjut as tl')
            ->leftJoin('users as u', 'u.id', '=', 'tl.dosen_id')
            ->whereIn('tl.nim', $nimList)
            ->orderByDesc('tl.updated_at')
            ->get([
                'tl.dosen_id',
                'tl.nim',
                'tl.kode_mata_kuliah',
                'tl.status',
                'tl.catatan',
                'tl.ditindaklanjuti_at',
                'tl.updated_at',
                'u.nama as dosen_nama',
            ]);

        foreach ($rows as $row) {
            $peta[(string) $row->nim][] = [
                'dosen_nama' => (string) ($row->dosen_nama ?? 'Dosen'),
                'kode_mata_kuliah' => $row->kode_mata_kuliah,
                'status' => $row->status === 'dihubungi' ? 'dihubungi' : 'belum',
                'catatan' => $row->catatan,
                'ditindaklanjuti_at' => $row->ditindaklanjuti_at
                    ? date('d/m/Y H:i', strtotime((string) $row->ditindaklanjuti_at))
                    : null,
                'diperbarui_at' => $row->updated_at
                    ? date('d/m/Y H:i', strtotime((string) $row->updated_at))
                    : null,
            ];
        }

        return $peta;
    }

    /**
     * @param  list<array<string, mixed>>  $records
     * @return array{status: string, jumlah: int, catatan: ?string, waktu: ?string, daftar: list<array<string, mixed>>}
     */
    private function ringkasTindakLanjut(array $records): array
    {
        $status = 'kosong';

        if ($records !== []) {
            $status = 'belum';

            foreach ($records as $record) {
                if ($record['status'] === 'dihubungi') {
                    $status = 'dihubungi';
                    break;
                }
            }
        }

        $catatan = null;
        $waktu = null;

        foreach ($records as $record) {
            if ($catatan === null && filled($record['catatan'])) {
                $catatan = $record['catatan'];
            }

            if ($waktu === null && $record['ditindaklanjuti_at'] !== null) {
                $waktu = $record['ditindaklanjuti_at'];
            }
        }

        return [
            'status' => $status,
            'jumlah' => count($records),
            'catatan' => $catatan,
            'waktu' => $waktu,
            'daftar' => $records,
        ];
    }

    /**
     * @param  array{kode: string, label: string, warna: string}  $ews
     * @param  array<string, mixed>  $komponen
     * @param  array{perhatian: float, at_risk: float}  $ambang
     * @return list<string>
     */
    private function alasan(
        array $ews,
        ?float $risiko,
        ?float $engagement,
        array $komponen,
        int $event,
        array $ambang,
    ): array {
        $kode = $ews['kode'] ?? 'belum';
        $alasan = [];

        if ($kode === 'belum') {
            $alasan[] = 'Hasil analitik belum tersedia untuk mahasiswa ini.';
        } elseif ($risiko !== null) {
            if ($kode === 'high') {
                $alasan[] = sprintf(
                    'Skor risiko %.1f%% mencapai ambang At-Risk (>= %.1f%%).',
                    $risiko * 100,
                    $ambang['at_risk'] * 100,
                );
            } elseif ($kode === 'medium') {
                $alasan[] = sprintf(
                    'Skor risiko %.1f%% mencapai ambang Perhatian (>= %.1f%%).',
                    $risiko * 100,
                    $ambang['perhatian'] * 100,
                );
            } else {
                $alasan[] = sprintf(
                    'Skor risiko %.1f%% berada di bawah ambang Perhatian (< %.1f%%).',
                    $risiko * 100,
                    $ambang['perhatian'] * 100,
                );
            }
        }

        if ($engagement !== null && $engagement < 0.5) {
            $alasan[] = sprintf('Engagement %.1f%% tergolong rendah.', $engagement * 100);
        }

        $labelKomponen = [
            'tugas' => 'Penyelesaian tugas',
            'frekuensi' => 'Frekuensi aktivitas',
            'konsistensi' => 'Konsistensi aktivitas',
            'variasi' => 'Variasi aktivitas',
            'aktifitas' => 'Aktivitas',
        ];

        $adaKomponenRendah = false;

        foreach ($komponen as $nama => $nilai) {
            if (! is_numeric($nilai)) {
                continue;
            }

            if ((float) $nilai < 0.5) {
                $adaKomponenRendah = true;
                $label = $labelKomponen[$nama] ?? ucfirst((string) $nama);
                $alasan[] = sprintf('%s rendah (%.1f%%).', $label, (float) $nilai * 100);
            }
        }

        if ($event === 0) {
            $alasan[] = 'Belum ada aktivitas LMS yang tercatat.';
        }

        if ($kode === 'low' && ! $adaKomponenRendah && $event > 0 && ($engagement ?? 0) >= 0.5) {
            $alasan[] = 'Tidak ada indikator risiko menonjol; pertahankan aktivitas belajar.';
        }

        if ($alasan === []) {
            $alasan[] = 'Perlu tinjauan manual oleh dosen pengampu.';
        }

        return $alasan;
    }
}
