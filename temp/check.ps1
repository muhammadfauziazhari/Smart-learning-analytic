$path = "resources/views/Kaprodi/Dashboard.blade.php"
$content = Get-Content $path -Raw
$old = @"
    <div id="content-dosen" @class(['tab-content space-y-6', 'hidden' => ($tabAktif ?? 'dashboard') !== 'dosen'])>
        <div><h2 class="text-xl font-bold text-navy">Dosen Program Studi</h2><p class="text-xs text-slate-500 mt-0.5">Pemantauan aktivitas dosen tanpa hak mengubah nilai atau aktivitas pembelajaran.</p></div>
        <div class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-x-auto">
            <table class="w-full text-sm"><thead class="bg-slate-50 text-left text-xs uppercase tracking-wider text-slate-500"><tr><th class="px-5 py-3">Nomor induk</th><th class="px-5 py-3">Nama</th><th class="px-5 py-3">Email</th><th class="px-5 py-3">Kelas diajar</th><th class="px-5 py-3">Status data</th></tr></thead><tbody class="divide-y divide-slate-100">
            @forelse (`$kaprodiData['dosen'] as `$dosen)
                <tr><td class="px-5 py-3 font-mono text-xs">{{ `$dosen->nomor_induk ?: '�?"' }}</td><td class="px-5 py-3 font-semibold text-navy">{{ `$dosen->nama }}</td><td class="px-5 py-3">{{ `$dosen->email }}</td><td class="px-5 py-3">{{ `$dosen->kelasDiampu->count() }}</td><td class="px-5 py-3 text-slate-500">Log aktivitas dipantau dari data impor.</td></tr>
            @empty
                <tr><td colspan="5" class="px-5 py-8 text-center text-slate-500">Belum ada data dosen pada program studi ini.</td></tr>
            @endforelse
            </tbody></table>
        </div>
    </div>
"@
if (-not $content.Contains($old)) { Write-Output "NOT FOUND"; exit 1 }
Write-Output "FOUND"
