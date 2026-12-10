{{-- Layout halaman Admin --}}
@extends('layouts.base')

@section('sidebar')
    {{-- Halaman bisa menandai menu aktif lain lewat @section('sidebar-active', 'uploadlog') --}}
    @php
        $sidebarActive = request()->routeIs('admin.logs.*')
            ? 'uploadlog'
            : trim($__env->yieldContent('sidebar-active', 'dashboard'));
    @endphp
    <x-admin.sidebar :active="$sidebarActive" />
@endsection