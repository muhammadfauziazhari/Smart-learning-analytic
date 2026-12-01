<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | EduTrack</title>

    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>

    <!-- Plus Jakarta Sans -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <!-- Font Awesome -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">

    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        navy: '#0F1939',
                        blue: {
                            DEFAULT: '#16458F',
                            50: '#eff6ff',
                            100: '#dbeafe',
                            200: '#bfdbfe',
                            300: '#93c5fd',
                            400: '#60a5fa',
                            500: '#3b82f6',
                            700: '#1d4ed8',
                            800: '#1e40af',
                            900: '#1e3a8a',
                        },
                        gold: '#F4B544',
                        cream: '#F8F7F5',
                        softblue: '#E8F0FD'
                    },
                    fontFamily: {
                        jakarta: ['"Plus Jakarta Sans"', 'sans-serif'],
                        sans: ['"Plus Jakarta Sans"', 'sans-serif']
                    }
                }
            }
        }
    </script>

    <style>
        * {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        body {
            margin: 0;
            background: #F8F7F5;
        }

        .left-panel {
            background:
                radial-gradient(circle at 100% 75%, rgba(38, 66, 139, .55), transparent 40%),
                linear-gradient(145deg, #0F1939 0%, #102750 100%);
        }

        .right-panel {
            background:
                radial-gradient(ellipse at 100% 0%, rgba(224, 235, 255, .65), transparent 35%),
                radial-gradient(ellipse at 0% 100%, rgba(255, 236, 203, .35), transparent 30%),
                #FAF9F7;
        }

        .input-field {
            transition: all .25s ease;
        }

        .input-field:focus-within {
            border-color: #557DC4;
            box-shadow: 0 0 0 3px rgba(85, 125, 196, .12);
        }

        .login-btn {
            transition: all .25s ease;
        }

        .login-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(22, 69, 143, .25);
        }

        .login-btn:active {
            transform: scale(.99);
        }

        .floating {
            animation: floating 4s ease-in-out infinite;
        }

        @keyframes floating {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-8px); }
        }

        .decoration {
            pointer-events: none;
            position: absolute;
            border-radius: 50%;
            filter: blur(1px);
        }
    </style>
</head>

<body class="font-jakarta">

<div class="min-h-screen flex flex-col lg:flex-row">

    <!-- ================================= -->
    <!-- LEFT PANEL -->
    <!-- ================================= -->

    <section class="left-panel relative w-full lg:w-1/2 min-h-[620px] lg:min-h-screen
                    px-7 sm:px-12 lg:px-16 py-10 overflow-hidden flex flex-col">

        <!-- Background Decorations -->
        <div class="absolute -top-32 -right-24 w-96 h-96 rounded-full
                    border border-white/5"></div>

        <div class="absolute top-1/4 -right-20 w-80 h-80 rounded-full
                    border border-white/5"></div>

        <div class="absolute bottom-0 -left-24 w-80 h-80 rounded-full
                    bg-blue-900/20 blur-3xl"></div>

        <div class="absolute bottom-16 left-8 grid grid-cols-5 gap-3 opacity-20">
            @for($i = 0; $i < 25; $i++)
                <div class="w-1 h-1 bg-blue-400 rounded-full"></div>
            @endfor
        </div>

        <!-- Logo -->
        <div class="relative z-10 flex items-center gap-4">

            <div class="w-14 h-14 rounded-2xl bg-gold flex items-center justify-center
                        shadow-lg shadow-yellow-500/20">
                <i class="fas fa-graduation-cap text-navy text-2xl"></i>
            </div>

            <div>
                <h1 class="text-2xl font-extrabold tracking-tight text-white">
                    Edu<span class="text-gold">Track</span>
                </h1>

                <p class="text-sm text-blue-200/80 tracking-wide">
                    Smart Learning Analytics
                </p>
            </div>

        </div>

        <!-- Hero Text -->
        <div class="relative z-10 mt-20 lg:mt-24 max-w-xl">

            <h2 class="text-3xl sm:text-4xl lg:text-[42px]
                       leading-tight font-extrabold text-white tracking-tight">

                Pantau, Pahami,
                <br>
                Tingkatkan
                <span class="text-gold">Pembelajaran</span>

            </h2>

            <p class="mt-5 text-base sm:text-lg leading-relaxed
                      text-blue-100/80 max-w-xl">

                EduTrack membantu perguruan tinggi mengelola data
                pembelajaran dan menganalisis aktivitas mahasiswa
                secara real-time.

            </p>

        </div>

        <!-- Dashboard Illustration -->
        <div class="relative z-10 mt-16 lg:mt-16 max-w-xl mx-auto w-full">

            <!-- Floating Badge -->
            <div class="absolute -top-9 right-0 sm:right-2 z-20
                        bg-gold text-navy rounded-full px-5 py-3
                        shadow-xl rotate-6 flex items-center gap-2 floating">

                <i class="fas fa-bolt"></i>

                <span class="text-xs sm:text-sm font-bold">
                    Real-time Analytics
                </span>

            </div>

            <!-- Dashboard Card -->
            <div class="rounded-3xl border border-blue-300/20
                        bg-[#172D53]/80 backdrop-blur-xl
                        p-4 sm:p-5 shadow-2xl shadow-black/20">

                <!-- Window Header -->
                <div class="flex items-center gap-2 mb-5">

                    <div class="w-3 h-3 rounded-full bg-rose-500"></div>
                    <div class="w-3 h-3 rounded-full bg-yellow-400"></div>
                    <div class="w-3 h-3 rounded-full bg-emerald-500"></div>

                    <div class="ml-2 w-24 h-2.5 bg-slate-500/30 rounded-full"></div>

                </div>

                <!-- Analytics Content -->
                <div class="grid grid-cols-3 gap-3">

                    <!-- Chart -->
                    <div class="col-span-2 rounded-2xl border border-blue-300/10
                                bg-[#20365B] p-4">

                        <div class="w-16 h-2.5 rounded-full bg-slate-400/60 mb-3"></div>

                        <svg viewBox="0 0 300 120"
                             class="w-full h-32"
                             fill="none">

                            <path d="M5 100 C50 55 75 60 110 78
                                     S175 85 210 35
                                     S265 15 295 60"
                                  stroke="#6686E9"
                                  stroke-width="6"
                                  stroke-linecap="round"/>

                            <circle cx="110" cy="78" r="7" fill="#F4B544"/>
                            <circle cx="210" cy="35" r="6" fill="#6686E9"/>

                        </svg>

                    </div>

                    <!-- Statistic -->
                    <div class="rounded-2xl border border-blue-300/10
                                bg-[#20365B] p-4">

                        <div class="w-12 h-2.5 rounded-full bg-slate-400/60 mb-5"></div>

                        <h3 class="text-2xl font-extrabold text-gold">
                            98.4%
                        </h3>

                        <p class="text-xs text-blue-200 mt-1">
                            Tingkat Aktivitas Mahasiswa
                        </p>

                        <div class="mt-3 space-y-2">
                            <div class="h-1.5 w-full rounded-full bg-slate-500/40"></div>
                            <div class="h-1.5 w-4/5 rounded-full bg-slate-500/40"></div>
                            <div class="h-1.5 w-3/5 rounded-full bg-slate-500/40"></div>
                        </div>

                    </div>

                </div>

                <!-- Bottom Analytics -->
                <div class="mt-3 rounded-2xl border border-blue-300/10
                            bg-[#20365B] p-4 flex items-center gap-3">

                    <div class="w-9 h-9 rounded-xl bg-blue-500/20
                                flex items-center justify-center">

                        <i class="fas fa-chart-pie text-blue-400"></i>

                    </div>

                    <div class="w-1/2 h-2.5 bg-slate-400/50 rounded-full"></div>

                    <div class="ml-auto w-14 h-2.5 bg-gold/80 rounded-full"></div>

                </div>

            </div>

        </div>

        <!-- Feature Information -->
        <div class="relative z-10 mt-10 lg:mt-8 grid grid-cols-3
                    gap-3 sm:gap-5 max-w-xl mx-auto w-full">

            <div class="flex items-center gap-2">

                <i class="fas fa-chart-simple text-blue-400 text-2xl"></i>

                <p class="text-xs sm:text-sm text-blue-100/80 leading-tight">
                    Analitik<br>Mendalam
                </p>

            </div>

            <div class="flex items-center gap-2 border-x border-blue-300/20
                        px-3 sm:px-5">

                <i class="fas fa-shield-halved text-blue-400 text-2xl"></i>

                <p class="text-xs sm:text-sm text-blue-100/80 leading-tight">
                    Data Aman<br>& Terpercaya
                </p>

            </div>

            <div class="flex items-center gap-2">

                <i class="fas fa-bolt text-blue-400 text-2xl"></i>

                <p class="text-xs sm:text-sm text-blue-100/80 leading-tight">
                    Akses Cepat<br>& Mudah
                </p>

            </div>

        </div>

    </section>


    <!-- ================================= -->
    <!-- RIGHT PANEL -->
    <!-- ================================= -->

    <section class="right-panel relative w-full lg:w-1/2 min-h-screen
                    overflow-hidden flex items-center justify-center
                    px-6 sm:px-12 py-16 lg:py-12">

        <!-- Decorative Background -->
        <div class="decoration w-72 h-72 bg-blue-100/50
                    -top-20 -right-20"></div>

        <div class="decoration w-64 h-64 bg-orange-100/40
                    bottom-0 right-0"></div>

        <!-- Graduation Cap Decoration -->
        <div class="absolute top-10 right-10 sm:top-12 sm:right-14
                    text-blue-200/50 text-7xl sm:text-8xl">

            <i class="fas fa-graduation-cap"></i>

        </div>

        <!-- Form Container -->
        <div class="relative z-10 w-full max-w-lg">

            <!-- Welcome Heading -->
            <div class="mb-9">

                <div class="inline-flex items-center gap-2 px-3 py-1.5
                            bg-blue-50 border border-blue-100
                            rounded-full mb-5">

                    <span class="w-2 h-2 rounded-full bg-gold"></span>

                    <span class="text-xs font-semibold text-blue-700">
                        Learning Analytics Platform
                    </span>

                </div>

                <h2 class="text-3xl sm:text-4xl font-extrabold
                           text-navy tracking-tight">

                    Selamat Datang!

                </h2>

                <p class="mt-2 text-sm sm:text-base text-slate-500">
                    Silakan login untuk melanjutkan ke dashboard.
                </p>

            </div>

            @if (session('status'))
                <div class="mb-6 p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm font-medium">
                    {{ session('status') }}
                </div>
            @endif

            @if ($errors->any() && !$errors->has('email') && !$errors->has('password'))
                <div class="mb-6 p-4 rounded-2xl bg-red-50 border border-red-200 text-red-700 text-sm font-medium">
                    <ul class="list-disc list-inside space-y-1">
                        @foreach ($errors->all() as $error)
                            <li>{{ $error }}</li>
                        @endforeach
                    </ul>
                </div>
            @endif

            <!-- Login Form -->
            <form action="{{ route('login') }}" method="POST" class="space-y-6">

                @csrf

                <!-- Email -->
                <div>

                    <label for="email"
                           class="block text-sm font-bold
                                  text-slate-700 mb-2">

                        EMAIL / USERNAME

                    </label>

                    <div class="input-field flex items-center gap-4
                                bg-softblue border border-blue-100
                                rounded-2xl px-5 h-[60px]">

                        <i class="fas fa-user text-slate-400"></i>

                        <input
                            type="text"
                            name="email"
                            id="email"
                            value="{{ old('email') }}"
                            placeholder="Masukkan email atau username"
                            required
                            autocomplete="username"
                            class="w-full bg-transparent outline-none
                                   text-sm text-navy placeholder:text-slate-400">

                    </div>

                    @error('email')
                        <p class="text-red-500 text-xs mt-2">
                            {{ $message }}
                        </p>
                    @enderror

                </div>


                <!-- Password -->
                <div>

                    <label for="password"
                           class="block text-sm font-bold
                                  text-slate-700 mb-2">

                        PASSWORD

                    </label>

                    <div class="input-field flex items-center gap-4
                                bg-softblue border border-blue-100
                                rounded-2xl px-5 h-[60px]">

                        <i class="fas fa-lock text-slate-400"></i>

                        <input
                            type="password"
                            name="password"
                            id="password"
                            placeholder="Masukkan password"
                            required
                            autocomplete="current-password"
                            class="w-full bg-transparent outline-none
                                   text-sm text-navy placeholder:text-slate-400">

                        <button type="button"
                                onclick="togglePassword()"
                                class="text-slate-400 hover:text-blue-700
                                       transition-colors">

                            <i id="eyeIcon" class="fas fa-eye"></i>

                        </button>

                    </div>

                    @error('password')
                        <p class="text-red-500 text-xs mt-2">
                            {{ $message }}
                        </p>
                    @enderror

                </div>


                <!-- Remember & Forgot Password -->
                <div class="flex items-center justify-between">

                    <label class="flex items-center gap-2.5 cursor-pointer">

                        <input
                            type="checkbox"
                            name="remember"
                            class="w-5 h-5 rounded accent-blue-700
                                   border-slate-300 cursor-pointer">

                        <span class="text-sm text-slate-600">
                            Ingat saya
                        </span>

                    </label>

                    <a href="#"
                       class="text-sm font-bold text-blue
                              hover:text-blue-800 transition-colors">

                        Lupa password?

                    </a>

                </div>


                <!-- Login Button -->
                <button type="submit"
                        class="login-btn w-full h-14 rounded-2xl
                               bg-blue text-white font-bold
                               flex items-center justify-center gap-3
                               shadow-lg shadow-blue-900/15">

                    Login

                    <i class="fas fa-arrow-right"></i>

                </button>

            </form>


            <!-- Information Banner -->
            <div class="mt-8 rounded-2xl bg-slate-100/90
                        border border-slate-200/70 p-5
                        flex items-center gap-4">

                <div class="flex-shrink-0 w-14 h-14 rounded-full
                            bg-orange-100 flex items-center justify-center">

                    <i class="fas fa-lightbulb text-gold text-2xl"></i>

                </div>

                <div class="w-px h-12 bg-slate-300"></div>

                <p class="text-xs sm:text-sm leading-relaxed
                          text-navy font-medium">

                    Akses data pembelajaran dengan lebih mudah
                    untuk mendukung pendidikan yang lebih baik.

                </p>

            </div>


            <!-- Bottom Copyright -->
            <div class="mt-10 text-center">

                <p class="text-xs text-slate-400">
                    &copy; {{ date('Y') }} EduTrack – Smart Learning Analytics
                </p>

            </div>

        </div>


        <!-- ================================= -->
        <!-- BOOK & LAPTOP ILLUSTRATION -->
        <!-- ================================= -->

        <div class="hidden xl:block absolute bottom-5 left-0
                    w-60 pointer-events-none floating">

            <svg viewBox="0 0 280 220" fill="none"
                 xmlns="http://www.w3.org/2000/svg">

                <!-- Decorative Leaves -->
                <path d="M15 145 C-5 90 30 75 55 95 C60 120 40 140 15 145Z"
                      fill="#DCE9FF"/>

                <path d="M30 160 C20 105 65 95 80 120 C75 145 50 155 30 160Z"
                      fill="#C8DCFF"/>

                <path d="M52 170 C55 125 95 125 105 145 C95 170 75 178 52 170Z"
                      fill="#E9D6B9"/>

                <!-- Bottom Book -->
                <path d="M35 170 L205 170 L255 185 L80 203
                         Q65 205 52 196Z"
                      fill="#E8BD73"/>

                <path d="M80 203 L255 185 L255 197
                         Q255 205 245 207 L75 219
                         Q60 220 52 211Z"
                      fill="#F4E7D0"/>

                <path d="M35 170 Q45 162 60 165 L205 170
                         L255 185 L80 203 Q65 205 52 196Z"
                      fill="#244C91"/>

                <!-- Top Book -->
                <path d="M35 142 L190 137 L235 153
                         L75 170 Q60 172 48 165Z"
                      fill="#416DB4"/>

                <path d="M75 170 L235 153 L235 166
                         Q235 174 224 175 L70 191
                         Q58 192 48 182Z"
                      fill="#F6EBD8"/>

                <path d="M35 142 L190 137 L235 153
                         L75 170 Q60 172 48 165Z"
                      fill="#305A9D"/>

                <!-- Laptop Screen -->
                <path d="M75 55 Q75 48 83 48
                         L185 48 Q193 48 194 57
                         L204 135 L88 145Z"
                      fill="#1B3568"/>

                <path d="M84 57 L185 57 L193 127
                         L94 136Z"
                      fill="#7198DA"/>

                <!-- Laptop Logo -->
                <path d="M123 83 L144 78 L164 84
                         L144 91Z"
                      fill="#244B8D"/>

                <path d="M130 87 L132 99 L144 104
                         L156 98 L157 86"
                      stroke="#244B8D" stroke-width="4"
                      stroke-linejoin="round"/>

                <!-- Laptop Base -->
                <path d="M75 139 L204 129 L246 151
                         Q250 154 244 157 L119 175
                         Q109 177 101 171 L75 153
                         Q68 147 75 139Z"
                      fill="#244C91"/>

                <path d="M118 148 L177 143 L191 149
                         L132 155Z"
                      fill="#416DB4"/>

            </svg>

        </div>

    </section>

</div>


<!-- ================================= -->
<!-- JAVASCRIPT -->
<!-- ================================= -->

<script>

    function togglePassword() {

        const password = document.getElementById('password');
        const eyeIcon = document.getElementById('eyeIcon');

        if (password.type === 'password') {

            password.type = 'text';

            eyeIcon.classList.remove('fa-eye');
            eyeIcon.classList.add('fa-eye-slash');

        } else {

            password.type = 'password';

            eyeIcon.classList.remove('fa-eye-slash');
            eyeIcon.classList.add('fa-eye');

        }

    }

</script>

</body>
</html>
