import os
import re
import shutil
import sys
import threading
import time
import unicodedata
from colorama import Fore, init

init(autoreset=True)

KONTAK_ADMIN = "0818-0844-2098"
_ANIM_LOCK = threading.Lock()


def bersihkan_layar():
    from bg_state import BG_STATE
    if threading.current_thread().name == "AutoPostWorker" and not BG_STATE.get("layar_auto", True):
        return
    sys.stdout.write("\033[H\033[2J\033[3J")
    sys.stdout.flush()


def bersihkan_konten():
    esc = chr(27)
    sys.stdout.write(f"{esc}[13;1H{esc}[J")
    sys.stdout.flush()


def _render_baris_art(fase=0.0):
    esc = chr(27)
    baris_art = [
        "   _____  ______ _______ ____  _   _  _____      ",
        "  |  __ \\|  ____|__   __/ __ \\| \\ | |/ ____|     ",
        "  | |__) | |__     | | | |  | |  \\| | |  __      ",
        "  |  ___/|  __|    | | | |  | | . ` | | |_ |     ",
        "  | |    | |____   | | | |__| | |\\  | |__| |     ",
        "  |_|    |______|  |_|  \\____/|_| \\_|\\_____|     ",
    ]
    titik = [
        (50, 225, 80),
        (165, 235, 50),
        (250, 210, 40),
        (255, 130, 45),
        (240, 75, 75),
    ]
    n_titik = len(titik) - 1
    hasil = []
    for r_idx, baris in enumerate(baris_art):
        segmen = []
        for c_idx, ch in enumerate(baris):
            if ch == " ":
                segmen.append(" ")
            else:
                pos = (r_idx / 5.0) * 0.85 + (c_idx / 48.0) * 0.15
                t = min(max(pos, 0.0), 0.9999)
                seg = t * n_titik
                i = int(seg)
                f = seg - i
                (r1, g1, b1), (r2, g2, b2) = titik[i], titik[i + 1]
                r = int(r1 + (r2 - r1) * f)
                g = int(g1 + (g2 - g1) * f)
                b = int(b1 + (b2 - b1) * f)
                segmen.append(f"{esc}[1;38;2;{r};{g};{b}m{ch}")
        hasil.append(f"{Fore.CYAN}║ {''.join(segmen)}{esc}[0m{Fore.CYAN}║")
    return hasil


def _bangun_teks_header(fase=0.0):
    esc = chr(27)
    buf = [f"{Fore.CYAN}╔══════════════════════════════════════════════════╗{esc}[K"]
    for b in _render_baris_art(fase):
        buf.append(b + f"{esc}[K")
    buf.append(f"{Fore.CYAN}╠══════════════════════════════════════════════════╣{esc}[K")
    buf.append(f"{Fore.CYAN}║ {Fore.LIGHTGREEN_EX}Author: Petong (Multi-Token Edition)            {Fore.CYAN} ║")
    buf.append(f"{Fore.CYAN}║ {Fore.LIGHTCYAN_EX}Kontak Admin : {Fore.WHITE}{KONTAK_ADMIN[:33]:<33}{Fore.CYAN} ║")
    buf.append(f"{Fore.CYAN}║ {Fore.LIGHTRED_EX}PERINGATAN : TIDAK UNTUK DI PERJUAL-BELIKAN     {Fore.CYAN} ║")
    buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[K")
    return chr(10).join(buf)


def hentikan_animasi_banner():
    pass


def tampilkan_banner():
    esc = chr(27)
    nl = chr(10)
    header_str = _bangun_teks_header(0.0)
    try:
        from bg_state import BG_STATE
        is_aktif = BG_STATE.get("aktif", False)
    except Exception:
        is_aktif = False

    try:
        import json as _js_bn
        with open("config.json", "r", encoding="utf-8") as _fb:
            _cfg_bn = _js_bn.load(_fb)
            _jit_on = _cfg_bn.get("auto_jitter", True)
            _var_on = _cfg_bn.get("auto_variasi_pesan", True)
            _hps_on = _cfg_bn.get("hapus_pesan_lama", False)
    except Exception:
        _jit_on = True
        _var_on = True
        _hps_on = False

    _jit_lbl = f"{Fore.GREEN}ON " if _jit_on else f"{Fore.RED}OFF"
    _var_lbl = f"{Fore.GREEN}ON " if _var_on else f"{Fore.RED}OFF"
    _hps_lbl = f"{Fore.GREEN}ON " if _hps_on else f"{Fore.RED}OFF"

    if is_aktif:
        status_txt = f"{Fore.GREEN}● AKTIF    {Fore.WHITE}│🎲{_jit_lbl} {Fore.WHITE}│🔄{_var_lbl} {Fore.WHITE}│🗑️{_hps_lbl}"
    else:
        status_txt = f"{Fore.LIGHTRED_EX}● NONAKTIF {Fore.WHITE}│🎲{_jit_lbl} {Fore.WHITE}│🔄{_var_lbl} {Fore.WHITE}│🗑️{_hps_lbl}"

    bar_bg = (
        f"{Fore.CYAN}╔══════════════════════════════════════════════════╗{nl}"
        f"{Fore.CYAN}║ {Fore.WHITE}⚡ AUTO-POST: {status_txt}{esc}[52G{Fore.CYAN}║{nl}"
        f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{nl}"
    )

    with _ANIM_LOCK:
        sys.stdout.write(f"{esc}[1;1H{header_str}{nl}{esc}[13;1H{bar_bg}{esc}[16;1H")
        sys.stdout.flush()


def format_waktu(detik):
    jam, sisa = divmod(int(detik), 3600)
    menit, dtk = divmod(sisa, 60)
    hasil = [
        f"{jam} Jam" if jam else "",
        f"{menit} Menit" if menit else "",
        f"{dtk} Detik" if (dtk or not (jam or menit)) else "",
    ]
    return " ".join(filter(None, hasil))


def format_jam_menit_detik(detik):
    if detik <= 0:
        return "00:00:00"
    jam, sisa = divmod(int(detik), 3600)
    menit, dtk = divmod(sisa, 60)
    return f"{jam:02d}:{menit:02d}:{dtk:02d}"


def _lebar_vis_antrean(teks):
    bersih = re.sub(r'\033\[[0-9;]*[mGK]', '', teks)
    w = 0
    for ch in bersih:
        if unicodedata.combining(ch) or ch == '\ufe0f':
            continue
        if ord(ch) >= 0x1F300 or unicodedata.east_asian_width(ch) in ('W', 'F'):
            w += 2
        else:
            w += 1
    return w


def _potong_vis_antrean(teks, maks_lebar):
    hasil = ""
    w = 0
    for ch in teks:
        if unicodedata.combining(ch) or ch == '\ufe0f':
            hasil += ch
            continue
        cw = 2 if (ord(ch) >= 0x1F300 or unicodedata.east_asian_width(ch) in ('W', 'F')) else 1
        if w + cw > maks_lebar:
            break
        hasil += ch
        w += cw
    return hasil


def _tambah_emoji_file(nama):
    s = str(nama or "").strip()
    if not s:
        return s
    if ord(s[0]) > 0x2500:
        return s
    low = s.lower()
    peta = [
        ("advertis","📢"),("high-class","💎"),("guild","🏰"),("annual","🎉"),("monthly","🗓️"),
        ("general","🛍️"),("cloth","👕"),("fish","🎣"),("rod","🎣"),("bait","🎣"),("build","🧱"),("farm","🌱"),
        ("cook","🍳"),("food","🍔"),("surg","💊"),("med","🩺"),("startopia","🚀"),("star","🛸"),("service","💼"),
        ("world","🌐"),("vip","🌟"),("supplier","👥"),("find","👥"),("bfg","💎"),("bbm","⛽"),("ssp","🌱"),
        ("rsp","🥗"),("auction","🏷️"),("growtoken","🪙"),("rare","👑"),("subscript","💄"),("iot","🔮"),
        ("legend","🦉"),("unobtain","🧊"),("marvel","🧞"),("clash","🏆"),("daily","🤼"),("anomal","🪕"),
        ("winter","⛄"),("harvest","🌑"),("summer","🌞"),("cinco","🌮"),("patrick","🍀"),("equinox","🍃"),
        ("pineapple","🍍"),("lunar","🍡"),("anniv","🎂"),("halloween","🎃"),("valentine","💞"),("thanksgiv","🦃"),
        ("ubiweek","🛕"),("wildlife","🦓"),("garuda","🦅"),("grow4good","😇"),("balloon","🎈"),("assassin","🏹"),
        ("beach","🐚"),("ancestral","✨"),("blast","💥"),("consum","🍅"),("crime","🚔"),("crystal","🔮"),
        ("dungeon","🧙"),("gem","💎"),("growmoji","🙂"),("jammer","🚨"),("locke","❓"),("lock","🔐"),
        ("machine","🌈"),("mine","💣"),("comet","💫"),("fossil","🦴"),("geiger","📱"),("ghost","👻"),
        ("mutant","🦠"),("quest","🧭"),("tournament","🐊"),("voucher","🎯"),("wolf","🐺"),("zombie","🧟"),
        ("shoe","👠"),("boot","👢"),("hair","💈"),("hand","🔫"),("glove","🧤"),("back","🦋"),("neck","🧣"),
        ("face","🐼"),("pant","👖"),("ride","🐴"),("wing","🦋"),("pet","🧸"),("seed","🛒"),("block","🧱"),
        ("vend","🏪"),("hat","🎩"),("shirt","👕")
    ]
    for k, v in peta:
        if k in low:
            return f"{v}・{s}"
    return f"📌・{s}"

def cetak_daftar_status(channel_configs):
    esc = chr(27)
    sekarang = time.time()
    buf = [
        f"{Fore.CYAN}╔══════════════════════════════════════════════════╗",
        f"{Fore.CYAN}║ {Fore.YELLOW}📋 STATUS ANTREAN & CHANNEL AKTIF ({len(channel_configs)} CH){esc}[52G{Fore.CYAN}║",
        f"{Fore.CYAN}╠══════════════════════════════════════════════════╣",
    ]

    for ch_id, cfg in channel_configs.items():
        status = cfg.get("status", "siap")
        if status == "proses":
            tag = Fore.YELLOW + "[⟳]"
        elif status == "sukses":
            tag = Fore.LIGHTGREEN_EX + "[✓]"
        elif status == "gagal":
            tag = Fore.LIGHTRED_EX + "[✗]"
        else:
            tag = Fore.CYAN + "[•]"

        sisa = cfg["waktu_kirim_berikutnya"] - sekarang
        sisa_limit_dc = cfg.get("waktu_limit_dc", 0) - sekarang

        if status == "proses":
            info_jeda = Fore.YELLOW + "Mengirim..."
        elif sisa_limit_dc > 0:
            tag = Fore.LIGHTRED_EX + "[✗]" if status == "gagal" else Fore.LIGHTGREEN_EX + "[✓]"
            info_jeda = Fore.LIGHTRED_EX + f"Limit DC: {format_jam_menit_detik(sisa_limit_dc)}"
        elif sisa > 0:
            tag = Fore.LIGHTGREEN_EX + "[✓]"
            info_jeda = Fore.LIGHTGREEN_EX + f"Jeda: {format_jam_menit_detik(sisa)}"
        else:
            tag = Fore.CYAN + "[•]"
            info_jeda = Fore.CYAN + "Siap Kirim"

        _raw_fn = cfg["nama_file"]
        _m_tk = re.search(r"_tk(\d+)\.txt$", _raw_fn)
        _warna_fn = Fore.LIGHTYELLOW_EX if _m_tk else Fore.LIGHTGREEN_EX
        _pref_tk = f"[T{_m_tk.group(1)}] " if _m_tk else ""
        nama_bersih = _pref_tk + _tambah_emoji_file(re.sub(r"_tk\d+\.txt$", "", _raw_fn).replace(".txt", ""))
        maks_nama = max(10, 42 - _lebar_vis_antrean(info_jeda))
        nama_rapi = _potong_vis_antrean(nama_bersih, maks_nama)
        if cfg.get("token_mati"):
            _alasan_m = cfg.get("alasan_mati", "")
            if "Bot" in _alasan_m:
                tag = f"{Fore.LIGHTRED_EX}[✗]"
                _warna_fn = Fore.LIGHTRED_EX
                info_jeda = f"{Fore.LIGHTRED_EX}Stop: Bot Mod"
            elif "Muted" in _alasan_m:
                tag = f"{Fore.YELLOW}[✗]"
                _warna_fn = Fore.YELLOW
                info_jeda = f"{Fore.YELLOW}Stop: 403 Mute"
            else:
                tag = f"{Fore.RED}[MATI]"
                _warna_fn = Fore.RED
                info_jeda = f"{_warna_fn}{_alasan_m}" if _alasan_m else f"{Fore.RED}Token #{cfg.get('nomor_token', '?')} Mati"
        kiri = f"{tag} {_warna_fn}{nama_rapi}"
        spasi = " " * max(1, 48 - _lebar_vis_antrean(kiri) - _lebar_vis_antrean(info_jeda))
        buf.append(f"{Fore.CYAN}║ {kiri}{spasi}{info_jeda}{esc}[52G{Fore.CYAN}║")

    buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")
    print("\n".join(buf) + "\n", flush=True)



def _cek_tombol_bg():
    try:
        from bg_state import BG_STATE, baca_tombol_nonblock
        cmd = baca_tombol_nonblock()
        if cmd == "m":
            BG_STATE["layar_auto"] = False
            return "m"
        elif cmd == "q":
            BG_STATE["stop_event"].set()
            BG_STATE["layar_auto"] = False
            return "q"
        elif cmd == "l":
            return "l"
    except Exception:
        pass
    return None


def cetak_kotak_target(urutan_str, label, info_retry, ch_id, nomor_token):
    esc = chr(27)
    nama_potong = _potong_vis_antrean(f"{label}{info_retry}", 26)
    kiri = f"{Fore.YELLOW}🎯 {urutan_str} {Fore.WHITE}{nama_potong}"
    kanan = f"{Fore.CYAN}T#{nomor_token:02d}"
    spasi = " " * max(1, 48 - _lebar_vis_antrean(kiri) - _lebar_vis_antrean(kanan))
    print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    print(f"{Fore.CYAN}║ {kiri}{spasi}{kanan}{esc}[52G{Fore.CYAN}║")
    print(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢")
    print(f"{Fore.CYAN}║ {Fore.CYAN}Memulai proses pengiriman...{esc}[52G{Fore.CYAN}║")
    print(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢")
    print(f"{Fore.CYAN}║ {Fore.YELLOW}[M+Enter]{Fore.WHITE} Menu Utama    {Fore.RED}[0+Enter]{Fore.WHITE} Keluar Program {Fore.CYAN}║")
    print(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")
    print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    print(f"{Fore.CYAN}║ {Fore.GREEN}➤ Ketik [M] Menu / [0] Keluar: {' ' * 17}{Fore.CYAN} ║")
    sys.stdout.write(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[1A{esc}[34G")
    sys.stdout.flush()


def _cek_kunci_otomatis_utils():
    try:
        from lisensi import ambil_exp_timestamp
        exp_ts = ambil_exp_timestamp()
        if exp_ts and time.time() >= exp_ts:
            bersihkan_layar()
            tampilkan_banner()
            print(Fore.CYAN + "╔══════════════════════════════════════════════════╗")
            print(Fore.CYAN + "║ " + Fore.LIGHTRED_EX + "⛔ MASA SEWA HABIS - AUTO-POST DIHENTIKAN!       " + Fore.CYAN + "║")
            print(Fore.CYAN + "║ " + Fore.WHITE + "Silakan perpanjang voucher ke Admin.             " + Fore.CYAN + "║")
            print(Fore.CYAN + "╚══════════════════════════════════════════════════╝")
            os._exit(0)
    except ImportError:
        pass


def jeda_antar_channel_animasi(detik, channel_configs, hasil_notif=""):
    esc = chr(27)
    spinner = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    selesai = time.time() + detik
    idx = 0
    sys.stdout.write(f"\r{esc}[6A{esc}[3G{Fore.CYAN}Menunggu jeda antar-channel...{' '*17}{esc}[52G{Fore.CYAN}║{esc}[6B{esc}[34G")
    sys.stdout.flush()
    notif_bersih = re.sub(r'\033\[[0-9;]*[mGK]', '', hasil_notif).strip()
    is_gagal = "[GAGAL]" in notif_bersih or "LIMIT" in notif_bersih.upper()
    warna_notif = Fore.LIGHTRED_EX if is_gagal else Fore.LIGHTGREEN_EX
    ikon_notif = "✗" if is_gagal else "✓"
    ringkas_notif = notif_bersih.replace("[SUKSES]", "").replace("[GAGAL]", "").strip()
    ringkas_notif = re.sub(r'\s*Terkirim!.*$', '', ringkas_notif, flags=re.IGNORECASE).strip()
    ringkas_notif = re.sub(r'\s*\(Cooldown.*$', '', ringkas_notif, flags=re.IGNORECASE).strip()

    while time.time() < selesai:
        _cek_kunci_otomatis_utils()
        sisa = max(0, int(selesai - time.time()))
        sp = spinner[idx % len(spinner)]
        if ringkas_notif:
            sisa_ruang = max(8, 35 - len(str(sisa)))
            potong_n = _potong_vis_antrean(ringkas_notif, sisa_ruang)
            isi = f"{Fore.CYAN}{sp} Jeda {Fore.YELLOW}{sisa}d {Fore.WHITE}| {warna_notif}{ikon_notif} {potong_n}"
        else:
            isi = f"{Fore.CYAN}{sp} Jeda antar channel: {Fore.YELLOW}{sisa} detik"
        if _cek_tombol_bg():
            return
        try:
            from bg_state import BG_STATE
            ketik_skrg = BG_STATE.get("input_buf", "")
        except Exception:
            ketik_skrg = ""
        sisa_spasi_in = max(0, 17 - len(ketik_skrg))
        kol_in = min(50, 34 + len(ketik_skrg))
        sys.stdout.write(
            f"{esc}[5A\r{esc}[J{Fore.CYAN}║ {isi}{esc}[K{esc}[52G{Fore.CYAN}║\n"
            f"{Fore.CYAN}╟──────────────────────────────────────────────────╢\n"
            f"{Fore.CYAN}║ {Fore.YELLOW}[M+Enter]{Fore.WHITE} Menu Utama    {Fore.RED}[0+Enter]{Fore.WHITE} Keluar Program {Fore.CYAN}║\n"
            f"{Fore.CYAN}╚══════════════════════════════════════════════════╝\n"
            f"{Fore.CYAN}╔══════════════════════════════════════════════════╗\n"
            f"{Fore.CYAN}║ {Fore.GREEN}➤ Ketik [M] Menu / [0] Keluar: {Fore.WHITE}{ketik_skrg}{' ' * sisa_spasi_in}{Fore.CYAN} ║\n"
            f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[1A{esc}[{kol_in}G"
        )
        sys.stdout.flush()
        idx += 1
        time.sleep(0.25)


def _tampilkan_popup_log_gagal():
    import unicodedata
    try:
        from bg_state import pulihkan_mode_terminal, aktifkan_mode_ketik_langsung
        pulihkan_mode_terminal()
    except Exception:
        pass

    def _lebar_vis(teks):
        w = 0
        for ch in teks:
            if unicodedata.combining(ch):
                continue
            w += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
        return w

    def _bungkus_baris(teks, maks_w=46):
        hasil = []
        for paragraf in teks.splitlines() or [""]:
            baris_skrg = ""
            w_skrg = 0
            for kata in paragraf.split(" "):
                w_kata = _lebar_vis(kata)
                if w_kata > maks_w:
                    if baris_skrg:
                        hasil.append(baris_skrg)
                        baris_skrg = ""
                        w_skrg = 0
                    for ch in kata:
                        cw = 0 if unicodedata.combining(ch) else (2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1)
                        if w_skrg + cw > maks_w:
                            hasil.append(baris_skrg)
                            baris_skrg = ch
                            w_skrg = cw
                        else:
                            baris_skrg += ch
                            w_skrg += cw
                else:
                    spasi = 1 if baris_skrg else 0
                    if w_skrg + spasi + w_kata <= maks_w:
                        baris_skrg += (" " * spasi) + kata
                        w_skrg += spasi + w_kata
                    else:
                        hasil.append(baris_skrg)
                        baris_skrg = kata
                        w_skrg = w_kata
            hasil.append(baris_skrg)
        return hasil

    def _cetak_dalam_frame(teks, warna=Fore.WHITE, maks_w=48):
        pad = max(0, maks_w - _lebar_vis(teks))
        print(f"{Fore.CYAN}║ {warna}{teks}{' ' * pad} {Fore.CYAN}║")

    esc = chr(27)
    sys.stdout.write(f"{esc}[2J{esc}[3J{esc}[H")
    print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    _cetak_dalam_frame("📜 RIWAYAT LOG KEGAGALAN (log_gagal.txt)", Fore.YELLOW)
    print(f"{Fore.CYAN}╠══════════════════════════════════════════════════╣")

    if os.path.exists("log_gagal.txt"):
        baris = [x.strip() for x in open("log_gagal.txt", encoding="utf-8") if x.strip()]
        if baris:
            daftar = baris[-12:]
            for idx_b, b in enumerate(daftar):
                pecahan = _bungkus_baris(b, maks_w=46)
                for idx_p, p in enumerate(pecahan):
                    if idx_p == 0:
                        pad = max(0, 46 - _lebar_vis(p))
                        print(f"{Fore.CYAN}║ {Fore.LIGHTRED_EX}• {Fore.WHITE}{p}{' ' * pad} {Fore.CYAN}║")
                    else:
                        pad = max(0, 46 - _lebar_vis(p))
                        print(f"{Fore.CYAN}║   {Fore.LIGHTBLACK_EX}{p}{' ' * pad} {Fore.CYAN}║")
                if idx_b < len(daftar) - 1:
                    print(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢")
        else:
            _cetak_dalam_frame("✔ Tidak ada catatan kegagalan.", Fore.GREEN)
    else:
        _cetak_dalam_frame("✔ Belum ada file log_gagal.txt (Semua aman).", Fore.GREEN)

    print(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")
    print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    _cetak_dalam_frame("[Enter] Kembali  │  Ketik 'hapus' Bersihkan", Fore.YELLOW)
    print(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")

    prompt_txt = f"{Fore.CYAN}║ {Fore.GREEN}➤ Input: {Fore.WHITE}"
    print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    sys.stdout.write(f"{prompt_txt}{' ' * 39}{Fore.CYAN} ║\n╚══════════════════════════════════════════════════╝{esc}[1A{esc}[12G")
    sys.stdout.flush()
    pl = input().strip().lower()

    if pl == "hapus" and os.path.exists("log_gagal.txt"):
        open("log_gagal.txt", "w", encoding="utf-8").close()
        print(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
        _cetak_dalam_frame("✔ Log kegagalan berhasil dibersihkan!", Fore.GREEN)
        print(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")
        time.sleep(1.0)
    try:
        aktifkan_mode_ketik_langsung()
    except Exception:
        pass
    sys.stdout.write(f"{esc}[2J{esc}[3J{esc}[H")
    sys.stdout.flush()


def tampilkan_antrean_dan_tunggu(channel_configs, jadwal_terdekat):
    esc = chr(27)
    spinner = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    idx = 0
    last_size = shutil.get_terminal_size((52, 24))
    header_statis = _bangun_teks_header(0.0)

    sys.stdout.write(f"{esc}[2J{esc}[3J{esc}[H")
    sys.stdout.flush()

    while time.time() < jadwal_terdekat:
        _tombol = _cek_tombol_bg()
        if _tombol == "l":
            _tampilkan_popup_log_gagal()
            last_size = (0, 0)
            continue
        elif _tombol:
            return
        _cek_kunci_otomatis_utils()
        cur_size = shutil.get_terminal_size((52, 24))
        prefix_clear = ""
        if cur_size != last_size:
            last_size = cur_size
            prefix_clear = f"{esc}[2J{esc}[3J"

        sekarang = time.time()
        urutan = sorted(
            channel_configs.items(),
            key=lambda x: (
                2 if x[1].get("token_mati") else (1 if re.search(r"_tk\d+\.txt$", x[1].get("nama_file", "")) else 0),
                int(x[1].get("nomor_token", 0)) if (x[1].get("token_mati") or re.search(r"_tk\d+\.txt$", x[1].get("nama_file", ""))) else x[1]["waktu_kirim_berikutnya"],
                x[1]["waktu_kirim_berikutnya"],
                x[1].get("nama_file", "")
            )
        )
        sekarang = time.time()
        esc = chr(27)
        buf = [
            header_statis,
            f"{Fore.CYAN}╔══════════════════════════════════════════════════╗{esc}[K",
            f"{Fore.CYAN}║ {Fore.WHITE}📋 ANTREAN JADWAL (TERDEKAT -> TERLAMA){esc}[52G{Fore.CYAN}║{esc}[K",
            f"{Fore.CYAN}╠══════════════════════════════════════════════════╣{esc}[K",
        ]
        _sudah_bintang = False
        for i, (ch_id, cfg) in enumerate(urutan, start=1):
            sisa = cfg["waktu_kirim_berikutnya"] - sekarang
            sisa_limit_dc = cfg.get("waktu_limit_dc", 0) - sekarang
            _raw_fn = cfg["nama_file"]
            _m_tk = re.search(r"_tk(\d+)\.txt$", _raw_fn)
            _warna_fn = Fore.LIGHTYELLOW_EX if _m_tk else Fore.LIGHTGREEN_EX
            _pref_tk = f"[T{_m_tk.group(1)}] " if _m_tk else ""
            label = _pref_tk + _tambah_emoji_file(re.sub(r"_tk\d+\.txt$", "", _raw_fn).replace(".txt", ""))
            bintang = f"{Fore.YELLOW}*" if (not cfg.get("token_mati") and not _sudah_bintang) else " "
            if not cfg.get("token_mati") and not _sudah_bintang:
                _sudah_bintang = True

            if cfg.get("token_mati"):
                _am = cfg.get("alasan_mati", "")
                if "Bot" in _am:
                    _warna_fn = Fore.LIGHTRED_EX
                    status = f"{Fore.LIGHTRED_EX}Stop: Bot Mod"
                elif "Muted" in _am:
                    _warna_fn = Fore.YELLOW
                    status = f"{Fore.YELLOW}Stop: 403 Mute"
                else:
                    _warna_fn = Fore.RED
                    status = f"{Fore.RED}[TOKEN #{cfg.get('nomor_token', '?')} MATI]"
            elif sisa <= 0:
                status = f"{Fore.CYAN}SIAP KIRIM!{bintang}"
            elif sisa_limit_dc > 0:
                status = f"{Fore.RED}{format_jam_menit_detik(sisa_limit_dc)} Jeda DC{bintang}"
            else:
                status = f"{Fore.GREEN}{format_jam_menit_detik(sisa)} Jeda File{bintang}"

            maks_label = max(10, 42 - _lebar_vis_antrean(status))
            label_rapi = _potong_vis_antrean(label, maks_label)
            kiri = f"{Fore.CYAN}{i:02d}. {_warna_fn}{label_rapi}"
            spasi = " " * max(1, 48 - _lebar_vis_antrean(kiri) - _lebar_vis_antrean(status))
            buf.append(f"{Fore.CYAN}║ {kiri}{spasi}{status}{esc}[K{esc}[52G{Fore.CYAN}║{esc}[K")

        buf.append(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢{esc}[K")
        buf.append(
            f"{Fore.CYAN}║ {Fore.RED}Merah=Jeda DC  {Fore.GREEN}Hijau=Jeda File  {Fore.WHITE}*=Next{esc}[K{esc}[52G{Fore.CYAN}║{esc}[K"
        )
        try:
            from bg_state import BG_STATE
            ketik_skrg = BG_STATE.get("input_buf", "")
        except Exception:
            ketik_skrg = ""
        prompt_bg = f"➤ Ketik [M] Menu / [L] Log / [0] Keluar: {ketik_skrg}"
        sisa_bg = max(0, 48 - len(prompt_bg))
        buf.append(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢{esc}[K")
        buf.append(f"{Fore.CYAN}║ {Fore.YELLOW}[M]{Fore.WHITE} Menu  {Fore.CYAN}[L]{Fore.WHITE} Log Gagal  {Fore.RED}[0]{Fore.WHITE} Keluar Program{esc}[52G{Fore.CYAN}║{esc}[K")
        buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[K")
        buf.append(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗{esc}[K")
        buf.append(f"{Fore.CYAN}║ {Fore.GREEN}➤ Ketik [M] Menu / [L] Log / [0] Keluar: {Fore.WHITE}{ketik_skrg}{esc}[52G{Fore.CYAN}║{esc}[K")
        buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[K")

        kol_kursor = min(50, 44 + len(ketik_skrg))
        frame = f"{prefix_clear}{esc}[H" + "\n".join(buf) + f"{esc}[J{esc}[1A{esc}[{kol_kursor}G"
        sys.stdout.write(frame)
        sys.stdout.flush()
        idx += 1
        time.sleep(1)


def tampilkan_progress_kirim(persen, keterangan, warna=Fore.CYAN):
    esc = chr(27)
    panjang_bar = 14
    terisi = int(panjang_bar * persen // 100)
    bar = "█" * terisi + "░" * (panjang_bar - terisi)
    ket_asli = re.sub(r'\033\[[0-9;]*[mGK]', '', keterangan).strip()
    try:
        from bg_state import BG_STATE
        BG_STATE["kirim_prog"] = int(persen)
        BG_STATE["kirim_ket"] = ket_asli
        BG_STATE["kirim_ok"] = ("GAGAL" not in ket_asli.upper() and "ERROR" not in ket_asli.upper())
    except Exception:
        pass
    ket_bersih = ket_asli
    if "SUKSES TERKIRIM" in ket_bersih.upper():
        ket_bersih = "SUKSES TERKIRIM!"
    elif "GAGAL" in ket_bersih.upper():
        ket_bersih = ket_bersih.split("(")[0].strip()
    ket_potong = _potong_vis_antrean(ket_bersih, 23)
    isi = f"{warna}[{bar}] {persen:3d}% {Fore.WHITE}| {warna}{ket_potong}"
    _cek_tombol_bg()
    try:
        from bg_state import BG_STATE
        ketik_skrg = BG_STATE.get("input_buf", "")
    except Exception:
        ketik_skrg = ""
    sisa_spasi_in = max(0, 17 - len(ketik_skrg))
    kol_in = min(50, 34 + len(ketik_skrg))
    sys.stdout.write(
        f"{esc}[5A\r{esc}[J{Fore.CYAN}║ {isi}{esc}[K{esc}[52G{Fore.CYAN}║\n"
        f"{Fore.CYAN}╟──────────────────────────────────────────────────╢\n"
        f"{Fore.CYAN}║ {Fore.YELLOW}[M+Enter]{Fore.WHITE} Menu Utama    {Fore.RED}[0+Enter]{Fore.WHITE} Keluar Program {Fore.CYAN}║\n"
        f"{Fore.CYAN}╚══════════════════════════════════════════════════╝\n"
        f"{Fore.CYAN}╔══════════════════════════════════════════════════╗\n"
        f"{Fore.CYAN}║ {Fore.GREEN}➤ Ketik [M] Menu / [0] Keluar: {Fore.WHITE}{ketik_skrg}{' ' * sisa_spasi_in}{Fore.CYAN} ║\n"
        f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[1A{esc}[{kol_in}G"
    )
    sys.stdout.flush()


def _bungkus_teks_box(teks, maks_lebar=48):
    kata_list = teks.split(" ")
    baris_hasil = []
    baris_skrg = ""
    for kata in kata_list:
        kandidat = f"{baris_skrg} {kata}".strip() if baris_skrg else kata
        if _lebar_vis_antrean(kandidat) <= maks_lebar:
            baris_skrg = kandidat
        else:
            if baris_skrg:
                baris_hasil.append(baris_skrg)
            while _lebar_vis_antrean(kata) > maks_lebar:
                potong = _potong_vis_antrean(kata, maks_lebar)
                baris_hasil.append(potong)
                kata = kata[len(potong):]
            baris_skrg = kata
    if baris_skrg:
        baris_hasil.append(baris_skrg)
    return baris_hasil or [""]


def cetak_kotak_ringkasan_akhir(stats, hasil_notif=""):
    esc = chr(27)
    buf = [f"{Fore.CYAN}╔══════════════════════════════════════════════════╗"]

    if stats:
        baris_tk = []
        for no_tk in sorted(stats.keys()):
            st = stats[no_tk]
            if st.get("invalid"):
                baris_tk.append(f"{Fore.RED}Tk#{no_tk}:MATI(401){Fore.RESET}")
            else:
                baris_tk.append(
                    f"{Fore.CYAN}Tk#{no_tk}:{Fore.GREEN}{st.get('ok', 0)}OK{Fore.RESET}/{Fore.YELLOW}{st.get('limit', 0)}Lmt{Fore.RESET}"
                )
        isi_tk = f"{Fore.CYAN}📊 Kesehatan: " + " | ".join(baris_tk)
        if _lebar_vis_antrean(isi_tk) > 48:
            isi_tk = f"{Fore.CYAN}📊 Token: " + " | ".join(baris_tk)
        buf.append(f"{Fore.CYAN}║ {isi_tk}{esc}[K{esc}[52G{Fore.CYAN}║")
        if hasil_notif:
            buf.append(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢")

    if hasil_notif:
        notif_bersih = re.sub(r'\033\[[0-9;]*[mGK]', '', hasil_notif).strip()
        is_gagal = any(k in notif_bersih.upper() for k in ("[GAGAL]", "[LIMIT", "[ERROR]", "MATI]", "[TERHAPUS"))
        warna_notif = Fore.LIGHTRED_EX if is_gagal else Fore.LIGHTGREEN_EX
        for b_notif in _bungkus_teks_box(notif_bersih, 48):
            buf.append(f"{Fore.CYAN}║ {warna_notif}{b_notif}{esc}[K{esc}[52G{Fore.CYAN}║")

    try:
        from bg_state import BG_STATE
        ketik_skrg = BG_STATE.get("input_buf", "")
    except Exception:
        ketik_skrg = ""

    sisa_spasi_in = max(0, 17 - len(ketik_skrg))
    kol_in = min(50, 34 + len(ketik_skrg))

    buf.append(f"{Fore.CYAN}╟──────────────────────────────────────────────────╢")
    buf.append(f"{Fore.CYAN}║ {Fore.YELLOW}[M+Enter]{Fore.WHITE} Menu Utama    {Fore.RED}[0+Enter]{Fore.WHITE} Keluar Program {Fore.CYAN}║")
    buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝")
    buf.append(f"{Fore.CYAN}╔══════════════════════════════════════════════════╗")
    buf.append(f"{Fore.CYAN}║ {Fore.GREEN}➤ Ketik [M] Menu / [0] Keluar: {Fore.WHITE}{ketik_skrg}{' ' * sisa_spasi_in}{Fore.CYAN} ║")
    buf.append(f"{Fore.CYAN}╚══════════════════════════════════════════════════╝{esc}[1A{esc}[{kol_in}G")

    sys.stdout.write("\n".join(buf))
    sys.stdout.flush()
