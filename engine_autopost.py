import importlib.util, subprocess, sys
for _pkg in ("requests", "colorama"):
    if importlib.util.find_spec(_pkg) is None:
        print(f"[*] Menginstal komponen wajib ({_pkg})...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", _pkg])

import json, os, random, threading, time, requests
from colorama import Fore, init
from bg_state import BG_STATE, pasang_smart_stdout, pulihkan_mode_terminal
from discord_api import BASE_API, cek_slowmode_channel, cek_waktu_mute_realtime, hapus_pesan_lama, verifikasi_pesan_terkirim
from menu import tampilkan_menu_awal
from utils import (
    bersihkan_layar, cetak_daftar_status, cetak_kotak_target, format_waktu,
    jeda_antar_channel_animasi, tampilkan_antrean_dan_tunggu, tampilkan_banner,
    tampilkan_progress_kirim,
    cetak_kotak_ringkasan_akhir,
)

init(autoreset=True)
import re as _re

def _baca_cfg_aktif():
    try:
        p = os.path.join(_rd_engine(), "config.json")
        if not os.path.exists(p):
            p = "config.json"
        with open(p, "r", encoding="utf-8") as _f:
            return json.load(_f)
    except Exception:
        return {}

def is_auto_jitter_aktif():
    return _baca_cfg_aktif().get("auto_jitter", True)

def hitung_jitter_proporsional(base_detik, antar_pesan=False):
    if not is_auto_jitter_aktif():
        return 0
    if antar_pesan:
        return random.randint(1, 5)
    if base_detik < 60:
        return random.randint(2, 7)
    if base_detik <= 900:
        return random.randint(5, 20)
    return random.randint(15, 45)

_CACHE_USERNAME_TOKEN = {}

def dapatkan_username_token(token_str):
    import base64 as _b64_e
    tk = token_str.strip().strip('"').strip("'")
    parts = tk.split(".")
    uid = ""
    if len(parts) == 3:
        try:
            pad = "=" * ((4 - len(parts[0]) % 4) % 4)
            u = _b64_e.b64decode(parts[0] + pad).decode("utf-8")
            if u.isdigit(): uid = u
        except Exception:
            pass
    if not uid:
        return "Token Tidak Valid"
    for base_d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        np = os.path.join(base_d, "token_names.json")
        try:
            if os.path.exists(np):
                nm = str(json.load(open(np, encoding="utf-8")).get(uid, "")).strip()
                if nm: return f"@{nm.lstrip('@')}"
        except Exception:
            pass
    try:
        sg = __import__("safety_guard")
        r = sg.request_aman("GET", "https://discord.com" + "/api/v9/users/" + uid, tk, referer="https://discord.com", timeout=10)
        if r is not None and r.status_code == 200:
            nm = str(r.json().get("username", "")).strip()
            if nm:
                np = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token_names.json")
                mp = json.load(open(np, encoding="utf-8")) if os.path.exists(np) else {}
                mp[uid] = nm
                with open(np + ".tmp", "w", encoding="utf-8") as fn:
                    json.dump(mp, fn, indent=2); fn.flush(); os.fsync(fn.fileno())
                os.replace(np + ".tmp", np)
                return f"@{nm}"
    except Exception:
        pass
    return f"@ID:{uid[-6:]}"

def is_auto_variasi_aktif():
    return _baca_cfg_aktif().get("auto_variasi_pesan", True)

def terapkan_variasi_otomatis(teks, token_str=""):
    if not is_auto_variasi_aktif():
        return teks
    if "{" in teks and "|" in teks and "}" in teks:
        return proses_spintax(teks)

    fmt = _baca_cfg_aktif().get("format_variasi", {})

    isi_asli = teks.strip()
    ada_sell = bool(_re.search(r'(?i)\b(?:sell|selling|wts|jual)\b', isi_asli))
    ada_buy = bool(_re.search(r'(?i)\b(?:buy|buying|wtb|beli|lf)\b', isi_asli))
    is_beli = bool(ada_buy and not ada_sell)

    if is_beli:
        head_tag = "WTB"
        head_promo = "FAST"
        kata_loc = "BUY AT"
    else:
        head_tag = ([x.strip() for x in fmt.get("tag_sell", "WTS|SELL|JUAL").split("|") if x.strip()] or ["WTS"])[0]
        head_promo = ([x.strip() for x in fmt.get("promo_sell", "FAST|CHEAP|MURAH").split("|") if x.strip()] or ["CHEAP"])[0]
        kata_loc = ([x.strip() for x in fmt.get("loc_sell", "SELL AT|WTS IN|VEND AT").split("|") if x.strip()] or ["SELL AT"])[0]

    kata_dm = ([x.strip() for x in fmt.get("dm_list", "PM|DM|MSG").split("|") if x.strip()] or ["DM"])[0]
    uname = dapatkan_username_token(token_str) if "{USER}" in str(fmt.get("foot_dm", "")) else "Buyer"

    # Deteksi khusus iklan Buy/Sell World (wajib mode DM, bukan vend/at world)
    is_jual_world = bool(_re.search(
        r'(?i)\b(?:sell|selling|wts|buy|buying|wtb|jual|beli)\s+(?:rare\s+)?(?:indo\s+)?worlds?\b|\brare\s+indo\b|\bworld\s+list\b',
        isi_asli
    ))

    # Deteksi world lokasi vend
    pola_wld = _re.compile(
        r'(?i)(?:\b(?:at+|go+\s*to+|go+t?o*|di|vend(?:ing)?(?:\s+world)?)\b|🚪)\s*(?:<a?:\w+:\d+>|[^A-Za-z0-9\n]){0,25}\b([A-Z0-9]{2,24})\b'
    )
    m_wld = None if is_jual_world else pola_wld.search(isi_asli)

    # Pilihan variasi simbol acak agar tidak monoton
    emo_h = ([x.strip() for x in fmt.get("emo_head", "⚡|🔥|✨|💎|🚀|💥|📢|🌟").split("|") if x.strip()] or ["⚡"])[0]
    emo_f = ([x.strip() for x in fmt.get("emo_foot", "🚪|📍|🏪|🛒|🎯|🚩|➡️|✨").split("|") if x.strip()] or ["🚪"])[0]
    emo_dm = ([x.strip() for x in fmt.get("emo_dm", "📩|💬|📨|📲|🔔|✉️").split("|") if x.strip()] or ["📩"])[0]

    def _isi_tpl(tpl, wld_val=""):
        res = tpl
        # Ganti simbol bawaan ⚡, 🚪, 📩 jika masih memakai template default
        if res.startswith("⚡") and res.endswith("⚡"):
            res = f"{emo_h}" + res[1:-1] + f"{emo_h}"
        elif res.startswith("🚪"):
            res = f"{emo_f}" + res[1:]
        elif res.startswith("📩"):
            res = f"{emo_dm}" + res[1:]

        for k, v in (
            ("{TAG}", head_tag), ("{PROMO}", head_promo), ("{LOC}", kata_loc),
            ("{DM}", kata_dm), ("{WORLD}", wld_val), ("{USER}", uname),
            ("{EMO_H}", emo_h), ("{EMO_F}", emo_f), ("{EMO_DM}", emo_dm)
        ):
            res = res.replace(k, v)
        return res

    if m_wld:
        nama_world = m_wld.group(1).upper()

        # Hapus baris info/promo/remember lokasi world agar tidak double dengan header & footer
        pola_baris_wld = _re.compile(
            rf'(?i)^(?:[^\n]{{0,45}}\b(?:at+|go+\s*to+|go+t?o*|di|vend(?:ing)?(?:\s+world)?|remember)\b|[\s\W_]*(?:<a?:\w+:\d+>\s*)*)[\s\W_]*(?:<a?:\w+:\d+>\s*)*{nama_world}(?:\s*<a?:\w+:\d+>|[\s\W_])*$'
        )
        # Saring baris lokasi & hapus semua baris kosong di tengah isi pesan agar rapat tanpa spasi enter
        baris_saring = [b.strip() for b in isi_asli.splitlines() if b.strip() and not pola_baris_wld.match(b.strip())]
        isi_bersih = "\n".join(baris_saring).strip() or isi_asli

        tpl_h = fmt.get("head_world", "⚡ **{TAG} {PROMO} AT {WORLD} !!** ⚡")
        tpl_f = fmt.get("foot_world", "🚪 **{LOC} {WORLD}**")
        header_baris = _isi_tpl(tpl_h, nama_world)
        footer_baris = _isi_tpl(tpl_f, nama_world)
    else:
        isi_bersih = isi_asli
        tpl_h = fmt.get("head_dm", "⚡ **{TAG} {PROMO} !!** ⚡")
        tpl_f = fmt.get("foot_dm", "📩 **{DM} @{USER}**")
        header_baris = _isi_tpl(tpl_h)
        footer_baris = _isi_tpl(tpl_f)

    return f"{header_baris}\n\n{isi_bersih}\n\n{footer_baris}"

def proses_spintax(teks):
    pola = _re.compile(r'\{([^{}]+)\}')
    hasil = teks
    for _ in range(5):
        if not pola.search(hasil):
            break
        hasil = pola.sub(lambda m: random.choice(m.group(1).split('|')), hasil)
    return hasil

def cetak_ringkasan_kesehatan_token():
    stats = BG_STATE.get("stats_token", {})
    if not stats:
        return
    baris_tk = []
    for no_tk in sorted(stats.keys()):
        st = stats[no_tk]
        if st.get("invalid"):
            baris_tk.append(f"{Fore.RED}Tk#{no_tk}:MATI(401){Fore.RESET}")
        else:
            baris_tk.append(f"{Fore.CYAN}Tk#{no_tk}:{Fore.GREEN}{st.get('ok',0)}OK{Fore.RESET}/{Fore.YELLOW}{st.get('limit',0)}Lmt{Fore.RESET}")
    print(f"{Fore.CYAN}📊 Kesehatan Token: " + " | ".join(baris_tk), flush=True)


def _semua_path_config():
    kandidat = [os.path.join(_rd_engine(), "config.json"), os.path.join(os.getcwd(), "config.json"), os.path.join(os.getcwd(), "petong_data", "config.json")]
    hasil = []
    for p in kandidat:
        ap = os.path.abspath(p)
        if os.path.exists(ap) and ap not in hasil:
            hasil.append(ap)
    return hasil

def simpan_jadwal_config(channel_configs):
    for cfg_path in _semua_path_config():
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            ubah = False
            for cid, c in channel_configs.items():
                if cid in data.get("channels", {}):
                    data["channels"][cid]["waktu_berikutnya"] = c["waktu_kirim_berikutnya"]
                    data["channels"][cid]["waktu_limit_dc"] = c.get("waktu_limit_dc", 0)
                    data["channels"][cid]["slowmode_terakhir"] = c.get("slowmode_terakhir", 0)
                    data["channels"][cid]["last_sent_at"] = c.get("last_sent_at", 0)
                    ubah = True
            if ubah:
                tmp_p = cfg_path + ".tmp_jdw"
                with open(tmp_p, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp_p, cfg_path)
        except Exception:
            pass

def _rd_engine():
    for _m_nm in ("ui_web", "main", "__main__"):
        _m = sys.modules.get(_m_nm)
        if _m and hasattr(_m, "_get_rd"):
            try:
                _r = _m._get_rd()
                if _r and os.path.isdir(_r):
                    return _r
            except Exception:
                pass
    _pd = os.path.join(os.getcwd(), "petong_data")
    if os.path.isdir(_pd) and os.path.exists(os.path.join(_pd, "config.json")):
        return _pd
    return os.getcwd()

def muat_konfigurasi():
    _rd = _rd_engine()
    try:
        with open(os.path.join(_rd, "config.json"), "r", encoding="utf-8") as f:
            cfg_data = json.load(f)
        for _alt_cfg in _semua_path_config():
            if os.path.abspath(_alt_cfg) != os.path.abspath(os.path.join(_rd, "config.json")):
                try:
                    _d_alt = json.load(open(_alt_cfg, "r", encoding="utf-8"))
                    for _cid_a, _inf_a in _d_alt.get("channels", {}).items():
                        if _cid_a in cfg_data.get("channels", {}) and isinstance(_inf_a, dict):
                            _c_cur = cfg_data["channels"][_cid_a]
                            if float(_inf_a.get("waktu_berikutnya", 0) or 0) > float(_c_cur.get("waktu_berikutnya", 0) or 0):
                                _c_cur["waktu_berikutnya"] = _inf_a["waktu_berikutnya"]
                            if float(_inf_a.get("waktu_limit_dc", 0) or 0) > float(_c_cur.get("waktu_limit_dc", 0) or 0):
                                _c_cur["waktu_limit_dc"] = _inf_a["waktu_limit_dc"]
                            if float(_inf_a.get("last_sent_at", 0) or 0) > float(_c_cur.get("last_sent_at", 0) or 0):
                                _c_cur["last_sent_at"] = _inf_a["last_sent_at"]
                except Exception:
                    pass
        tkn_file = os.path.join(_rd, "tokens.txt") if os.path.exists(os.path.join(_rd, "tokens.txt")) else os.path.join(_rd, "token.txt")
        with open(tkn_file, "r", encoding="utf-8") as f:
            daftar_token = [line.strip().split("|")[-1].strip() for line in f if line.strip() and not line.strip().startswith("#")]
    except FileNotFoundError as e:
        BG_STATE["last_error"] = f"File tidak ditemukan: {e.filename}"
        print(Fore.RED + f"[Error] File tidak ditemukan: {e.filename}")
        return None, None, None
    if not daftar_token:
        print(Fore.RED + "[Error] File token.txt kosong!")
        return None, None, None
    waktu_jeda = cfg_data.get("waktu_jeda", 30)
    aktif_hapus_lama = cfg_data.get("hapus_pesan_lama", False)
    configs = {}
    filter_tk = BG_STATE.get("filter_token_autopost")
    filter_srv = BG_STATE.get("filter_server_autopost")
    srv_nemo_on = cfg_data.get("server_aktif_nemo", True)
    srv_ihemo_on = cfg_data.get("server_aktif_ihemo", True)
    for ch_id, info in cfg_data.get("channels", {}).items():
        fpath_chk = info.get("file", "")
        if filter_srv:
            if not any(fpath_chk.startswith(s) for s in filter_srv):
                continue
        else:
            if not srv_nemo_on and ("The Lost Nemo" in fpath_chk or fpath_chk.startswith("01_")):
                continue
            if not srv_ihemo_on and ("iHemo" in fpath_chk or fpath_chk.startswith("02_")):
                continue
        if not isinstance(info, dict):
            continue
        raw_tk = info.get("token_ke", 1)
        list_tk = raw_tk if isinstance(raw_tk, list) else [raw_tk]
        list_tk = [int(x) for x in list_tk if str(x).strip().isdigit() and int(x) > 0]
        if not list_tk:
            continue
        valid_tk = [t for t in list_tk if 1 <= t <= len(daftar_token)]
        if not valid_tk:
            continue
        if filter_tk:
            valid_tk = [t for t in valid_tk if t in filter_tk]
            if not valid_tk:
                continue
        no_token = int(valid_tk[0])
        rel_f = info.get("file", "")
        cand_f = [rel_f, os.path.join("pesan", rel_f), os.path.join(_rd, rel_f), os.path.join(_rd, "pesan", rel_f)]
        fp_pesan = next((p for p in cand_f if p and os.path.exists(p)), None)
        if not fp_pesan:
            continue
        try:
            with open(fp_pesan, "r", encoding="utf-8") as f:
                raw_lines = [ln for ln in f.read().splitlines() if not ln.strip().upper().startswith(("CHANNEL_ID=", "CID=", "JEDA=", "TOKEN="))]
                isi = "\n".join(raw_lines).strip()
            if isi:
                configs[ch_id] = {
                    "real_cid": str(ch_id).partition(":")[0], "guild_id": str(info.get("guild_id") or "").strip(), "file_rel": rel_f, "nama_file": os.path.basename(rel_f), "words": [isi],
                    "token": daftar_token[no_token - 1], "nomor_token": no_token, "daftar_token_ch": [daftar_token[int(t)-1] for t in valid_tk], "nomor_token_list": [int(t) for t in valid_tk], "rotasi_idx": 0,
                    "jeda_channel": int(info.get("jeda", waktu_jeda) or waktu_jeda),
                    "waktu_kirim_berikutnya": info.get("waktu_berikutnya", 0),
                    "waktu_limit_dc": info.get("waktu_limit_dc", 0),
                    "last_sent_at": float(info.get("last_sent_at", 0) or 0),
                    "slowmode_terakhir": info.get("slowmode_terakhir", 0) if info.get("waktu_berikutnya", 0) > time.time() else 0,
                    "status": "jeda" if info.get("waktu_berikutnya", 0) > time.time() else "siap",
                    "last_message_id": None, "user_id": None, "percobaan_gagal": 0,
                }
        except FileNotFoundError:
            continue
    if not configs:
        BG_STATE["last_error"] = "Tidak ada channel siap kirim (cek Channel ID, Token, & isi pesan)."
        print(Fore.RED + "[Error] Tidak ada channel valid yang siap dijalankan.")
        return None, None, None
    BG_STATE["last_error"] = ""
    return waktu_jeda, aktif_hapus_lama, configs

_LAST_SERVER_CHECK = 0


def _auto_perbaiki_format_pesan(ch_id, cfg, teks_asli, headers):
    try:
        from safety_guard import request_aman
        caf = _baca_cfg_aktif()
        mb, sep, sf = int(caf.get("autofix_max_baris", 9)), str(caf.get("autofix_pemisah", "|")), bool(caf.get("autofix_simpan_file", False))
        cid = cfg.get("real_cid", str(ch_id).partition(":")[0])
        r_ref = request_aman("GET", f"{BASE_API}/channels/{cid}/messages?limit=15", cfg["token"], referer=f"https://discord.com/channels/@me/{cid}", timeout=10)
        if r_ref is not None and r_ref.status_code == 200 and isinstance(r_ref.json(), list):
            brs = [len((m.get("content") or "").strip().splitlines()) for m in r_ref.json() if not m.get("author", {}).get("bot") and (m.get("content") or "").strip()]
            if brs: mb = min(mb, max(5, sorted(brs)[len(brs) // 2]))
        teks_bersih = teks_asli.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "")
        isi = [b.strip() for b in teks_bersih.splitlines() if b.strip()]
        if not isi: return False, teks_asli
        if len(isi) > mb and len(isi) >= 4:
            tgh, pad, i = isi[1:-1], [], 0
            while i < len(tgh):
                if i + 1 < len(tgh) and len(tgh[i]) + len(tgh[i + 1]) <= 140:
                    pad.append(f"{tgh[i]} {sep} {tgh[i + 1]}"); i += 2
                else:
                    pad.append(tgh[i]); i += 1
            hasil = [isi[0]] + pad + [isi[-1]]
        elif len(isi) >= 3:
            hasil = [isi[0], f" {sep} ".join(isi[1:-1]), isi[-1]]
        else:
            hasil = isi
        baru = "\n".join(hasil).strip()
        if not baru or baru == teks_asli.strip(): return False, teks_asli
        cfg["words"] = [baru]
        if sf:
            frel = cfg.get("file_rel", "")
            if frel:
                pf = frel if frel.startswith("pesan") else os.path.join("pesan", frel)
                if os.path.exists(pf): open(pf, "w", encoding="utf-8").write(baru + "\n")
        return True, baru
    except Exception:
        return False, teks_asli


def _catat_log_gagal(ch_id, cfg, alasan):
    try:
        from datetime import datetime, timezone, timedelta
        wib = datetime.now(timezone(timedelta(hours=7))).strftime("%d-%m-%Y %H:%M:%S WIB")
        srv_tag = "iHemo" if "ihemo" in str(ch_id).lower() or "ihemo" in str(cfg.get("file_rel", "")).lower() else "Nemo"
        tk_no = int(cfg.get("nomor_token", 1))
        nm_f = str(cfg.get("nama_file", "")).replace(".txt", "")
        cfg["pesan_error"] = str(alasan)
        baris = f"[{wib}] [{srv_tag}] [T#{tk_no:02d}] {nm_f} -> {alasan}"
        gl = BG_STATE.setdefault("gagal_log", [])
        if not gl or gl[-1] != baris:
            gl.append(baris)
        if len(gl) > 100:
            del gl[:-100]
        rd_now = _rd_engine() if "_rd_engine" in globals() else os.getcwd()
        for d_out in {rd_now, os.getcwd()}:
            fp_lg = os.path.join(d_out, "log_gagal.txt")
            lama = open(fp_lg, encoding="utf-8", errors="ignore").read().splitlines() if os.path.exists(fp_lg) else []
            lama.append(baris)
            with open(fp_lg, "w", encoding="utf-8") as fw:
                fw.write(chr(10).join(lama[-200:]) + chr(10))
    except Exception:
        pass

def _cek_sewa_autopost():
    global _LAST_SERVER_CHECK
    try:
        from lisensi import ambil_exp_timestamp, dapatkan_device_id, cek_server_dan_exp, tampilkan_layar_maintenance
        exp_ts = ambil_exp_timestamp()
        if exp_ts and time.time() >= exp_ts:
            BG_STATE["stop_event"].set()
            BG_STATE["aktif"] = False
            BG_STATE["token_dipakai_autopost"] = []
            BG_STATE["layar_auto"] = False
            bersihkan_layar()
            tampilkan_banner()
            print(Fore.CYAN + "╔══════════════════════════════════════════════════╗")
            print(Fore.CYAN + "║ " + Fore.LIGHTRED_EX + "⛔ MASA SEWA HABIS - AUTO-POST DIHENTIKAN!       " + Fore.CYAN + "║")
            print(Fore.CYAN + "║ " + Fore.WHITE + "Silakan perpanjang voucher ke Admin.             " + Fore.CYAN + "║")
            print(Fore.CYAN + "╚══════════════════════════════════════════════════╝")
            sys.exit(0)

        if exp_ts and (time.time() - _LAST_SERVER_CHECK) >= 180:
            _LAST_SERVER_CHECK = time.time()
            ok_srv, msg_srv, _ = cek_server_dan_exp(dapatkan_device_id(), exp_ts)
            if not ok_srv:
                BG_STATE["stop_event"].set()
                BG_STATE["aktif"] = False
                BG_STATE["token_dipakai_autopost"] = []
                BG_STATE["layar_auto"] = False
                pulihkan_mode_terminal()
                if msg_srv == "MAINTENANCE_AKTIF":
                    tampilkan_layar_maintenance()
                else:
                    bersihkan_layar()
                    tampilkan_banner()
                    print(Fore.CYAN + "╔══════════════════════════════════════════════════╗")
                    print(Fore.CYAN + "║ " + Fore.LIGHTRED_EX + "⛔ AKSES LISENSI DINONAKTIFKAN OLEH ADMIN        " + Fore.CYAN + "║")
                    print(Fore.CYAN + "║ " + Fore.WHITE + "Hubungi Admin untuk informasi lebih lanjut.      " + Fore.CYAN + "║")
                    print(Fore.CYAN + "╚══════════════════════════════════════════════════╝")
                    sys.exit(0)
    except ImportError:
        pass

def _worker_autopost():
    waktu_jeda, aktif_hapus_lama, channel_configs = muat_konfigurasi()
    if not channel_configs:
        BG_STATE["aktif"] = False
        BG_STATE["token_dipakai_autopost"] = []
        BG_STATE["layar_auto"] = False
        time.sleep(1.5)
        return
    BG_STATE["channel_configs"] = channel_configs
    BG_STATE["token_dipakai_autopost"] = sorted(list({int(t) for c in channel_configs.values() for t in c.get("nomor_token_list", [c["nomor_token"]])}))
    try:
        import catcher as _ct_auto
        if not _ct_auto.CATCHER_STATE.get("aktif"):
            _ct_auto.set_dir_catcher(_rd_engine())
            _ct_auto.mulai_background_catcher(paksa=True)
            BG_STATE["_auto_catcher_run"] = True
    except Exception:
        pass
    BG_STATE.setdefault("stats_token", {})
    # Cek awal validitas tiap token aktif agar token mati (401) langsung ditandai & dilewati
    _dp_dead = os.path.join(_rd_engine(), "token_dead.json")
    _dead_map = json.load(open(_dp_dead, encoding="utf-8")) if os.path.exists(_dp_dead) else {}
    for _c_inf in channel_configs.values():
        _nt = int(_c_inf.get("nomor_token", 0))
        _tk_val = str(_c_inf.get("token", "")).strip()
        _is_dead = bool(_dead_map.get(_tk_val, False))
        _c_inf["token_mati"] = _is_dead
        if _is_dead:
            BG_STATE["stats_token"].setdefault(_nt, {"ok": 0, "limit": 0, "invalid": True})["invalid"] = True
    bersihkan_layar()
    tampilkan_banner()
    cetak_daftar_status(channel_configs)
    time.sleep(0.8)
    try:
        while not BG_STATE["stop_event"].is_set():
            _cek_sewa_autopost()
            for _c_cek in channel_configs.values():
                _nt_c = int(_c_cek.get("nomor_token", 0))
                if BG_STATE.get("stats_token", {}).get(_nt_c, {}).get("invalid"):
                    _c_cek["token_mati"] = True
            _now_loop = time.time()
            for _c_lim in channel_configs.values():
                if _c_lim.get("waktu_limit_dc", 0) > _c_lim.get("waktu_kirim_berikutnya", 0):
                    _c_lim["waktu_kirim_berikutnya"] = _c_lim["waktu_limit_dc"]
            siap_kirim = [(cid, c) for cid, c in channel_configs.items() if not c.get("token_mati") and _now_loop >= c["waktu_kirim_berikutnya"] and _now_loop >= c.get("waktu_limit_dc", 0)]
            if channel_configs and all(c.get("token_mati") for c in channel_configs.values()):
                BG_STATE["last_info"] = "⛔ Semua token aktif mati (HTTP 401) — Auto-Post dihentikan otomatis!"
                BG_STATE["stop_event"].set()
                BG_STATE["aktif"] = False
                break
            siap_kirim.sort(key=lambda item: (float(item[1].get("last_sent_at", 0) or 0), float(item[1].get("waktu_kirim_berikutnya", 0) or 0), item[1]["percobaan_gagal"]))
            for idx, (ch_id, cfg) in enumerate(siap_kirim):
                if BG_STATE["stop_event"].is_set():
                    break
                if cfg.get("token_mati") or BG_STATE.get("stats_token", {}).get(int(cfg.get("nomor_token", 0)), {}).get("invalid"):
                    cfg["token_mati"] = True
                    continue
                ikut_limit = 0
                cfg["status"] = "proses"
                if len(cfg.get("daftar_token_ch", [])) > 1:
                    r_idx = cfg.get("rotasi_idx", 0) % len(cfg["daftar_token_ch"])
                    cfg["token"] = cfg["daftar_token_ch"][r_idx]
                    cfg["nomor_token"] = cfg["nomor_token_list"][r_idx]
                    cfg["rotasi_idx"] = r_idx + 1
                bersihkan_layar()
                tampilkan_banner()
                cetak_daftar_status(channel_configs)
                from safety_guard import buat_headers_aman, simulasi_mengetik, is_token_cooldown, catat_respons_api, request_aman, pastikan_gateway_aktif
                label = cfg["nama_file"].replace(".txt", "")
                _cid_murni = cfg.get("real_cid", str(ch_id).partition(":")[0])
                _gid_m = str(cfg.get("guild_id") or "").strip()
                _ref_url = f"https://discord.com/channels/{_cid_murni}"
                headers = buat_headers_aman(cfg["token"], referer=_ref_url)
                info_retry = f" (Ulang #{cfg['percobaan_gagal']})" if cfg["percobaan_gagal"] > 0 else ""
                _cek_sewa_autopost()
                cetak_kotak_target(f"({idx + 1}/{len(siap_kirim)})", label, info_retry, _cid_murni, cfg["nomor_token"])
                tampilkan_progress_kirim(10, "Menyiapkan koneksi...", Fore.CYAN)
                time.sleep(0.3)
                if aktif_hapus_lama:
                    tampilkan_progress_kirim(30, "Membersihkan pesan lama...", Fore.CYAN)
                    hapus_pesan_lama(_cid_murni, cfg, headers)
                pastikan_gateway_aktif(cfg["token"])
                _cd_aktif, _sisa_cd = is_token_cooldown(cfg["token"])
                if _cd_aktif:
                    cfg["status"] = "jeda"
                    if cfg.get("last_st") != "sukses":
                        cfg["last_st"] = "jeda"
                    cfg["waktu_kirim_berikutnya"] = time.time() + max(2, _sisa_cd)
                    time.sleep(min(max(1.0, float(_sisa_cd)), 4.0))
                    continue
                tampilkan_progress_kirim(45, "Simulasi mengetik (anti-deteksi)...", Fore.CYAN)
                # simulasi_mengetik dilewati agar murni lewat browser fetch
                tampilkan_progress_kirim(55, "Mengirim pesan ke Discord...", Fore.YELLOW)
                try:
                    teks_kirim = terapkan_variasi_otomatis(random.choice(cfg["words"]), cfg["token"])
                    r = request_aman("POST", f"{BASE_API}/channels/{_cid_murni}/messages", cfg["token"], referer=_ref_url, json={"content": teks_kirim}, timeout=15)
                    if r is None:
                        _, _sisa_cd2 = is_token_cooldown(cfg["token"])
                        _jeda_cd2 = max(4, _sisa_cd2 + 2)
                        cfg["status"] = "jeda"
                        if cfg.get("last_st") != "sukses":
                            cfg["last_st"] = "jeda"
                        cfg["waktu_kirim_berikutnya"] = time.time() + _jeda_cd2
                        tampilkan_progress_kirim(100, f"JEDA KONEKSI / COOLDOWN ({_jeda_cd2}d)", Fore.YELLOW)
                        hasil_notif = Fore.YELLOW + f"[JEDA] {label} menunggu koneksi/API {_jeda_cd2}d."
                        time.sleep(1.5)
                        continue
                    if r.status_code in (200, 201):
                        msg_id = r.json().get("id")
                        terkirim_nyata, ket_verif = (bool(msg_id), "OK-Bridge")
                        if terkirim_nyata:
                            tampilkan_progress_kirim(95, "Mengecek waktu slowmode channel...", Fore.CYAN); time.sleep(0.9)
                            slowmode_dc = cfg.get("slowmode_terakhir", 0) if cfg.get("slowmode_terakhir", 0) > 0 else cek_slowmode_channel(cfg.get("real_cid", str(ch_id).partition(":")[0]), headers)
                            if slowmode_dc > 0:
                                cfg["slowmode_terakhir"] = slowmode_dc
                            elif cfg.get("slowmode_terakhir", 0) > 0:
                                slowmode_dc = cfg["slowmode_terakhir"]
                            jitter_detik = hitung_jitter_proporsional(slowmode_dc + cfg["jeda_channel"], antar_pesan=False)
                            sekarang_ok = time.time()
                            jeda_aman_min = 60 if (slowmode_dc == 0 and cfg["jeda_channel"] == 0) else cfg["jeda_channel"]
                            total_jeda = slowmode_dc + jeda_aman_min + jitter_detik
                            rincian = f"DC {format_waktu(slowmode_dc)} + Extra {format_waktu(cfg['jeda_channel'])}" + (f" + Jitter {jitter_detik}d" if jitter_detik > 0 else "")
                            tampilkan_progress_kirim(100, f"SUKSES! Total Jeda {format_waktu(total_jeda)} ({rincian})", Fore.GREEN)
                            cfg["status"] = "sukses"; cfg["last_st"] = "sukses"
                            cfg["percobaan_gagal"] = 0; ikut_limit = 0
                            cfg["last_message_id"] = msg_id
                            _st_tk = BG_STATE.setdefault("stats_token", {}).setdefault(cfg["nomor_token"], {"ok": 0, "limit": 0, "invalid": False})
                            _st_tk["ok"] += 1
                            _st_tk["invalid"] = False
                            BG_STATE.setdefault("_403_streak", {})[int(cfg["nomor_token"])] = 0
                            cfg["waktu_limit_dc"] = (sekarang_ok + slowmode_dc) if slowmode_dc > 0 else 0
                            cfg["waktu_kirim_berikutnya"] = sekarang_ok + total_jeda
                            cfg["last_sent_at"] = sekarang_ok
                            simpan_jadwal_config(channel_configs)
                            bersihkan_layar()
                            tampilkan_banner()
                            cetak_daftar_status(channel_configs)
                            cetak_kotak_target(f"({idx + 1}/{len(siap_kirim)})", label, info_retry, cfg.get("real_cid", str(ch_id).partition(":")[0]), cfg["nomor_token"])
                            BG_STATE["last_info"] = f"✅ Terakhir: {label} Sukses ({rincian})"
                            BG_STATE["jeda_label"] = f"Jeda Channel ({rincian})"
                            time.sleep(1.4)
                            _esc = chr(27)
                            sys.stdout.write(f"\r{_esc}[4A{_esc}[3G{Fore.CYAN}Menunggu jeda antar-channel...{_esc}[52G{Fore.CYAN}║{_esc}[4B{_esc}[34G")
                            sys.stdout.flush()
                            hasil_notif = Fore.GREEN + f"[SUKSES] {label} Terkirim! Jeda {format_waktu(total_jeda)} ({rincian})."
                        else:
                            slowmode_dc = cek_slowmode_channel(cfg.get("real_cid", str(ch_id).partition(":")[0]), headers)
                            if slowmode_dc > 0:
                                cfg["slowmode_terakhir"] = slowmode_dc
                            _caf = _baca_cfg_aktif()
                            _ok_af = False
                            _mr, _cr = int(_caf.get("autofix_max_retry", 1)), int(cfg.get("auto_fix_count", 0))
                            if bool(_caf.get("auto_fix_format", True)) and _cr < _mr:
                                cfg["auto_fix_count"] = _cr + 1
                                _ok_af, _ = _auto_perbaiki_format_pesan(ch_id, cfg, teks_kirim, headers)
                            if _ok_af:
                                skrg_af = time.time()
                                j_ul = slowmode_dc if slowmode_dc > 0 else 2
                                cfg["status"] = "jeda"; cfg.setdefault("last_st", "sukses")
                                cfg["waktu_limit_dc"] = (skrg_af + slowmode_dc) if slowmode_dc > 0 else 0
                                cfg["waktu_kirim_berikutnya"] = skrg_af + j_ul
                                simpan_jadwal_config(channel_configs)
                                ket_j = f"tunggu jeda DC {format_waktu(slowmode_dc)}" if slowmode_dc > 0 else "siap kirim ulang (0d jeda DC)"
                                tampilkan_progress_kirim(100, f"AUTO-FIX FORMAT AKTIF ({ket_j})", Fore.YELLOW)
                                print("")
                                _catat_log_gagal(ch_id, cfg, f"🩹 AUTO-FIX FORMAT ({ket_verif}) -> Format dipadatkan ({ket_j}).")
                                hasil_notif = Fore.YELLOW + f"[AUTO-FIX] {label}: Format disesuaikan ({ket_j})."
                            else:
                                cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                                cfg["percobaan_gagal"] += 1
                                cfg["token_mati"] = True
                                cfg["alasan_mati"] = "Terhapus Bot Moderasi (Stop Anti-Ban)"
                                cfg["waktu_limit_dc"] = 0
                                cfg["waktu_kirim_berikutnya"] = 0
                                simpan_jadwal_config(channel_configs)
                                BG_STATE["last_info"] = f"⛔ Terakhir: {label} Terhapus Bot ({ket_verif})"; tampilkan_progress_kirim(100, f"TERHAPUS BOT ({ket_verif}) - DIHENTIKAN (ANTI-BAN)", Fore.RED)
                                time.sleep(1.4)
                                print("")
                                _catat_log_gagal(ch_id, cfg, f"⛔ TERHAPUS BOT ({ket_verif}) -> Channel otomatis dihentikan (Anti-Ban). Perbaiki isi pesan!")
                                hasil_notif = Fore.RED + f"[ANTI-BAN STOP] {label}: Dihapus bot ({ket_verif}). Channel dihentikan otomatis!"
                    elif r.status_code == 429:
                        _st_tk = BG_STATE.setdefault("stats_token", {}).setdefault(cfg["nomor_token"], {"ok": 0, "limit": 0, "invalid": False})
                        _st_tk["limit"] += 1
                        err_data = r.json() if "application/json" in r.headers.get("Content-Type", "") else {}
                        sisa = float(err_data.get("retry_after", 15))
                        sekarang_429 = time.time()
                        total_429 = int(sisa) + 3 + cfg["jeda_channel"]
                        cfg["waktu_limit_dc"] = sekarang_429 + sisa + 3
                        cfg["waktu_kirim_berikutnya"] = sekarang_429 + total_429
                        if sisa > 10:
                            cfg["status"] = "jeda"; cfg["last_st"] = "jeda"
                            cfg["percobaan_gagal"] = 0
                            simpan_jadwal_config(channel_configs)
                            ket_rot = " (masuk jeda DC JSON, lanjut ch berikutnya)"
                            BG_STATE["last_info"] = f"⚠️ Terakhir: {label} Kena Slowmode DC ({format_waktu(int(sisa) + 3)}){ket_rot}"; BG_STATE["jeda_label"] = f"Slowmode Discord ({format_waktu(int(sisa) + 3)})"; tampilkan_progress_kirim(100, f"LIMIT DC (Tunggu Slowmode {format_waktu(int(sisa) + 3)}{ket_rot})", Fore.YELLOW)
                            time.sleep(1.4)
                            print("")
                            hasil_notif = Fore.YELLOW + f"[LIMIT DC] {label} Tertahan slowmode! Ulang dalam {format_waktu(total_429)}{ket_rot}."
                            if ikut_limit > 0:
                                break
                        else:
                            cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                            cfg["percobaan_gagal"] += 1
                            simpan_jadwal_config(channel_configs)
                            tampilkan_progress_kirim(100, f"GAGAL LIMIT 429 (Slowmode {int(sisa)}d)", Fore.RED)
                            time.sleep(1.4)
                            print("")
                            _catat_log_gagal(ch_id, cfg, f"LIMIT 429 Slowmode ({int(sisa)}d)")
                            hasil_notif = Fore.RED + f"[LIMIT 429] {label} Slowmode. Kembali dalam {int(sisa) + 3}d."
                    elif r.status_code == 401:
                        try:
                            _tk_dbg = str(cfg.get("token", ""))
                            open(os.path.join(_rd_engine(), "debug_401.txt"), "w", encoding="utf-8").write(
                                f"URL={r.url}\nTK_LEN={len(_tk_dbg)} TK={_tk_dbg[:12]}...{_tk_dbg[-8:]}\nBODY={r.text[:300]}\n"
                            )
                        except Exception:
                            pass
                        _st_tk = BG_STATE.setdefault("stats_token", {}).setdefault(cfg["nomor_token"], {"ok": 0, "limit": 0, "invalid": False})
                        _st_tk["invalid"] = True
                        cfg["token_mati"] = True
                        for _c_401 in channel_configs.values():
                            if str(_c_401.get("token", "")).strip() == str(cfg.get("token", "")).strip():
                                _c_401["token_mati"] = True
                        cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                        cfg["percobaan_gagal"] += 1
                        cfg["waktu_kirim_berikutnya"] = time.time() + 300
                        tampilkan_progress_kirim(100, f"TOKEN #{cfg['nomor_token']} MATI / EXPIRED (HTTP 401)", Fore.RED)
                        print("")
                        _catat_log_gagal(ch_id, cfg, "TOKEN MATI / EXPIRED (HTTP 401 Unauthorized)")
                        hasil_notif = Fore.RED + f"[TOKEN #{cfg['nomor_token']} MATI] {label}: HTTP 401 Unauthorized."
                        if all(c.get("token_mati") for c in channel_configs.values()):
                            BG_STATE["last_info"] = "⛔ Semua token mati (HTTP 401) — Auto-Post dihentikan otomatis!"
                            BG_STATE["stop_event"].set()
                            BG_STATE["aktif"] = False
                            break
                    elif r.status_code == 403:
                        cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                        cfg["percobaan_gagal"] += 1
                        sisa_rt, jenis_rt = cek_waktu_mute_realtime(_cid_murni, headers)
                        if sisa_rt > 0:
                            cfg["waktu_limit_dc"] = time.time() + sisa_rt
                            cfg["waktu_kirim_berikutnya"] = time.time() + sisa_rt + cfg["jeda_channel"]
                            simpan_jadwal_config(channel_configs)
                            tampilkan_progress_kirim(100, f"{jenis_rt} REAL-TIME: {format_waktu(sisa_rt)}", Fore.RED)
                            print("")
                            _catat_log_gagal(ch_id, cfg, f"{jenis_rt} REAL-TIME (Sisa {format_waktu(sisa_rt)})")
                            hasil_notif = Fore.RED + f"[{jenis_rt}] {label}: Sisa waktu real-time DC {format_waktu(sisa_rt)}."
                        else:
                            _cd_403 = time.time() + 7200
                            _srv_tag_403 = "01_" if "01_" in str(cfg.get("file_rel", ch_id)) else ("02_" if "02_" in str(cfg.get("file_rel", ch_id)) else "")
                            for _c4, _v4 in channel_configs.items():
                                if int(_v4.get("nomor_token", 0)) == int(cfg.get("nomor_token", 0)) and ((_gid_m and str(_v4.get("guild_id") or "") == _gid_m) or (_srv_tag_403 and _srv_tag_403 in str(_v4.get("file_rel", _c4)))):
                                    _v4["status"] = "limit"; _v4["last_st"] = "limit"
                                    _v4["alasan_mati"] = "Server Muted/Locked (403)"
                                    _v4["waktu_limit_dc"] = max(float(_v4.get("waktu_limit_dc", 0) or 0), _cd_403)
                                    _v4["waktu_kirim_berikutnya"] = max(float(_v4.get("waktu_kirim_berikutnya", 0) or 0), _cd_403 + _v4.get("jeda_channel", 10))
                            simpan_jadwal_config(channel_configs)
                            try:
                                import catcher as _ct4
                                _u4, _n4 = _ct4._profil_token(cfg["token"])
                                threading.Thread(target=_ct4._cek_dm, args=(int(cfg["nomor_token"]), cfg["token"], _u4, _n4, _ct4._baca_config().get("webhook_catcher", ""), True), daemon=True).start()
                            except Exception:
                                pass
                            tampilkan_progress_kirim(100, "SERVER MUTED / LOCKED (403) - KUNCI 1 SERVER", Fore.RED)
                            print("")
                            _catat_log_gagal(ch_id, cfg, "SERVER MUTED / LOCKED (HTTP 403 - Kunci 1 Server & Cek DM)")
                            hasil_notif = Fore.RED + f"[MUTED/403] {label}: 1 Server dikunci otomatis & mengecek durasi mute DM."
                    else:
                        cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                        cfg["percobaan_gagal"] += 1
                        cfg["waktu_limit_dc"] = 0
                        cfg["slowmode_terakhir"] = 0
                        if r.status_code == 404:
                            cfg["token_mati"] = True
                            cfg["pesan_error"] = "HTTP 404 (ID Channel Salah / Tidak Ditemukan)"
                            cfg["waktu_kirim_berikutnya"] = 0
                            BG_STATE["last_info"] = f"❌ {label}: HTTP 404 (Channel ID Salah)"
                            tampilkan_progress_kirim(100, "GAGAL HTTP 404 (ID CHANNEL SALAH)", Fore.RED)
                            print("")
                            _catat_log_gagal(ch_id, cfg, "GAGAL HTTP 404 (Channel ID Salah / Dihapus)")
                            hasil_notif = Fore.RED + f"[GAGAL 404] {label}: ID Channel tidak valid (dihentikan)."
                        else:
                            jeda_ulang = 30 if cfg["percobaan_gagal"] <= 1 else 300
                            cfg["pesan_error"] = f"HTTP {r.status_code}"
                            cfg["waktu_kirim_berikutnya"] = time.time() + jeda_ulang
                            BG_STATE["last_info"] = f"❌ {label}: Gagal HTTP {r.status_code}"
                            tampilkan_progress_kirim(100, f"GAGAL HTTP {r.status_code}", Fore.RED)
                            print("")
                            _catat_log_gagal(ch_id, cfg, f"GAGAL HTTP {r.status_code}")
                            hasil_notif = Fore.RED + f"[GAGAL HTTP {r.status_code}] {label}. Ulang {jeda_ulang}d."
                except Exception as e:
                    cfg["status"] = "gagal"; cfg["last_st"] = "gagal"
                    cfg["percobaan_gagal"] += 1
                    jeda_ulang = 15 if cfg["percobaan_gagal"] <= 1 else 120
                    cfg["waktu_kirim_berikutnya"] = time.time() + jeda_ulang
                    tampilkan_progress_kirim(100, "GAGAL KONEKSI TERPUTUS", Fore.RED)
                    print("")
                    _catat_log_gagal(ch_id, cfg, f"ERROR KONEKSI: {e}")
                    hasil_notif = Fore.RED + f"[ERROR] {label} -> {e}. Ulang {jeda_ulang}d."
                if BG_STATE["stop_event"].is_set():
                    break
                time.sleep(1.0)
                _wj_now = int(_baca_cfg_aktif().get("waktu_jeda", waktu_jeda) or waktu_jeda)
                _ada_siap_lain = (idx < len(siap_kirim) - 1) or any(
                    cid2 != ch_id and not c2.get("token_mati") and time.time() >= max(c2.get("waktu_kirim_berikutnya", 0), c2.get("waktu_limit_dc", 0))
                    for cid2, c2 in channel_configs.items()
                )
                if _ada_siap_lain and _wj_now > 0 and cfg["status"] == "sukses":
                    _jd_tot = max(5, _wj_now) + hitung_jitter_proporsional(max(5, _wj_now), antar_pesan=True)
                    _t_end_jd = time.time() + _jd_tot
                    BG_STATE["jeda_selesai"] = _t_end_jd
                    BG_STATE["jeda_end"] = _t_end_jd
                    BG_STATE["jeda_label"] = "Menunggu jeda antar-channel"
                    jeda_antar_channel_animasi(_jd_tot, channel_configs, hasil_notif)
                    BG_STATE["jeda_selesai"] = 0
                    BG_STATE["jeda_end"] = 0
                else:
                    bersihkan_layar()
                    tampilkan_banner()
                    cetak_daftar_status(channel_configs)
                    cetak_kotak_ringkasan_akhir(BG_STATE.get("stats_token", {}), hasil_notif)
            if BG_STATE["stop_event"].is_set():
                break
            time.sleep(0.5)
            _cfg_b = _baca_cfg_aktif()
            if _cfg_b.get("human_break_aktif", True):
                _b_min_p = max(1, int(_cfg_b.get("human_break_min_pesan", 10)))
                _b_max_p = max(_b_min_p, int(_cfg_b.get("human_break_max_pesan", 15)))
                _b_min_d = max(5, int(_cfg_b.get("human_break_min_detik", 120)))
                _b_max_d = max(_b_min_d, int(_cfg_b.get("human_break_max_detik", 240)))
                _tot_ok_now = sum(v.get("ok", 0) for v in BG_STATE.get("stats_token", {}).values())
                _nxt_brk = BG_STATE.setdefault("_next_human_break", random.randint(_b_min_p, _b_max_p))
                if _tot_ok_now >= _nxt_brk and siap_kirim:
                    BG_STATE["_next_human_break"] = _tot_ok_now + random.randint(_b_min_p, _b_max_p)
                    _jeda_istirahat = random.randint(_b_min_d, _b_max_d)
                    BG_STATE["jeda_selesai"] = time.time() + _jeda_istirahat
                    BG_STATE["jeda_label"] = "Human Break (Istirahat Alami)"
                    jeda_antar_channel_animasi(_jeda_istirahat, channel_configs, Fore.YELLOW + f"[HUMAN BREAK] Istirahat alami {_jeda_istirahat}d agar aman dari deteksi bot...")
                    BG_STATE["jeda_selesai"] = 0
            _aktif_j = [c["waktu_kirim_berikutnya"] for c in channel_configs.values() if not c.get("token_mati")]
            jadwal_terdekat = min(_aktif_j) if _aktif_j else (time.time() + 15)
            if jadwal_terdekat > time.time():
                _dur_tunggu = jadwal_terdekat - time.time()
                BG_STATE["jeda_selesai"] = jadwal_terdekat
                BG_STATE["jeda_label"] = "Menunggu jadwal channel berikutnya"
                tampilkan_antrean_dan_tunggu(channel_configs, jadwal_terdekat)
                BG_STATE["jeda_selesai"] = 0
                if not BG_STATE["stop_event"].is_set() and _baca_cfg_aktif().get("auto_wake_bridge", True) and _dur_tunggu >= 3 and (time.time() - float(BG_STATE.get("_wake_ts", 0))) >= 15:
                    _cfg_al = _baca_cfg_aktif()
                    _sg = _cfg_al.get("alarm_suara_getar", True)
                    _ui_hid = bool(BG_STATE.get("_ui_hidden", True))
                    try:
                        import api_ekstra as _aek
                        _pull_age = time.time() - float(getattr(_aek, "_BR_PULL_TS", 0))
                    except Exception:
                        _pull_age = 99.0
                    if (_ui_hid and _pull_age > 1.5) or (_pull_age > 6.0):
                        BG_STATE["_wake_ts"] = time.time()
                        BG_STATE["_last_wake_ts"] = BG_STATE["_wake_ts"]
                        BG_STATE["_wake_ping"] = BG_STATE["_wake_ts"]
                        BG_STATE["_wake_notified"] = True
                        try:
                            import subprocess as _sp
                            _is_apk = ("com.petong.dc" in os.getcwd()) or ("/data/user/" in os.path.expanduser("~"))
                            if _is_apk:
                                from jnius import autoclass
                                _PA = autoclass("org.kivy.android.PythonActivity")
                                _Intent = autoclass("android.content.Intent")
                                _ac = _PA.mActivity
                                if _sg:
                                    _RM = autoclass("android.media.RingtoneManager")
                                    _uri = _RM.getDefaultUri(_RM.TYPE_ALARM) or _RM.getDefaultUri(_RM.TYPE_RINGTONE)
                                    _rt = _RM.getRingtone(_ac, _uri)
                                    if _rt:
                                        _rt.play()
                                        BG_STATE["_alarm_rt"] = _rt
                                time.sleep(1.5)
                                _i = _Intent(_ac, _PA)
                                _i.addFlags(_Intent.FLAG_ACTIVITY_NEW_TASK | _Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | _Intent.FLAG_ACTIVITY_SINGLE_TOP)
                                _ac.startActivity(_i)
                            else:
                                _sp.Popen(["termux-notification", "-i", "petong_wake", "-t", "Petong Auto-Post Siap!", "-c", "Ketuk untuk membuka halaman Auto-Post.", "--action", "termux-open-url http://127.0.0.1:18999", "--priority", "max", "--alert-once"] + (["--vibrate", "600,300,600,300,800"] if _sg else []))
                                if _sg:
                                    _sp.Popen(["termux-media-player", "play", "/data/data/com.termux/files/home/post-dc/alarm_petong.wav"])
                                    time.sleep(1.8)
                                _sp.Popen(["termux-open-url", "http://127.0.0.1:18999"])
                                _sp.Popen(["am", "start", "--user", "0", "-f", "0x10000000", "-a", "android.intent.action.VIEW", "-d", "http://127.0.0.1:18999"])
                        except Exception:
                            pass
                    try:
                        import subprocess as _sp
                        _is_apk = ("com.petong.dc" in os.getcwd()) or ("/data/user/" in os.path.expanduser("~"))
                        if _is_apk:
                            try:
                                from jnius import autoclass
                                _PA = autoclass("org.kivy.android.PythonActivity")
                                _Intent = autoclass("android.content.Intent")
                                _act = _PA.mActivity
                                _it = _Intent(_act, _act.getClass())
                                _it.addFlags(_Intent.FLAG_ACTIVITY_NEW_TASK | _Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | _Intent.FLAG_ACTIVITY_SINGLE_TOP)
                                _act.startActivity(_it)
                            except Exception:
                                _sp.Popen(["am", "start", "--activity-reorder-to-front", "-n", "com.petong.dc.petongdc/org.kivy.android.PythonActivity"])
                        else:
                            _sg_on = _baca_cfg_aktif().get("alarm_suara_getar", True)
                            pass
                            _sp.Popen(["am", "start", "-a", "android.intent.action.VIEW", "-d", "http://127.0.0.1:18999"])
                    except Exception: pass
                    time.sleep(1.5)
    finally:
        if BG_STATE.pop("_auto_catcher_run", False):
            try:
                import catcher as _ct_auto
                _ct_auto.hentikan_background_catcher()
            except Exception:
                pass
        BG_STATE["aktif"] = False
        BG_STATE["token_dipakai_autopost"] = []
        BG_STATE["layar_auto"] = False
        pulihkan_mode_terminal()

def mulai_background_autopost():
    BG_STATE["stats_token"] = {}
    pasang_smart_stdout()
    BG_STATE["layar_auto"] = True
    if BG_STATE["aktif"] and BG_STATE.get("thread") and BG_STATE["thread"].is_alive():
        return
    BG_STATE["stop_event"].clear()
    BG_STATE["aktif"] = True
    t = threading.Thread(target=_worker_autopost, name="AutoPostWorker", daemon=True)
    BG_STATE["thread"] = t
    t.start()

def jalankan():
    try:
        from lisensi import cek_akses_lisensi
        cek_akses_lisensi()
    except ImportError:
        pass
    try:
        from catcher import mulai_background_catcher
        mulai_background_catcher()
    except Exception: pass
    tampilkan_menu_awal()

if __name__ == "__main__":
    try:
        jalankan()
    except KeyboardInterrupt:
        BG_STATE["stop_event"].set()
        pulihkan_mode_terminal()
        print("\n\033[93m[INFO] Program dihentikan pengguna.\033[0m")
    finally:
        pulihkan_mode_terminal()
        try:
            subprocess.run(["termux-wake-unlock"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
