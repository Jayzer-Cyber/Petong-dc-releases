import base64, hashlib, hmac, json, os, subprocess, sys, time
from datetime import datetime, timezone, timedelta
import requests
from colorama import Fore
import threading
WEBHOOK_MONITOR = "https://discord.com/api/webhooks/1582605136549781607/5XHukLcWSZTrS5z9IIUKB6zzKtt5WmTtA05NImB0mWxwtKXJWCNYIoExFYTkSHK2swY9"
_HB_STARTED = False

def _deteksi_platform_app():
    if os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE") or os.environ.get("P4A_BOOTSTRAP"):
        return "APK"
    return "TERMUX"

_HB_STATUS_TXT = "HB:INIT"

def _resolve_discord_ip_doh():
    import urllib.request, urllib.parse, ssl, json
    ctx = ssl._create_unverified_context()
    qs = urllib.parse.urlencode({"name": "discord.com", "type": "A"})
    urls_doh = [
        "https:/" + "/".join(["", "dns.google", "resolve?" + qs]),
        "https:/" + "/".join(["", "cloudflare-dns.com", "dns-query?" + qs]),
    ]
    for u_doh in urls_doh:
        try:
            req = urllib.request.Request(u_doh, headers={"Accept": "application/dns-json", "User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, context=ctx, timeout=6).read().decode()
            data = json.loads(raw)
            for ans in data.get("Answer", []):
                if ans.get("type") == 1 and ans.get("data"):
                    return ans["data"]
        except Exception:
            pass
    return ""

def _post_webhook_bypass_dns(wh_url, payload_bytes):
    import urllib.request, ssl, socket, http.client
    hdrs = {
        "Content-Type": "application/json",
        "User-Agent": "DiscordBot (https://discord.com, 1.0)",
    }
    ctx = ssl._create_unverified_context()
    err1 = ""
    # Jalur 1: Normal HTTPS
    try:
        req = urllib.request.Request(wh_url, data=payload_bytes, headers=hdrs, method="POST")
        with urllib.request.urlopen(req, context=ctx, timeout=7) as resp:
            code = getattr(resp, "status", 204)
            if code in (200, 204):
                return code, ""
    except Exception as e1:
        err1 = str(e1)

    # Jalur 2: Bypass DNS Operator via Google/Cloudflare DoH IP + SNI discord.com
    ip_dc = _resolve_discord_ip_doh()
    if ip_dc and "discord.com" in wh_url:
        try:
            path_wh = "/" + wh_url.split("https://discord.com", 1)[1]
            raw_sock = socket.create_connection((ip_dc, 443), timeout=8)
            tls_sock = ctx.wrap_socket(raw_sock, server_hostname="discord.com")
            conn = http.client.HTTPSConnection("discord.com", 443, timeout=8)
            conn.sock = tls_sock
            hdrs_ip = dict(hdrs)
            hdrs_ip["Host"] = "discord.com"
            conn.request("POST", path_wh, body=payload_bytes, headers=hdrs_ip)
            res = conn.getresponse()
            code = res.status
            body = res.read().decode("utf-8", errors="ignore")[:80]
            conn.close()
            if code in (200, 204):
                return code, ""
            return code, body
        except Exception as e2:
            return 0, f"{err1} | DoH:{e2}"
    return 0, err1

def kirim_heartbeat_sekali(dev_id=None, mode_akses="VOUCHER"):
    global _HB_STATUS_TXT
    if not WEBHOOK_MONITOR.startswith("https://"):
        _HB_STATUS_TXT = "HB:NO_URL"
        return
    try:
        if not dev_id:
            dev_id = dapatkan_device_id()
        plat = _deteksi_platform_app()
        payload = json.dumps({
            "username": "Petong Telemetry",
            "content": f"HB|{dev_id}|{_info_perangkat()}|{mode_akses}|{int(time.time())}|{plat}"
        }).encode("utf-8")
        code, err = _post_webhook_bypass_dns(WEBHOOK_MONITOR, payload)
        if code in (200, 204):
            _HB_STATUS_TXT = f"HB:OK({dev_id[-4:]})"
        else:
            _HB_STATUS_TXT = f"HB:E{code}:{err[:40]}"
    except Exception as ex:
        _HB_STATUS_TXT = f"HB:EX:{str(ex)[:40]}"

def mulai_heartbeat_background(dev_id=None, mode_akses="VOUCHER"):
    if globals().get("_HB_THREAD_ALIVE"):
        return
    globals()["_HB_THREAD_ALIVE"] = True
    def _loop():
        did_aktif = dev_id or dapatkan_device_id()
        while True:
            kirim_heartbeat_sekali(did_aktif, mode_akses)
            if mode_akses == "FREE_PROMO":
                ok_bg, msg_bg, _ = cek_server_dan_exp(did_aktif, 0)
                if not ok_bg and msg_bg in ("PROMO_HABIS", "MAINTENANCE_AKTIF"):
                    print(Fore.RED + "[!] Masa promosi Anda telah berakhir. Silakan buka ulang aplikasi & masukkan voucher berbayar.")
                    os._exit(0)
            time.sleep(150)
    threading.Thread(target=_loop, name="LicenseHeartbeat", daemon=True).start()


def mulai_heartbeat_background(dev_id=None, mode_akses="VOUCHER"):
    global _HB_STARTED
    if _HB_STARTED: return
    _HB_STARTED = True
    def _loop():
        did_aktif = dev_id or dapatkan_device_id()
        while True:
            kirim_heartbeat_sekali(did_aktif, mode_akses)
            if mode_akses == "FREE_PROMO":
                ok_bg, msg_bg, _ = cek_server_dan_exp(did_aktif, 0)
                if not ok_bg and msg_bg in ("PROMO_HABIS", "MAINTENANCE_AKTIF"):
                    print(Fore.RED + "[!] Masa promosi Anda telah berakhir. Silakan buka ulang aplikasi & masukkan voucher berbayar.")
                    os._exit(0)
            time.sleep(150)
    threading.Thread(target=_loop, name="LicenseHeartbeat", daemon=True).start()

def mulai_heartbeat_background(dev_id=None, mode_akses="VOUCHER"):
    global _HB_STARTED
    if _HB_STARTED: return
    _HB_STARTED = True
    def _loop():
        did_aktif = dev_id or dapatkan_device_id()
        while True:
            kirim_heartbeat_sekali(did_aktif, mode_akses)
            if mode_akses == "FREE_PROMO":
                ok_bg, msg_bg, _ = cek_server_dan_exp(did_aktif, 0)
                if not ok_bg and msg_bg in ("PROMO_HABIS", "MAINTENANCE_AKTIF"):
                    print(Fore.RED + "[!] Masa promosi Anda telah berakhir. Silakan buka ulang aplikasi & masukkan voucher berbayar.")
                    os._exit(0)
            time.sleep(150)
    threading.Thread(target=_loop, name="LicenseHeartbeat", daemon=True).start()

def mulai_heartbeat_background(dev_id, mode_akses="VOUCHER"):
    global _HB_STARTED
    if _HB_STARTED: return
    _HB_STARTED = True
    def _loop():
        while True:
            kirim_heartbeat_sekali(dev_id, mode_akses)
            if mode_akses == "FREE_PROMO":
                ok_bg, msg_bg, _ = cek_server_dan_exp(dev_id, 0)
                if not ok_bg and msg_bg in ("PROMO_HABIS", "MAINTENANCE_AKTIF"):
                    print(Fore.RED + "\n\n[!] Masa promosi Anda telah berakhir. Silakan buka ulang aplikasi & masukkan voucher berbayar.")
                    os._exit(0)
            time.sleep(600)
    threading.Thread(target=_loop, name="LicenseHeartbeat", daemon=True).start()

def _paksa_sinkron_ota_awal():
    try:
        import sys, shutil
        for _m_nm in ("ui_web", "main", "__main__"):
            _m = sys.modules.get(_m_nm)
            if _m and hasattr(_m, "_get_rd"):
                _rd = _m._get_rd()
                _ota = os.path.join(_rd, "ota_updates")
                if os.path.isdir(_ota):
                    for _fn in ("ui_web.py", "api_ekstra.py", "engine_autopost.py", "safety_guard.py"):
                        _sp = os.path.join(_ota, _fn)
                        if os.path.isfile(_sp) and os.path.getsize(_sp) > 500:
                            shutil.copyfile(_sp, os.path.join(_rd, _fn))
                break
    except Exception:
        pass

_paksa_sinkron_ota_awal()

RAHASIA_ADMIN = b"POSTDC_KUNCI_RAHASIA_2026_99812"
KONTAK_ADMIN = "0818-0844-2098"
FILE_LISENSI = ".lisensi.dat"
FILE_AKTIVASI = ".aktivasi.dat"
URL_STATUS_ONLINE = "https://api.github.com/repos/Jayzer-Cyber/Auto-Post-Chanel-DC/contents/lisensi_status.json"
LEBAR_KOTAK = 50

def _garis_atas():
    print(Fore.CYAN + "╔" + ("═" * LEBAR_KOTAK) + "╗")

def _garis_tengah():
    print(Fore.CYAN + "╠" + ("═" * LEBAR_KOTAK) + "╣")

def _garis_bawah():
    print(Fore.CYAN + "╚" + ("═" * LEBAR_KOTAK) + "╝")

def _cetak_baris(teks_warna, panjang_asli, rata_tengah=False):
    ruang = LEBAR_KOTAK - 2
    if rata_tengah:
        kiri = max(0, (ruang - panjang_asli) // 2)
        kanan = max(0, ruang - panjang_asli - kiri)
        print(Fore.CYAN + "║ " + (" " * kiri) + teks_warna + (" " * kanan) + Fore.CYAN + " ║")
    else:
        sisa = max(0, ruang - panjang_asli)
        print(Fore.CYAN + "║ " + teks_warna + (" " * sisa) + Fore.CYAN + " ║")

def _baca_build_prop():
    props = {}
    for bp in ("/system/build.prop", "/vendor/build.prop"):
        try:
            if os.path.exists(bp):
                with open(bp, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if "=" in line and not line.startswith("#"):
                            k, v = line.strip().split("=", 1)
                            props[k.strip()] = v.strip()
        except Exception:
            pass
    return props

def _info_perangkat():
    try:
        props = _baca_build_prop()
        mdl = props.get("ro.product.model") or props.get("ro.product.vendor.model") or os.environ.get("HOSTNAME", "")
        if mdl:
            return mdl[:24]
    except Exception:
        pass
    return "Android-Device"

def dapatkan_device_id():
    # Cek file device_id persisten dulu agar 100% unik & bebas subprocess
    kandidat_file = []
    for base in (os.getcwd(), os.path.expanduser("~"), os.environ.get("ANDROID_PRIVATE", "")):
        if base and os.path.isdir(base):
            kandidat_file.append(os.path.join(base, ".petong_dev_id"))
    for fp in kandidat_file:
        try:
            if os.path.exists(fp):
                val = open(fp, "r", encoding="utf-8").read().strip()
                if val.startswith("DC-") and len(val) >= 12:
                    return val
        except Exception:
            pass
    import uuid
    props = _baca_build_prop()
    sumber = [
        props.get("ro.product.model", ""),
        props.get("ro.build.id", ""),
        props.get("ro.build.fingerprint", ""),
        os.path.expanduser("~"),
        str(uuid.getnode()),
    ]
    sumber = [x for x in sumber if x]
    h = hashlib.sha256("|".join(sumber).encode()).hexdigest().upper()
    did_baru = f"DC-{h[:4]}-{h[4:8]}-{h[8:12]}"
    for fp in kandidat_file:
        try:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(did_baru)
            break
        except Exception:
            pass
    return did_baru


def ambil_waktu_online():
    for url in ["https://discord.com", "https://google.com"]:
        try:
            r = requests.head(url, timeout=8)
            tgl = r.headers.get("Date")
            if tgl:
                dt = datetime.strptime(tgl, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=timezone.utc)
                return int(dt.timestamp())
        except Exception:
            continue
    return None

def tampilkan_layar_maintenance():
    os.system("clear")
    _garis_atas()
    judul = "PEMELIHARAAN SISTEM (MAINTENANCE)"
    _cetak_baris(Fore.YELLOW + judul, len(judul), rata_tengah=True)
    _garis_tengah()
    pesan_baris = [
        "Mohon maaf atas ketidaknyamanannya.",
        "Saat ini sistem sedang dalam tahap",
        "pemeliharaan dan pembaruan fitur oleh",
        "Admin demi meningkatkan kenyamanan Anda.",
        "",
        "Masa sewa lisensi Anda tetap aman.",
        "Silakan buka kembali aplikasi beberapa",
        "saat lagi. Terima kasih atas pengertiannya.",
    ]
    for baris in pesan_baris:
        _cetak_baris(Fore.WHITE + baris, len(baris))
    _garis_tengah()
    kontak_tampil = f"Info Admin : {KONTAK_ADMIN[:31]}"
    _cetak_baris(Fore.CYAN + kontak_tampil, len(kontak_tampil))
    _garis_bawah()
    os._exit(0)

def cek_server_dan_exp(dev_id, exp_lokal):
    """
    Mengecek status ON/OFF & sinkronisasi exp_ts dari GitHub jika mode_online aktif.
    """
    exp_final = exp_lokal
    try:
        sep_u = "&" if "?" in URL_STATUS_ONLINE else "?"
        r = requests.get(f"{URL_STATUS_ONLINE}{sep_u}t={int(time.time())}", headers={"Accept": "application/vnd.github.raw+json", "Cache-Control": "no-cache"}, timeout=8)
        if r.status_code != 200:
            return True, "Offline fallback", exp_final
        data = r.json()
        if isinstance(data, dict) and "content" in data and data.get("encoding") == "base64":
            data = json.loads(base64.b64decode(data["content"]).decode("utf-8"))
        if isinstance(data, dict):
            globals()["_DON_WORLD"] = str(data.get("donasi_world") or "PETONGDONATE").strip()
            globals()["_DON_EWALLET"] = str(data.get("donasi_ewallet") or "081808442098").strip()
            globals()["_DON_QR"] = str(data.get("donasi_qr_url") or "").strip()
            globals()["_TEMA_APP"] = str(data.get("tema_app") or "default").strip()
            globals()["_TEMA_BG"] = str(data.get("tema_bg_url") or "").strip()
            globals()["_TEMA_VID"] = str(data.get("tema_video_url") or "").strip()
            globals()["_TEMA_BGM"] = str(data.get("tema_bgm_url") or "").strip()
        if not data.get("mode_online", True):
            return True, "Mode Offline Aktif", exp_final
        if data.get("maintenance", False):
            if dev_id not in data.get("maintenance_whitelist", []):
                return False, "MAINTENANCE_AKTIF", exp_final
        if not data.get("voucher_wajib", True):
            if dev_id in data.get("promo_blocked", []):
                return False, "PROMO_HABIS", exp_final
            globals()["_IS_FREE_PROMO"] = True
            return True, "FREE_PROMO", 0
        users_map = data.get("users", {})
        if dev_id in users_map:
            info = users_map[dev_id]
            if isinstance(info, dict):
                if not info.get("aktif", True):
                    return False, "Akses perangkat ini dinonaktifkan (OFF) oleh Admin!", exp_final
                srv_exp = int(info.get("exp_ts", 0))
                if srv_exp > 0:
                    exp_final = srv_exp
            elif not bool(info):
                return False, "Akses perangkat ini dinonaktifkan (OFF) oleh Admin!", exp_final
    except Exception:
        pass
    return True, "OK", exp_final

def muat_atau_buat_exp_lokal(token_str, nilai_angka, waktu_sekarang):
    """
    Mendukung 2 format token:
    - Format Baru (First-Use): nilai_angka <= 36500 (jumlah hari sewa, aktif saat pertama kali dipakai)
    - Format Lama (Fixed-Exp): nilai_angka > 36500 (timestamp kedaluwarsa tetap)
    """
    if nilai_angka > 36500:
        return nilai_angka

    durasi_detik = nilai_angka * 86400
    h_tok = hashlib.sha256(token_str.strip().encode()).hexdigest()[:16]
    if os.path.exists(FILE_AKTIVASI):
        try:
            d = json.load(open(FILE_AKTIVASI, "r", encoding="utf-8"))
            if d.get("hash") == h_tok and int(d.get("exp_ts", 0)) > 0:
                return int(d["exp_ts"])
        except Exception:
            pass

    exp_baru = int(waktu_sekarang) + durasi_detik
    try:
        with open(FILE_AKTIVASI, "w", encoding="utf-8") as f:
            json.dump({"hash": h_tok, "activated_at": int(waktu_sekarang), "exp_ts": exp_baru}, f)
    except Exception:
        pass
    return exp_baru

def verifikasi_token_lisensi(token_str, dev_id, waktu_sekarang):
    try:
        raw = base64.urlsafe_b64decode(token_str.strip().encode()).decode()
        bagian = raw.split("|")
        if len(bagian) != 4:
            return False, "Format token tidak valid.", 0
        t_dev, t_val_str, t_salt, t_sig = bagian
        if t_dev != dev_id:
            return False, "Token ini terdaftar untuk perangkat (HP) lain!", 0
        payload = f"{t_dev}|{t_val_str}|{t_salt}".encode()
        sig_benar = hmac.new(RAHASIA_ADMIN, payload, hashlib.sha256).hexdigest()[:24]
        if not hmac.compare_digest(t_sig, sig_benar):
            return False, "Tanda tangan lisensi palsu atau rusak!", 0

        exp_ts = muat_atau_buat_exp_lokal(token_str, int(t_val_str), waktu_sekarang)
        ok_srv, msg_srv, exp_ts = cek_server_dan_exp(dev_id, exp_ts)
        if not ok_srv:
            return False, msg_srv, exp_ts

        # Simpan pembaruan exp_ts dari server ke lokal (baik diperpanjang maupun dikurangi)
        try:
            h_tok = hashlib.sha256(token_str.strip().encode()).hexdigest()[:16]
            with open(FILE_AKTIVASI, "w", encoding="utf-8") as f:
                json.dump({"hash": h_tok, "activated_at": int(waktu_sekarang), "exp_ts": exp_ts}, f)
        except Exception:
            pass

        if waktu_sekarang >= exp_ts:
            return False, "Masa sewa lisensi Anda telah HABIS!", exp_ts
        return True, "Lisensi Aktif", exp_ts
    except Exception:
        return False, "Kode token rusak atau salah ketik.", 0

def format_sisa_sewa(exp_ts, waktu_sekarang):
    sisa = max(0, int(exp_ts - waktu_sekarang))
    hari = sisa // 86400
    jam = (sisa % 86400) // 3600
    menit = (sisa % 3600) // 60
    detik = sisa % 60
    return f"{hari} Hari {jam} Jam {menit} Menit {detik} Detik"

def ambil_exp_timestamp():
    if globals().get("_IS_FREE_PROMO", False):
        return None
    if os.path.exists(FILE_AKTIVASI):
        try:
            d = json.load(open(FILE_AKTIVASI, "r", encoding="utf-8"))
            if int(d.get("exp_ts", 0)) > 0:
                return int(d["exp_ts"])
        except Exception:
            pass
    if os.path.exists(FILE_LISENSI):
        try:
            saved_token = open(FILE_LISENSI, "r", encoding="utf-8").read().strip()
            raw = base64.urlsafe_b64decode(saved_token.encode()).decode()
            val = int(raw.split("|"))
            if val > 36500:
                return val
        except Exception:
            pass
    return None

def ambil_info_sisa_sewa():
    exp_ts = ambil_exp_timestamp()
    return format_sisa_sewa(exp_ts, time.time()) if exp_ts else None

def cek_akses_lisensi():
    dev_id = dapatkan_device_id()
    ok_init, msg_init, _ = cek_server_dan_exp(dev_id, 0)
    if not ok_init and msg_init == "MAINTENANCE_AKTIF":
        tampilkan_layar_maintenance()
    if ok_init and msg_init == "FREE_PROMO":
        mulai_heartbeat_background(dev_id, "FREE_PROMO")
        os.system("clear")
        _garis_atas()
        _cetak_baris(Fore.GREEN + "MODE PROMOSI GRATIS AKTIF (TANPA VOUCHER)", 41, rata_tengah=True)
        _garis_tengah()
        _cetak_baris(Fore.WHITE + "Saat ini aplikasi bebas akses (Promosi).", 40)
        _cetak_baris(Fore.CYAN + f"Device ID : {dev_id}", 12 + len(dev_id))
        _garis_bawah()
        time.sleep(2)
        return True
    mulai_heartbeat_background(dev_id, "VOUCHER")
    waktu_now = ambil_waktu_online()
    if waktu_now is None:
        print(Fore.RED + "[Error] Gagal memverifikasi waktu server. Pastikan koneksi internet aktif!")
        sys.exit()

    if os.path.exists(FILE_LISENSI):
        try:
            saved_token = open(FILE_LISENSI, "r", encoding="utf-8").read().strip()
            ok, msg, exp_ts = verifikasi_token_lisensi(saved_token, dev_id, waktu_now)
            if ok:
                return format_sisa_sewa(exp_ts, waktu_now)
            else:
                if msg == "MAINTENANCE_AKTIF":
                    tampilkan_layar_maintenance()
                if "palsu" in msg or "perangkat (HP) lain" in msg:
                    os.remove(FILE_LISENSI)
                    if os.path.exists(FILE_AKTIVASI):
                        os.remove(FILE_AKTIVASI)
                print(Fore.RED + f"\n[LISENSI] {msg}")
                time.sleep(2)
        except Exception:
            pass

    while True:
        os.system("clear")
        _garis_atas()
        judul = "AKTIVASI LISENSI AUTO-POST DISCORD"
        _cetak_baris(Fore.WHITE + judul, len(judul), rata_tengah=True)
        _garis_tengah()
        b_dev = f"Device ID HP : {dev_id}"
        _cetak_baris(f"{Fore.WHITE}Device ID HP : {Fore.YELLOW}{dev_id}", len(b_dev))
        kontak_tampil = KONTAK_ADMIN[:31]
        b_adm = f"Kontak Admin : {kontak_tampil}"
        _cetak_baris(f"{Fore.WHITE}Kontak Admin : {Fore.GREEN}{kontak_tampil}", len(b_adm))
        _garis_tengah()
        for idx_p, p in enumerate(["Cara Aktivasi Lisensi:", "1. Salin Device ID HP Anda di atas.", "2. Kirim ke Kontak Admin untuk order sewa.", "3. Tempel Token Lisensi di bawah ini."]):
            _cetak_baris(Fore.CYAN + p if idx_p == 0 else Fore.WHITE + p, len(p))
        _garis_bawah()

        tkn = input(Fore.GREEN + "\n ➤ Tempel Token Lisensi (ketik 'keluar' batal): " + Fore.WHITE).strip()
        if tkn.lower() == "keluar":
            sys.exit()

        waktu_now = ambil_waktu_online() or waktu_now
        ok, msg, exp_ts = verifikasi_token_lisensi(tkn, dev_id, waktu_now)
        if ok:
            with open(FILE_LISENSI, "w", encoding="utf-8") as f:
                f.write(tkn)
            info_sewa = format_sisa_sewa(exp_ts, waktu_now)
            print(Fore.GREEN + f"\n ✔ Aktivasi Berhasil! Masa aktif mulai berjalan: {info_sewa}")
            time.sleep(2)
            return info_sewa
        else:
            print(Fore.RED + f"\n ✘ Gagal: {msg}")
            time.sleep(2)


def cek_status_lisensi_ui():
    try:
        mulai_heartbeat_background()
    except Exception:
        pass
    dev_id = dapatkan_device_id()
    ok_srv, msg_srv, _ = cek_server_dan_exp(dev_id, 0)
    dw = globals().get("_DON_WORLD", "PETONGDONATE")
    de = globals().get("_DON_EWALLET", "081808442098")
    dq = globals().get("_DON_QR", "")
    ta = globals().get("_TEMA_APP", "default")
    tb = globals().get("_TEMA_BG", "")
    tv = globals().get("_TEMA_VID", "")
    tbgm = globals().get("_TEMA_BGM", "")
    if not ok_srv and msg_srv == "MAINTENANCE_AKTIF":
        return {"lis_status": "MAINT", "lis_msg": "Server Maintenance.", "maint_bgm": globals().get("_MAINT_BGM", ""), "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}
    _res_promo = {"lis_status": "OK", "lis_msg": "Mode Promo Aktif (Gratis)", "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}
    if ok_srv and msg_srv == "FREE_PROMO":
        globals()["_LAST_OK_PROMO"] = (time.time(), _res_promo)
        try:
            json.dump({"ts": time.time(), "data": _res_promo}, open(".promo_cache.json", "w", encoding="utf-8"))
        except Exception:
            pass
        return _res_promo
    if msg_srv not in ("MAINTENANCE_AKTIF", "PROMO_HABIS"):
        _mem_p = globals().get("_LAST_OK_PROMO")
        if _mem_p and (time.time() - _mem_p[0]) < 21600:
            return _mem_p[1]
        if os.path.exists(".promo_cache.json"):
            try:
                _fc_p = json.load(open(".promo_cache.json", "r", encoding="utf-8"))
                if (time.time() - float(_fc_p.get("ts", 0))) < 21600 and isinstance(_fc_p.get("data"), dict):
                    return _fc_p["data"]
            except Exception:
                pass
    waktu_now = ambil_waktu_online() or time.time()
    if os.path.exists(FILE_LISENSI):
        try:
            tok = open(FILE_LISENSI, "r", encoding="utf-8").read().strip()
            ok, msg, exp_ts = verifikasi_token_lisensi(tok, dev_id, waktu_now)
            if ok:
                return {"lis_status": "OK", "lis_msg": format_sisa_sewa(exp_ts, waktu_now), "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}
            return {"lis_status": "EXPIRED", "lis_msg": msg, "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}
        except Exception as e:
            return {"lis_status": "ERR", "lis_msg": str(e), "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}
    return {"lis_status": "UNLICENSED", "lis_msg": "Masukkan kode lisensi / voucher.", "dev_id": dev_id, "admin": KONTAK_ADMIN, "donasi_world": dw, "donasi_ewallet": de, "donasi_qr_url": dq, "tema_app": ta, "tema_bg_url": tb, "tema_video_url": tv, "tema_bgm_url": tbgm}

def aktivasi_token_ui(token_input):
    tkn = (token_input or "").strip()
    if not tkn: return False, "Kode voucher kosong!"
    dev_id = dapatkan_device_id()
    waktu_now = ambil_waktu_online() or time.time()
    ok, msg, exp_ts = verifikasi_token_lisensi(tkn, dev_id, waktu_now)
    if ok:
        open(FILE_LISENSI, "w", encoding="utf-8").write(tkn)
        return True, f"Aktif: {format_sisa_sewa(exp_ts, waktu_now)}"
    return False, msg

# === PETONG_OTA_PERSIST_GUARD_START ===
def _petong_sync_ota_persist():
    import os as _os, json as _json, sys as _sys
    try:
        _md = _os.path.dirname(_os.path.abspath(__file__))
        _rd = _os.path.dirname(_md) if _os.path.basename(_md) == "ota_updates" else _md
        _cands = [_os.path.join(_md, "ota_local.json"), _os.path.join(_rd, "ota_local.json"), _os.path.join(_rd, "ota_updates", "ota_local.json")]
        _vt = lambda s: tuple(int(x) for x in str(s).strip().lstrip("v").split("."))
        _best = "7.1.97"
        for _p in _cands:
            try:
                if _os.path.exists(_p) and _os.path.getsize(_p) > 5:
                    with open(_p, "r", encoding="utf-8") as _f:
                        _v = str(_json.load(_f).get("version", "")).strip()
                    if _v and _vt(_v) > _vt(_best): _best = _v
            except Exception: pass
        for _p in _cands:
            try:
                _os.makedirs(_os.path.dirname(_p), exist_ok=True)
                _tmp = _p + ".tmp"
                with open(_tmp, "w", encoding="utf-8") as _fw:
                    _json.dump({"version": _best}, _fw)
                    _fw.flush()
                    _os.fsync(_fw.fileno())
                _os.replace(_tmp, _p)
            except Exception: pass
        for _mn in ("main", "__main__"):
            _m = _sys.modules.get(_mn)
            if _m and hasattr(_m, "OTA_VER_BAWAAN") and _vt(_best) > _vt(getattr(_m, "OTA_VER_BAWAAN", "0.0.0")):
                setattr(_m, "OTA_VER_BAWAAN", _best)
    except Exception: pass

_petong_sync_ota_persist()
# === PETONG_OTA_PERSIST_GUARD_END ===

try:
    mulai_heartbeat_background()
except Exception:
    pass
