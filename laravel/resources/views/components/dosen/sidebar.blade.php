@props([
    'active' => 'dashboard',
])

@php
    // Setiap menu id harus punya view terkait di resources/views/Dosen
    //   dashboard          -> Dosen/Dashboard.blade.php
    //   pengumpulan-tugas  -> Dosen/PengumpulanTugas.blade.php
    //   keaktifan          -> Dosen/Keaktifan.blade.php
    //   ews                -> Dosen/Ews.blade.php
    //   tindak-lanjut      -> Dosen/TindakLanjut.blade.php
    //   settings           -> Dosen/Settings.blade.php
    $menus = [
        ['id' => 'dashboard', 'title' => 'Dashboard', 'label' => 'Dashboard', 'icon' => 'fa-house-chimney'],
        ['id' => 'pengumpulan-tugas', 'title' => 'Pengumpulan Tugas', 'label' => 'Pengumpulan Tugas', 'icon' => 'fa-folder-open'],
        ['id' => 'keaktifan', 'title' => 'Keaktifan Mahasiswa', 'label' => 'Keaktifan Mahasiswa', 'icon' => 'fa-chart-line'],
        ['id' => 'ews', 'title' => 'Early Warning System', 'label' => 'EWS', 'icon' => 'fa-triangle-exclamation'],
        ['id' => 'tindak-lanjut', 'title' => 'Tindak Lanjut', 'label' => 'Tindak Lanjut', 'icon' => 'fa-clipboard-check'],
        ['id' => 'settings', 'title' => 'Pengaturan', 'label' => 'Pengaturan', 'icon' => 'fa-gear'],
    ];
@endphp

{{--
    Kelas bg-indigo-600 / text-white sengaja tetap dipakai sebagai penanda
    menu aktif, karena tab-switcher (JS) kemungkinan menukar kelas itu.
    Warnanya ditimpa lewat <style> di bawah menjadi amber sesuai desain,
    jadi JS tidak perlu diubah.
--}}
<style>
    #sidebar .nav-item.bg-indigo-600 {
        background-image: linear-gradient(135deg, #EBA83A 0%, #D8942A 100%);
        color: #0B1B3D;
        box-shadow: 0 8px 20px -8px rgba(235, 168, 58, .55);
    }
    #sidebar .nav-item:not(.bg-indigo-600) {
        color: #CBD5E1;
    }
    #sidebar .nav-item:not(.bg-indigo-600):hover {
        background-color: rgba(255, 255, 255, .07);
        color: #fff;
    }
</style>

<aside id="sidebar" class="w-64 bg-navy flex flex-col transition-all duration-300 z-30 lg:m-3 lg:rounded-2xl shadow-xl">

    <!-- Sidebar Header / Logo -->
    <div class="h-20 flex items-center px-6">
        <div class="flex items-center space-x-3">
            <div class="w-10 h-10 rounded-xl bg-amber flex items-center justify-center text-navy shadow-lg shadow-amber/20">
                <i class="fa-solid fa-graduation-cap text-lg"></i>
            </div>
            <div class="sidebar-text leading-none">
                <span class="block font-extrabold text-xl tracking-tight text-white">
                    Edu<span class="text-amber">Track</span>
                </span>
                <span class="block text-[10px] text-slate-400 mt-1">Smart Learning Analytics</span>
            </div>
        </div>
    </div>

    <!-- Navigation Menu -->
    <nav class="flex-1 px-4 py-4 space-y-1.5 overflow-y-auto">
        @foreach ($menus as $menu)
            <button type="button"
                onclick="switchTab('{{ $menu['id'] }}')"
                data-target="{{ $menu['id'] }}"
                data-title="{{ $menu['title'] }}"
                @class([
                    'nav-item w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all duration-200',
                    'bg-indigo-600 text-white' => $menu['id'] === $active,
                    'text-slate-400 hover:text-white hover:bg-white/10' => $menu['id'] !== $active,
                ])>
                <i class="fa-solid {{ $menu['icon'] }} w-5 text-center"></i>
                <span class="sidebar-text">{{ $menu['label'] }}</span>
            </button>
        @endforeach
    </nav>


</aside>
