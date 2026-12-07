{{--
    Konten tab Settings milik Kaprodi.

    Pembungkus `id="content-settings"` dimiliki cangkang
    Kaprodi/Dashboard.blade.php — jangan diulang di sini.
--}}
@include('components.akun.form-ubah-password')

@php
    $ewsThresholds = $ewsThresholds ?? [];
    $ambangKaprodi = $ewsThresholds['kaprodi'] ?? null;
    $ambangDosen = $ewsThresholds['dosen'] ?? null;
    $inputAmbang = 'w-full h-11 rounded-xl border border-slate-200 bg-slate-50 px-3 text-sm text-[#0B1B3D] focus:bg-white focus:border-[#516AC8] focus:ring-2 focus:ring-[#516AC8]/15 focus:outline-none transition-all';
    $labelAmbang = 'block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1.5';
@endphp

<section id="threshold-ews-kaprodi" class="rounded-3xl bg-[#F8F7F5] p-5 lg:p-7 text-sm text-[#0B1B3D] scroll-mt-24">
    <div class="max-w-5xl">
        <div>
            <h2 class="text-[28px] font-bold tracking-tight text-[#0B1B3D]">Ambang Early Warning System</h2>
            <p class="text-sm text-[#5D6788] mt-1">
                Atur batas status Perhatian dan At-Risk untuk tampilan Kaprodi. Status dihitung ulang dari skor
                risiko setiap halaman dimuat, jadi perubahan langsung berlaku.
            </p>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-[minmax(0,1fr)_320px] gap-5 items-start mt-5">
            <section class="rounded-2xl bg-white border border-[#EFE6D8] shadow-sm overflow-hidden">
                <header class="flex items-center gap-3.5 px-7 py-5 border-b border-[#EFE6D8]">
                    <div class="w-10 h-10 rounded-xl bg-[#FAEBD7] text-[#0B1B3D] flex items-center justify-center">
                        <i class="fa-solid fa-sliders"></i>
                    </div>
                    <div>
                        <h3 class="text-base font-bold text-[#0B1B3D]">Ambang Kaprodi</h3>
                        <p class="text-xs text-[#5D6788]">
                            @if ($ambangKaprodi?->updated_at)
                                Terakhir diubah {{ $ambangKaprodi->updated_at->format('d/m/Y H:i') }}
                            @else
                                Nilai bawaan sistem
                            @endif
                        </p>
                    </div>
                </header>

                <form method="POST" action="{{ route('kaprodi.threshold-ews.update') }}" class="p-7 space-y-5">
                    @csrf
                    @method('PUT')

                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <div>
                            <label for="perhatian" class="{{ $labelAmbang }}">Perhatian ≥</label>
                            <input id="perhatian" name="perhatian" type="number" min="0" max="1" step="0.001"
                                value="{{ old('perhatian', number_format((float) ($ambangKaprodi->perhatian ?? 0.400), 3, '.', '')) }}"
                                class="{{ $inputAmbang }}">
                            @error('perhatian')
                                <p class="text-[11px] text-rose-600 mt-1">{{ $message }}</p>
                            @enderror
                        </div>
                        <div>
                            <label for="at_risk" class="{{ $labelAmbang }}">At-Risk ≥</label>
                            <input id="at_risk" name="at_risk" type="number" min="0" max="1" step="0.001"
                                value="{{ old('at_risk', number_format((float) ($ambangKaprodi->at_risk ?? 0.650), 3, '.', '')) }}"
                                class="{{ $inputAmbang }}">
                            @error('at_risk')
                                <p class="text-[11px] text-rose-600 mt-1">{{ $message }}</p>
                            @enderror
                        </div>
                    </div>

                    <p class="text-[11px] text-[#5D6788]">
                        Skor risiko 0,00–1,00. Nilai At-Risk harus lebih besar daripada Perhatian.
                        Contoh: Perhatian 0,400 dan At-Risk 0,650.
                    </p>

                    <button type="submit"
                        class="inline-flex items-center gap-2 rounded-xl bg-[#0F3C8A] hover:bg-[#0B1B3D] px-4 py-2.5 text-xs font-semibold text-white transition-all">
                        <i class="fa-solid fa-floppy-disk"></i> Simpan ambang Kaprodi
                    </button>
                </form>
            </section>

            <aside class="rounded-2xl bg-white border border-[#EFE6D8] shadow-sm p-5">
                <div class="flex items-center gap-2">
                    <i class="fa-solid fa-circle-info text-[#516AC8]"></i>
                    <h3 class="text-sm font-bold text-[#0B1B3D]">Ambang Dosen</h3>
                </div>
                <p class="text-xs text-[#5D6788] mt-2 leading-relaxed">
                    Ambang Dosen diatur oleh Admin dan sengaja dipisahkan, karena FRK-13 meminta nilai yang bisa
                    berbeda untuk Dosen dan Kaprodi.
                </p>
                <dl class="mt-4 space-y-3">
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-xs text-[#5D6788]">Perhatian ≥</dt>
                        <dd class="text-sm font-bold text-[#0B1B3D]">
                            {{ number_format((float) ($ambangDosen->perhatian ?? 0.400), 3, ',', '') }}
                        </dd>
                    </div>
                    <div class="flex items-center justify-between gap-3">
                        <dt class="text-xs text-[#5D6788]">At-Risk ≥</dt>
                        <dd class="text-sm font-bold text-[#0B1B3D]">
                            {{ number_format((float) ($ambangDosen->at_risk ?? 0.650), 3, ',', '') }}
                        </dd>
                    </div>
                </dl>
                <p class="text-[11px] text-[#5D6788] mt-4">
                    Hubungi Admin bila ambang Dosen perlu diubah.
                </p>
            </aside>
        </div>
    </div>
</section>