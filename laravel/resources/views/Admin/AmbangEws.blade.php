{{-- Partial: tab Ambang EWS
     Dipakai sebagai salah satu tab di Admin/AdminDashboard.blade.php, bukan
     halaman mandiri. --}}

<div class="space-y-6 rounded-3xl bg-ivory p-5 lg:p-7">

    {{-- ------------------------------------------------ ambang EWS --}}
    @php
        $ambangDosen = $thresholds['dosen'] ?? null;
        $ambangKaprodi = $thresholds['kaprodi'] ?? null;
        $inputAmbang = 'w-full h-11 rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-[#0B1B3D] focus:bg-white focus:border-[#516AC8] focus:ring-2 focus:ring-[#516AC8]/15 focus:outline-none transition-all';
        $labelAmbang = 'block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5';
    @endphp

    <section id="threshold-ews" class="rounded-2xl bg-white border border-slate-200 shadow-sm overflow-hidden scroll-mt-24">
        <header class="px-5 py-4 border-b border-slate-100 flex flex-wrap items-start justify-between gap-3">
            <div>
                <h3 class="text-sm font-bold text-[#0B1B3D]">
                    <i class="fa-solid fa-sliders text-amber-500 mr-1.5"></i>Ambang Early Warning System
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">
                    Status EWS dihitung ulang dari skor risiko setiap halaman dimuat. Nilai di sini menggantikan
                    ambang sementara yang dulu ditulis di <span class="font-mono">config/services.php</span>.
                </p>
            </div>
            <span class="rounded-full bg-amber-50 border border-amber-200 px-3 py-1 text-[11px] font-semibold text-amber-700">
                FR-17 · FRK-13
            </span>
        </header>

        <form method="POST" action="{{ route('admin.threshold-ews.update') }}" class="p-5 space-y-5">
            @csrf
            @method('PUT')

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
                @foreach ([
                    'dosen' => ['judul' => 'Ambang Dosen', 'ikon' => 'fa-chalkboard-user', 'data' => $ambangDosen, 'awal' => ['perhatian' => 0.400, 'at_risk' => 0.650]],
                    'kaprodi' => ['judul' => 'Ambang Kaprodi', 'ikon' => 'fa-user-tie', 'data' => $ambangKaprodi, 'awal' => ['perhatian' => 0.400, 'at_risk' => 0.650]],
                ] as $peran => $info)
                    <div class="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                        <div class="flex items-center gap-2">
                            <span class="w-8 h-8 rounded-lg bg-[#0B1B3D] text-white flex items-center justify-center text-xs">
                                <i class="fa-solid {{ $info['ikon'] }}"></i>
                            </span>
                            <div>
                                <p class="text-sm font-bold text-[#0B1B3D]">{{ $info['judul'] }}</p>
                                <p class="text-[11px] text-slate-500">
                                    @if ($info['data']?->updated_at)
                                        Terakhir diubah {{ $info['data']->updated_at->format('d/m/Y H:i') }}
                                    @else
                                        Nilai bawaan sistem
                                    @endif
                                </p>
                            </div>
                        </div>

                        <div class="grid grid-cols-2 gap-3 mt-4">
                            <div>
                                <label for="{{ $peran }}_perhatian" class="{{ $labelAmbang }}">Perhatian ≥</label>
                                <input id="{{ $peran }}_perhatian" name="{{ $peran }}_perhatian" type="number"
                                    min="0" max="1" step="0.001"
                                    value="{{ old($peran.'_perhatian', number_format((float) ($info['data']->perhatian ?? $info['awal']['perhatian']), 3, '.', '')) }}"
                                    class="{{ $inputAmbang }}">
                                @error($peran.'_perhatian')
                                    <p class="text-[11px] text-rose-600 mt-1">{{ $message }}</p>
                                @enderror
                            </div>
                            <div>
                                <label for="{{ $peran }}_at_risk" class="{{ $labelAmbang }}">At-Risk ≥</label>
                                <input id="{{ $peran }}_at_risk" name="{{ $peran }}_at_risk" type="number"
                                    min="0" max="1" step="0.001"
                                    value="{{ old($peran.'_at_risk', number_format((float) ($info['data']->at_risk ?? $info['awal']['at_risk']), 3, '.', '')) }}"
                                    class="{{ $inputAmbang }}">
                                @error($peran.'_at_risk')
                                    <p class="text-[11px] text-rose-600 mt-1">{{ $message }}</p>
                                @enderror
                            </div>
                        </div>

                        <p class="text-[11px] text-slate-500 mt-3">
                            Skor risiko 0,00–1,00. Contoh: Perhatian 0,400 berarti mahasiswa dengan risiko
                            ≥ 40% masuk Perhatian; At-Risk 0,650 berarti ≥ 65% masuk At-Risk.
                        </p>
                    </div>
                @endforeach
            </div>

            <div class="flex flex-wrap items-center justify-between gap-3">
                <p class="text-[11px] text-slate-500">
                    Nilai At-Risk harus lebih besar daripada Perhatian. Perubahan berlaku untuk seluruh halaman
                    Dosen/Kaprodi tanpa perlu impor ulang log.
                </p>
                <button type="submit"
                    class="inline-flex items-center gap-2 rounded-xl bg-[#0F3C8A] hover:bg-[#0B1B3D] px-4 py-2.5 text-xs font-semibold text-white transition-all">
                    <i class="fa-solid fa-floppy-disk"></i> Simpan ambang EWS
                </button>
            </div>
        </form>
    </section>

</div>
