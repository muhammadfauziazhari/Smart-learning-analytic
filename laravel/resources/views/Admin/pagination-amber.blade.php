@if ($paginator->hasPages())
    <nav role="navigation" aria-label="Pagination Navigation" class="flex flex-wrap items-center justify-between gap-3">
        <p class="text-xs text-slate-500">
            Menampilkan <span class="font-semibold text-slate-700">{{ $paginator->firstItem() }}</span>
            sampai <span class="font-semibold text-slate-700">{{ $paginator->lastItem() }}</span>
            dari <span class="font-semibold text-slate-700">{{ $paginator->total() }}</span> {{ $paginationLabel ?? 'data' }}
        </p>

        <div class="flex items-center gap-1">
            @if ($paginator->onFirstPage())
                <span aria-disabled="true" class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-amber-100 bg-amber-50 text-amber-200">
                    <i class="fa-solid fa-chevron-left text-[10px]" aria-hidden="true"></i>
                    <span class="sr-only">Sebelumnya</span>
                </span>
            @else
                <a href="{{ $paginator->previousPageUrl() }}" rel="prev" aria-label="Halaman sebelumnya"
                    class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-amber-200 bg-white text-amber-700 transition-colors hover:bg-amber-50 focus:outline-none focus:ring-2 focus:ring-amber-300">
                    <i class="fa-solid fa-chevron-left text-[10px]" aria-hidden="true"></i>
                </a>
            @endif

            @foreach ($elements as $element)
                @if (is_string($element))
                    <span aria-disabled="true" class="inline-flex h-9 min-w-9 items-center justify-center px-2 text-sm text-slate-400">
                        {{ $element }}
                    </span>
                @endif

                @if (is_array($element))
                    @foreach ($element as $page => $url)
                        @if ($page == $paginator->currentPage())
                            <span aria-current="page" class="inline-flex h-9 min-w-9 items-center justify-center rounded-lg border border-amber-400 bg-amber-400 px-2 text-sm font-bold text-[#0B1B3D] shadow-sm">
                                {{ $page }}
                            </span>
                        @else
                            <a href="{{ $url }}" aria-label="Ke halaman {{ $page }}"
                                class="inline-flex h-9 min-w-9 items-center justify-center rounded-lg border border-amber-200 bg-white px-2 text-sm font-medium text-slate-600 transition-colors hover:border-amber-400 hover:bg-amber-50 hover:text-amber-800 focus:outline-none focus:ring-2 focus:ring-amber-300">
                                {{ $page }}
                            </a>
                        @endif
                    @endforeach
                @endif
            @endforeach

            @if ($paginator->hasMorePages())
                <a href="{{ $paginator->nextPageUrl() }}" rel="next" aria-label="Halaman berikutnya"
                    class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-amber-200 bg-white text-amber-700 transition-colors hover:bg-amber-50 focus:outline-none focus:ring-2 focus:ring-amber-300">
                    <i class="fa-solid fa-chevron-right text-[10px]" aria-hidden="true"></i>
                </a>
            @else
                <span aria-disabled="true" class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-amber-100 bg-amber-50 text-amber-200">
                    <i class="fa-solid fa-chevron-right text-[10px]" aria-hidden="true"></i>
                    <span class="sr-only">Berikutnya</span>
                </span>
            @endif
        </div>
    </nav>
@endif
