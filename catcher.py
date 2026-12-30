import re
import json, os, subprocess, threading, time, requests
from colorama import Fore
from utils import bersihkan_layar, tampilkan_banner
from ui_input import input_menyatu
from safety_guard import bersihkan_memori_ringan, is_token_cooldown, is_token_terkunci, request_aman, simulasi_mengetik

BASE_API = "https://discord.com" + "/api/v9"
WEB_CH = "https://discord.com"
_CATCHER_RD = os.getcwd()
def set_dir_catcher(p):
    global _CATCHER_RD
    if p and os.path.isdir(p): _CATCHER_RD = p

CATCHER_STATE = {
    "aktif": False, "thread": None, "stop_event": threading.Event(),
    "last_dm_ids": {}, "last_mention_ids": {}, "user_ids": {},
    "usernames": {}, "total_tertangkap": 0, "replied_cd": {}, "riwayat": [],
}

def _baca_config():
    try:
        with open(os.path.join(_CATCHER_RD, "config.json") if os.path.exists(os.path.join(_CATCHER_RD, "config.json")) else "config.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _simpan_config(cfg):
    with open(os.path.join(_CATCHER_RD, "config.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def _baca_tokens():
    tp = next((os.path.join(b, fn) for b in (_CATCHER_RD, os.getcwd()) for fn in ("tokens.txt", "token.txt") if os.path.exists(os.path.join(b, fn)) and os.path.getsize(os.path.join(b, fn)) > 5), "")
    if not tp: return []
    with open(tp, "r", encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]

def _kirim_notif_hp(judul, isi):
    try:
        subprocess.run(["termux-notification", "--title", judul, "--content", isi, "--priority", "high"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        subprocess.run(["termux-vibrate", "-d", "300"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
    except Exception:
        pass

def _kirim_webhook(wh_url, tipe, akun, pengirim, isi, link, asal):
    if not wh_url:
        return False
    payload = {
        "username": "Petong Lead Catcher",
        "embeds": [{
            "title": f"🔔 {tipe} TERDETEKSI!",
            "color": 0x00FF7F if tipe == "DM MASUK" else 0xFFD700,
            "fields": [
                {"name": "👤 Akun Penerima", "value": f"`{akun}`", "inline": True},
                {"name": "💬 Dari Pembeli", "value": f"**{pengirim}**", "inline": True},
                {"name": "📍 Lokasi", "value": asal, "inline": False},
                {"name": "📝 Isi Pesan", "value": f"```{isi[:950]}```", "inline": False},
                {"name": "🔗 Akses Cepat", "value": f"[Buka Pesan di Discord]({link})", "inline": False},
            ],
            "footer": {"text": "Petong Auto-Post • DM & Mention Catcher"},
        }],
    }
    try:
        return requests.post(wh_url, json=payload, timeout=10).status_code in (200, 204)
    except Exception:
        return False

def _profil_token(tok):
    if tok in CATCHER_STATE["user_ids"]: return CATCHER_STATE["user_ids"][tok], CATCHER_STATE["usernames"][tok]
    import base64 as _b
    uid = ""
    pt = tok.strip().split(".")
    if len(pt) == 3:
        try: uid = _b.b64decode(pt[0] + "==").decode("utf-8", errors="ignore")
        except Exception: pass
    un = f"ID:{uid[-6:]}" if uid.isdigit() else "User"
    for b in (_CATCHER_RD, os.getcwd()):
        np = os.path.join(b, "token_names.json")
        if os.path.exists(np):
            try:
                nm = str(json.load(open(np, encoding="utf-8")).get(uid, "")).strip()
                if nm: un = nm.lstrip("@"); break
            except Exception: pass
    if uid.isdigit(): CATCHER_STATE["user_ids"][tok], CATCHER_STATE["usernames"][tok] = uid, un
    return (uid if uid.isdigit() else ""), un

def _baca_clipboard_sistem():
    perintah_baca = [
        ["termux-clipboard-get"],
        ["xclip", "-o", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--output"],
        ["pbpaste"],
        ["powershell", "-command", "Get-Clipboard"]
    ]
    for cmd in perintah_baca:
        try:
            hasil = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=3)
            return hasil.decode("utf-8", errors="ignore").strip()
        except Exception:
            continue
    return None

def _salin_clipboard_aman(teks):
    try:
        from sniper_core import salin_ke_clipboard
        if teks:
            salin_ke_clipboard(str(teks))
            return True
    except Exception:
        pass
    return False

def _proses_remote_command(tok, cid, sender_id, konten):
    cfg = _baca_config()
    if not cfg.get("remote_ctrl_aktif", False):
        return False
    owner_id = str(cfg.get("remote_owner_id", "")).strip()
    semua_uid = set(CATCHER_STATE.get("user_ids", {}).values())
    if sender_id != owner_id and sender_id not in semua_uid:
        return False

    teks_asli = konten.strip()
    cmd = teks_asli.lower()
    if not cmd.startswith("!"):
        return False

    from bg_state import BG_STATE
    balas = ""

    if cmd in ("!help", "!menu"):
        balas = (
            "🤖 **PETONG REMOTE CONTROL (FULL EDITION)**\n"
            "**[Kontrol Utama]**\n"
            "• `!status` : Cek status Auto-Post, Sniper & Token\n"
            "• `!start` / `!stop` : Jalankan / Hentikan Auto-Post\n"
            "• `!smartclean on/off` : Saklar Anti-Double Post\n"
            "• `!clean` : Bersihkan pesan duplikat sekarang\n"
            "• `!health` : Cek kesehatan & limit semua token\n"
            "**[Auto-Reply DM]**\n"
            "• `!autoreply on/off` : Nyalakan / Matikan Auto-Reply\n"
            "• `!setreply <teks>` : Ubah teks balasan otomatis DM\n"
            "**[Vend Sniper & Watchlist]**\n"
            "• `!sniper on/off` : Nyalakan / Matikan Live Radar\n"
            "• `!watch list` : Lihat daftar watchlist (+auto copy)\n"
            "• `!watch add <item> <harga>` : Tambah target sniper\n"
            "• `!watch del <item>` : Hapus target sniper\n"
            "• `!blacklist <kata>` : Tambah filter anti-fake price\n"
            "**[Manajemen Pesan]**\n• `!pesan <kata>` : Cek/Ubah pesan per subkategori\n**[Clipboard Perangkat]**\n"
            "• `!clip` : Ambil isi clipboard perangkat saat ini\n"
            "• `!clip <teks>` : Salin teks ke clipboard perangkat"
        )
    elif cmd == "!status":
        st_ap = "AKTIF 🟢" if BG_STATE.get("aktif") else "MATI 🔴"
        st_ar = "ON 🟢" if cfg.get("autoreply_dm_aktif") else "OFF 🔴"
        st_sc = "ON 🟢" if cfg.get("smart_clean") else "OFF 🔴"
        try:
            from sniper_radar import SNIPER_STATE
            st_sn = "AKTIF 🟢" if SNIPER_STATE.get("aktif") else "MATI 🔴"
        except Exception:
            st_sn = "OFF 🔴"
        stats = BG_STATE.get("stats_token", {})
        tk_txt = ", ".join([f"Tk#{k}: {v.get('ok',0)}OK/{v.get('limit',0)}Lmt" for k, v in sorted(stats.items())]) or "Belum ada data"
        balas = f"📊 **STATUS BOT TERKINI**\n• Auto-Post  : {st_ap}\n• Vend Sniper: {st_sn}\n• Auto-Reply : {st_ar}\n• Smart Clean: {st_sc}\n• Lead Catch : {CATCHER_STATE.get('total_tertangkap', 0)} pesan\n• Statistik  : {tk_txt}"
    elif cmd in ("!start", "!resume"):
        if BG_STATE.get("aktif"):
            balas = "ℹ️ Auto-Post sudah dalam keadaan **AKTIF**."
        else:
            from main import mulai_background_autopost
            mulai_background_autopost()
            balas = "✅ Auto-Post berhasil **DINYALAKAN** dari jarak jauh!"
    elif cmd in ("!stop", "!pause"):
        if not BG_STATE.get("aktif"):
            balas = "ℹ️ Auto-Post sudah dalam keadaan **MATI**."
        else:
            BG_STATE["stop_event"].set()
            balas = "🛑 Perintah **STOP** dikirim ke Auto-Post!"
    elif cmd in ("!autoreply on", "!ar on"):
        cfg["autoreply_dm_aktif"] = True; _simpan_config(cfg)
        balas = "✅ Auto-Reply DM Pembeli: **ON**"
    elif cmd in ("!autoreply off", "!ar off"):
        cfg["autoreply_dm_aktif"] = False; _simpan_config(cfg)
        balas = "🛑 Auto-Reply DM Pembeli: **OFF**"
    elif cmd.startswith("!setreply "):
        teks_baru = teks_asli[10:].strip()
        if not teks_baru:
            balas = "❌ Masukkan teks balasan baru. Contoh: `!setreply Halo, stok ready!`"
        else:
            cfg["autoreply_dm_teks"] = teks_baru; _simpan_config(cfg)
            _salin_clipboard_aman(teks_baru)
            balas = f"✅ Teks Auto-Reply diperbarui *(tersalin ke clipboard)*:\n`{teks_baru[:300]}`"
    elif cmd == "!break" or cmd.startswith("!break "):
        arg_b = cmd[6:].strip()
        if not arg_b:
            st_b = "ON 🟢" if cfg.get("human_break_aktif", True) else "OFF 🔴"
            balas = (
                f"☕ **PENGATURAN HUMAN BREAK** ({st_b})\n"
                f"• Target Pesan : `{cfg.get('human_break_min_pesan', 12)} - {cfg.get('human_break_max_pesan', 18)}` pesan\n"
                f"• Durasi Jeda  : `{cfg.get('human_break_min_detik', 60)} - {cfg.get('human_break_max_detik', 150)}` detik\n\n"
                f"💡 Ubah: `!break <min_pesan> <max_pesan> <min_detik> <max_detik>`\n"
                f"💡 Contoh: `!break 10 15 120 300` atau `!break on/off`"
            )
        elif arg_b == "on":
            cfg["human_break_aktif"] = True; _simpan_config(cfg)
            balas = "✅ Human Break: **ON**"
        elif arg_b == "off":
            cfg["human_break_aktif"] = False; _simpan_config(cfg)
            balas = "🛑 Human Break: **OFF**"
        else:
            p_b = arg_b.split()
            if len(p_b) == 4 and all(x.isdigit() for x in p_b):
                cfg["human_break_aktif"] = True
                cfg["human_break_min_pesan"] = int(p_b[0])
                cfg["human_break_max_pesan"] = max(int(p_b[0]), int(p_b[1]))
                cfg["human_break_min_detik"] = int(p_b[2])
                cfg["human_break_max_detik"] = max(int(p_b[2]), int(p_b[3]))
                _simpan_config(cfg)
                balas = f"✅ Human Break diatur: setiap **{cfg['human_break_min_pesan']}-{cfg['human_break_max_pesan']} pesan**, istirahat **{cfg['human_break_min_detik']}-{cfg['human_break_max_detik']} detik**."
            else:
                balas = "❌ Format salah! Gunakan: `!break <min_pesan> <max_pesan> <min_detik> <max_detik>`"
    elif cmd in ("!smartclean on", "!sc on"):
        cfg["smart_clean"] = True; _simpan_config(cfg)
        balas = "✅ Smart Clean: **ON**"
    elif cmd in ("!smartclean off", "!sc off"):
        cfg["smart_clean"] = False; _simpan_config(cfg)
        balas = "🛑 Smart Clean: **OFF**"
    elif cmd == "!clean":
        try:
            from dup_cleaner import bersihkan_duplikat_global
            threading.Thread(target=bersihkan_duplikat_global, daemon=True).start()
            balas = "🧹 Pembersihan pesan duplikat global sedang berjalan!"
        except Exception as e:
            balas = f"❌ Gagal menjalankan pembersih duplikat: `{e}`"
    elif cmd in ("!health", "!token", "!tokens"):
        tokens = _baca_tokens()
        if not tokens:
            balas = "⚠️ Tidak ada token di `token.txt`."
        else:
            baris_tk = []
            for idx, t in enumerate(tokens, 1):
                _, uname = _profil_token(t)
                st = "🔒 TERKUNCI" if is_token_terkunci(t) else ("⏳ COOLDOWN" if is_token_cooldown(t) else "🟢 SEHAT")
                baris_tk.append(f"• **Tk#{idx}** (`{uname}`): {st}")
            balas = "🩺 **KESEHATAN MULTI-TOKEN**\n" + "\n".join(baris_tk)
    elif cmd in ("!sniper on", "!sniper off"):
        try:
            from sniper_radar import SNIPER_STATE, mulai_background_sniper, hentikan_background_sniper
            if cmd == "!sniper on":
                if SNIPER_STATE.get("aktif"): balas = "ℹ️ Vend Sniper sudah **AKTIF**."
                else: mulai_background_sniper(); balas = "🎯 Live Radar Vend Sniper **DINYALAKAN**!"
            else:
                if not SNIPER_STATE.get("aktif"): balas = "ℹ️ Vend Sniper sudah **MATI**."
                else: hentikan_background_sniper(); balas = "🛑 Live Radar Vend Sniper **DIMATIKAN**!"
        except Exception as e:
            balas = f"❌ Gagal mengatur Vend Sniper: `{e}`"
    elif cmd.startswith("!watch"):
        try:
            from sniper_core import muat_watchlist, simpan_watchlist
            bagian = teks_asli.split()
            if len(bagian) >= 2 and bagian[1].lower() == "list":
                wl = muat_watchlist()
                if not wl: balas = "📭 Watchlist kosong."
                elif isinstance(wl, dict):
                    _salin_clipboard_aman(", ".join(wl.keys()))
                    balas = "🎯 **WATCHLIST** *(disalin ke clipboard)*:\n" + "\n".join([f"• **{k}**: `{v}` WL" for k, v in wl.items()])
                else:
                    _salin_clipboard_aman(", ".join([str(x.get('item', x)) if isinstance(x, dict) else str(x) for x in wl]))
                    balas = "🎯 **WATCHLIST** *(disalin ke clipboard)*:\n" + "\n".join([f"• **{x.get('item', x)}**: `{x.get('max_price', x.get('harga', '-'))}` WL" if isinstance(x, dict) else f"• **{x}**" for x in wl])
            elif len(bagian) >= 4 and bagian[1].lower() == "add":
                item, harga = " ".join(bagian[2:-1]).strip(), int(bagian[-1])
                wl = muat_watchlist()
                if isinstance(wl, dict): wl[item] = harga
                else: wl.append({"item": item, "max_price": harga})
                simpan_watchlist(wl); _salin_clipboard_aman(item)
                balas = f"✅ Ditambah: **{item}** (`{harga}` WL)\n📋 *{item}* otomatis disalin ke clipboard!"
            elif len(bagian) >= 3 and bagian[1].lower() == "del":
                ih = " ".join(bagian[2:]).strip().lower()
                wl = muat_watchlist()
                if isinstance(wl, dict):
                    k = next((x for x in wl if x.lower() == ih), None)
                    if k: del wl[k]; simpan_watchlist(wl); balas = f"🗑️ Dihapus: **{k}**"
                    else: balas = f"⚠️ `{ih}` tidak ditemukan."
                else:
                    baru = [x for x in wl if (x.get('item','').lower() if isinstance(x, dict) else str(x).lower()) != ih]
                    if len(baru) < len(wl): simpan_watchlist(baru); balas = f"🗑️ Dihapus: **{ih}**"
                    else: balas = f"⚠️ `{ih}` tidak ditemukan."
            else:
                balas = "❌ Format: `!watch list` | `!watch add <item> <harga>` | `!watch del <item>`"
        except Exception as e:
            balas = f"❌ Error Watchlist: `{e}`"
    elif cmd.startswith("!blacklist "):
        kata_bl = teks_asli[11:].strip()
        try:
            from sniper_core import tambah_blacklist
            tambah_blacklist(kata_bl)
            balas = f"🚫 Masuk Blacklist Sniper: `{kata_bl}`"
        except Exception as e:
            balas = f"❌ Gagal blacklist: `{e}`"
    elif cmd == "!pesan" or cmd.startswith("!pesan "):
        base_dir = "pesan"
        if not os.path.isdir(base_dir):
            balas = "❌ Folder `pesan/` tidak ditemukan."
        else:
            def _norm(txt):
                return re.sub(r"[^a-z0-9]+", " ", txt.lower()).strip()

            kats = sorted([d for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))])
            semua_file = []
            for ik_i, kd in enumerate(kats, 1):
                kpath = os.path.join(base_dir, kd)
                subs_i = sorted([f for f in os.listdir(kpath) if f.endswith(".txt")])
                for is_i, sf in enumerate(subs_i, 1):
                    semua_file.append((ik_i, kd, is_i, sf, os.path.join(kpath, sf)))

            sisa = teks_asli[6:].strip()
            parts = teks_asli.split(maxsplit=3)

            if not sisa:
                lst = [f"`[{i}]` {k}" for i, k in enumerate(kats, 1)]
                balas = "📂 **PILIH KATEGORI / CARI KATA KUNCI**\n" + "\n".join(lst) + "\n\n💡 Cek cepat: `!pesan iotm`\n💡 Ubah cepat: `!pesan iotm <teks baru>`"
            elif len(parts) >= 2 and parts[1].isdigit():
                ik = int(parts[1]) - 1
                if not (0 <= ik < len(kats)):
                    balas = f"❌ Nomor kategori harus 1-{len(kats)}."
                else:
                    subs = sorted([f for f in os.listdir(os.path.join(base_dir, kats[ik])) if f.endswith(".txt")])
                    if len(parts) == 2:
                        lst = [f"`[{i}]` {f[:-4]}" for i, f in enumerate(subs, 1)]
                        balas = f"📄 **SUBKATEGORI: {kats[ik]}**\n" + "\n".join(lst) + f"\n\n💡 Ubah: `!pesan {ik+1} <no_sub> <teks>`"
                    elif parts[2].isdigit() and 0 <= int(parts[2]) - 1 < len(subs):
                        isub = int(parts[2]) - 1
                        fpath = os.path.join(base_dir, kats[ik], subs[isub])
                        if len(parts) == 3:
                            isi = open(fpath, "r", encoding="utf-8", errors="ignore").read().strip()
                            _salin_clipboard_aman(isi)
                            balas = f"📝 **ISI ({subs[isub][:-4]})** *(disalin ke clipboard)*:\n```\n{isi[:1500] or '(Kosong)'}\n```\n✏️ Ubah: `!pesan {ik+1} {isub+1} <teks baru>`"
                        else:
                            isi_baru = parts[3].strip()
                            open(fpath, "w", encoding="utf-8").write(isi_baru)
                            _salin_clipboard_aman(isi_baru)
                            balas = f"✅ **DISIMPAN** ke `{subs[isub][:-4]}` *(disalin ke clipboard)*:\n```\n{isi_baru[:1500]}\n```"
                    else:
                        balas = "❌ Nomor subkategori tidak valid."
            else:
                q_full = _norm(sisa)
                cocok_full = [x for x in semua_file if q_full and q_full in _norm(x[3][:-4])] if "\n" not in sisa else []
                if cocok_full:
                    kw_cari, isi_baru = sisa, None
                    hasil = cocok_full
                else:
                    sp = sisa.split(maxsplit=1)
                    kw_cari = sp[0]
                    isi_baru = sp[1].strip() if len(sp) > 1 else None
                    qn = _norm(kw_cari)
                    hasil = [x for x in semua_file if qn and (qn in _norm(x[3][:-4]) or qn in _norm(x[1]))]

                if not hasil:
                    balas = f"❌ Subkategori dengan kata kunci `{kw_cari}` tidak ditemukan. Ketik `!pesan` untuk daftar kategori."
                elif len(hasil) > 1:
                    lst = [f"• `{x[1]}` / **{x[3][:-4]}** -> `!pesan {x[0]} {x[2]} <teks>`" for x in hasil[:10]]
                    balas = f"🔍 Ditemukan **{len(hasil)}** file cocok dengan `{kw_cari}`:\n" + "\n".join(lst) + "\n\n💡 Gunakan kata kunci lebih spesifik atau kode nomor di atas."
                else:
                    ik_m, kd_m, is_m, sf_m, fp_m = hasil[0]
                    if not isi_baru:
                        isi = open(fp_m, "r", encoding="utf-8", errors="ignore").read().strip()
                        _salin_clipboard_aman(isi)
                        balas = f"📝 **{kd_m} / {sf_m[:-4]}** *(disalin ke clipboard)*:\n```\n{isi[:1500] or '(Kosong)'}\n```\n✏️ Ubah langsung: `!pesan {kw_cari} <teks baru>`"
                    else:
                        open(fp_m, "w", encoding="utf-8").write(isi_baru)
                        _salin_clipboard_aman(isi_baru)
                        balas = f"✅ **BERHASIL DIUBAH** (`{kd_m} / {sf_m[:-4]}`) *(disalin ke clipboard)*:\n```\n{isi_baru[:1500]}\n```"
    elif cmd == "!clip" or cmd.startswith("!clip "):
        bagian = teks_asli.split(maxsplit=1)
        if len(bagian) == 1:
            isi = _baca_clipboard_sistem()
            balas = f"📋 **Isi Clipboard:**\n```\n{isi[:1800]}\n```" if isi else "⚠️ Clipboard kosong / `termux-api` belum aktif."
        else:
            ok = _salin_clipboard_aman(bagian[1].strip())
            balas = f"✅ {'Tersalin ke clipboard!' if ok else 'Gagal akses clipboard.'}:\n`{bagian[1].strip()[:250]}`"
    else:
        return False

    simulasi_mengetik(cid, tok, durasi=1.0)
    request_aman("POST", f"{BASE_API}/channels/{cid}/messages", tok, referer=f"{WEB_CH}/@me/{cid}", json={"content": balas}, timeout=12)
    return True

def _auto_reply_dm(tok, cid, konten):
    cfg = _baca_config()
    if not cfg.get("autoreply_dm_aktif", False):
        return False
    teks_balas = cfg.get("autoreply_dm_teks", "Halo! Stok masih ready ya, silakan cek atau tanya info world.").strip()
    if not teks_balas:
        return False
    kl = konten.lower()
    raw_kw = cfg.get("autoreply_dm_keywords", "ready,stok,stock,ada,world,harga,price,berapa,buy,beli,masih,avail")
    kata_tanya = [k.strip().lower() for k in raw_kw.split(",") if k.strip()]
    if kata_tanya and not any(k in kl for k in kata_tanya):
        return False
    skrg = time.time()
    if len(CATCHER_STATE["replied_cd"]) > 50:
        CATCHER_STATE["replied_cd"].clear()
    cd_detik = max(60, int(cfg.get("autoreply_dm_cd", 600)))
    if skrg - CATCHER_STATE["replied_cd"].get(cid, 0) < cd_detik:
        return False
    CATCHER_STATE["replied_cd"][cid] = skrg
    simulasi_mengetik(cid, tok, durasi=1.4)
    r = request_aman("POST", f"{BASE_API}/channels/{cid}/messages", tok, referer=f"{WEB_CH}/@me/{cid}", json={"content": teks_balas}, timeout=12)
    return r is not None and r.status_code in (200, 201)


def _is_token_dead(tok):
    try:
        dp = os.path.join(_CATCHER_RD, "token_dead.json")
        if not os.path.exists(dp):
            return False
        data = json.load(open(dp, encoding="utf-8"))
        if isinstance(data, dict):
            return bool(data.get(tok) or data.get(str(tok).strip()))
        if isinstance(data, list):
            return str(tok).strip() in {str(x).strip() for x in data}
    except Exception:
        return False
    return False

def _cek_dm(idx, tok, uid, uname, wh, hp):
    if _is_token_dead(tok):
        return
    r = request_aman("GET", f"{BASE_API}/users/@me/channels", tok, timeout=10)
    if r is None or r.status_code != 200 or not isinstance(r.json(), list):
        return
    init = tok not in CATCHER_STATE["last_dm_ids"]
    if init:
        CATCHER_STATE["last_dm_ids"][tok] = {}
    cache = CATCHER_STATE["last_dm_ids"][tok]
    if len(cache) > 25:
        for k_lama in list(cache.keys())[:-15]:
            cache.pop(k_lama, None)
    for ch in sorted(r.json(), key=lambda x: int(x.get("last_message_id") or 0), reverse=True)[:15]:
        cid, lmid = str(ch.get("id", "")), str(ch.get("last_message_id") or "")
        if not cid or not lmid:
            continue
        _ts_lmid = ((int(lmid) >> 22) + 1420070400000) / 1000.0 if lmid.isdigit() else 0
        if (init or cache.get(cid) is None) and (time.time() - _ts_lmid > 600):
            cache[cid] = lmid
            continue
        if cache.get(cid) == lmid:
            continue
        cache[cid] = lmid
        rm = request_aman("GET", f"{BASE_API}/channels/{cid}/messages?limit=1", tok, referer=f"{WEB_CH}/@me/{cid}", timeout=8)
        if rm is not None and rm.status_code == 200 and rm.json():
            msg = rm.json()[0]
            auth = msg.get("author", {})
            if str(auth.get("id", "")) == uid:
                continue
            if auth.get("bot"):
                _bot_name = auth.get("username", "Bot")
                _emb_txt = " ".join(
                    f"{e.get('title', '')} {e.get('description', '')} {(e.get('footer') or {}).get('text', '')} " +
                    " ".join(f"{fld.get('name', '')} {fld.get('value', '')}" for fld in e.get("fields", []))
                    for e in msg.get("embeds", [])
                )
                _full_mod = f"{_bot_name} {msg.get('content', '')} {_emb_txt}".lower()
                _kw_mod = ("muted", "under investigation", "warned", "banned", "moderation system", "ihemo", "punishment", "timeout")
                if any(k in _full_mod for k in _kw_mod):
                    from bg_state import BG_STATE
                    _m_dur = re.search(r"(\d+)\s*(hour|hr|jam|minute|min|menit|day|hari)", _full_mod)
                    _detik_mute = 7200
                    if _m_dur:
                        _n_d, _u_d = int(_m_dur.group(1)), _m_dur.group(2)
                        _detik_mute = _n_d * (86400 if _u_d.startswith(("day", "hari")) else (3600 if _u_d.startswith(("hour", "hr", "jam")) else 60))
                    _srv_mute = "02_" if ("legacy" in _full_mod or "ihemo trade" in _full_mod) else ("01_" if ("nemo" in _full_mod or "eye" in _full_mod or "ihemo" in _full_mod) else "")
                    _m_rsn = re.search(r"(line limit|repeated line|excessive world|incorrect channel|wrong channel|spam|slowmode)", _full_mod)
                    _alasan_spesifik = f"Muted ({_m_rsn.group(1).title()})" if _m_rsn else "Muted Moderator"
                    _t_bebas = time.time() + _detik_mute
                    for _cid_m, _cfg_m in (BG_STATE.get("channel_configs") or {}).items():
                        if int(_cfg_m.get("nomor_token", 0)) == idx and (not _srv_mute or _srv_mute in str(_cfg_m.get("file_rel", _cid_m))):
                            _cfg_m["status"] = "limit"; _cfg_m["last_st"] = "limit"; _cfg_m["alasan_mati"] = _alasan_spesifik
                            _cfg_m["waktu_limit_dc"] = _t_bebas
                            _cfg_m["waktu_kirim_berikutnya"] = max(float(_cfg_m.get("waktu_kirim_berikutnya", 0) or 0), _t_bebas)
                    for _b_cfg in (_CATCHER_RD, os.getcwd(), os.path.join(_CATCHER_RD, "petong_data")):
                        _cp_m = os.path.join(_b_cfg, "config.json")
                        if os.path.exists(_cp_m):
                            try:
                                _d_c = json.load(open(_cp_m, encoding="utf-8"))
                                for _k_c, _v_c in (_d_c.get("channels") or {}).items():
                                    if isinstance(_v_c, dict) and int(_v_c.get("token_ke", 0)) == idx and (not _srv_mute or _srv_mute in str(_k_c)):
                                        _v_c["waktu_limit_dc"] = _t_bebas
                                        _v_c["waktu_kirim_berikutnya"] = max(float(_v_c.get("waktu_kirim_berikutnya", 0) or 0), _t_bebas)
                                with open(_cp_m + ".tmp", "w", encoding="utf-8") as _fc:
                                    json.dump(_d_c, _fc, indent=2); _fc.flush(); os.fsync(_fc.fileno())
                                os.replace(_cp_m + ".tmp", _cp_m)
                            except Exception: pass
                    _m_ch = re.search(r"#([a-z0-9\-]+)", _full_mod)
                    _ch_slug = _m_ch.group(1) if _m_ch else ""
                    _aksi_auto = ""
                    if _ch_slug:
                        for _b_ps in (_CATCHER_RD, os.getcwd(), os.path.join(_CATCHER_RD, "petong_data")):
                            _ps_dir = os.path.join(_b_ps, "pesan")
                            if not os.path.isdir(_ps_dir): continue
                            for _r_p, _, _fs_p in os.walk(_ps_dir):
                                if _srv_mute and _srv_mute not in _r_p: continue
                                for _fn_p in _fs_p:
                                    if _fn_p.endswith(".txt") and _ch_slug in _fn_p.lower():
                                        _fp_t = os.path.join(_r_p, _fn_p)
                                        try:
                                            _raw_t = open(_fp_t, encoding="utf-8").read().splitlines()
                                            _hdr_t = [l for l in _raw_t if l.strip().startswith("CHANNEL_ID=")]
                                            _isi_t = [l.strip() for l in _raw_t if l.strip() and not l.strip().startswith("CHANNEL_ID=")]
                                            if "line limit" in _full_mod or "repeated" in _full_mod:
                                                _satu = re.sub(r"\s+", " ", " | ".join(dict.fromkeys(_isi_t)))[:180]
                                                open(_fp_t, "w", encoding="utf-8").write("\n".join(_hdr_t + [_satu]) + "\n")
                                                _aksi_auto = f"[AUTO-FIX 1 BARIS: {_fn_p}] "
                                            elif "incorrect channel" in _full_mod or "wrong channel" in _full_mod:
                                                _raw_orig = f"{msg.get('content', '')} {_emb_txt}"
                                                _chs_all = re.findall(r"#([a-z0-9\-]+)", _raw_orig.lower())
                                                _ch_tujuan = next((c for c in _chs_all if c != _ch_slug), "")
                                                _bad_line = ""
                                                for _ln_m in _raw_orig.splitlines():
                                                    if any(w in _ln_m.lower() for w in ("sell ", "buy ", "wts ", "wtb ")) and len(_ln_m.strip()) > 5:
                                                        _bad_line = re.sub(r"^[>*\-\s`]+|[`]+$", "", _ln_m.strip()); break
                                                _sisa_isi = [l for l in _isi_t if not (_bad_line and _bad_line.lower() in l.lower())] if _bad_line else []
                                                if _sisa_isi:
                                                    open(_fp_t, "w", encoding="utf-8").write("\n".join(_hdr_t + _sisa_isi) + "\n")
                                                    _aksi_auto = f"[AUTO-HAPUS BARIS SALAH DI {_fn_p}] "
                                                else:
                                                    open(_fp_t, "w", encoding="utf-8").write("\n".join(_hdr_t) + "\n")
                                                    _aksi_auto = f"[KOSONGKAN PESAN SALAH KAMAR: {_fn_p}] "
                                                if _bad_line and _ch_tujuan:
                                                    for _r2, _, _fs2 in os.walk(_ps_dir):
                                                        if _srv_mute and _srv_mute not in _r2: continue
                                                        for _fn2 in _fs2:
                                                            if _fn2.endswith(".txt") and _ch_tujuan in _fn2.lower():
                                                                _fp2 = os.path.join(_r2, _fn2); _t2 = open(_fp2, encoding="utf-8").read()
                                                                if "CHANNEL_ID=" in _t2 and _bad_line.lower() not in _t2.lower():
                                                                    _lns2 = _t2.splitlines()
                                                                    _hdr2 = [l for l in _lns2 if l.strip().startswith("CHANNEL_ID=")]
                                                                    _isi2 = [l.strip() for l in _lns2 if l.strip() and not l.strip().startswith("CHANNEL_ID=")]
                                                                    _item_fmt = _bad_line.upper() if (_isi2 and _isi2[0].isupper()) else _bad_line
                                                                    _m_em = re.match(r"^([^A-Za-z0-9\s]+\s*)", _isi2[0]) if _isi2 else None
                                                                    if _m_em and not re.match(r"^[^A-Za-z0-9\s]", _item_fmt): _item_fmt = _m_em.group(1) + _item_fmt
                                                                    if _isi2 and ("|" in _isi2[-1] or len(_isi2) >= 2): _isi2[-1] = f"{_isi2[-1]} | {_item_fmt}"
                                                                    else: _isi2.append(_item_fmt)
                                                                    open(_fp2, "w", encoding="utf-8").write("\n".join(_hdr2 + _isi2) + "\n")
                                                                    _aksi_auto += f"[PINDAH & SESUAIKAN KE {_fn2}] "
                                        except Exception: pass
                    _ringkas = _aksi_auto + (re.sub(r"\s+", " ", (msg.get("content") or _emb_txt)).strip()[:220] or "Peringatan Moderasi Server")
                    _jam_str = f"{round(_detik_mute/3600, 1)}j" if _detik_mute >= 3600 else f"{int(_detik_mute//60)}m"
                    _msg_log = f"[MUTE {_jam_str}] {_bot_name}: {_ringkas}"
                    CATCHER_STATE["total_tertangkap"] += 1; CATCHER_STATE.setdefault("riwayat", []).insert(0, f"[{time.strftime('%H:%M')}] {_msg_log[:85]}"); del CATCHER_STATE["riwayat"][20:]
                    BG_STATE.setdefault("gagal_log", []).insert(0, f"[{time.strftime('%H:%M:%S')}] Token #{idx} {_msg_log}")
                    _kirim_webhook(wh, "ALERT MUTE SERVER", f"Token #{idx} ({uname})", _bot_name, f"Jeda Global {_jam_str} diterapkan pada server terkait!\n{_ringkas}", f"{WEB_CH}/@me/{cid}/{lmid}", "⚠️ Deteksi Mute Moderator")
                    if hp:
                        _kirim_notif_hp(f"⚠️ MUTE {_jam_str} ({uname})", _ringkas[:90])
                continue
            pengirim, konten = auth.get("username", "User"), msg.get("content") or "[Lampiran / Embed]"
            if _proses_remote_command(tok, cid, str(auth.get("id", "")), konten):
                continue
            CATCHER_STATE["total_tertangkap"] += 1; CATCHER_STATE.setdefault("riwayat", []).insert(0, f"[{time.strftime('%H:%M')}] DM ({pengirim}): {konten[:55]}"); del CATCHER_STATE["riwayat"][20:]
            _dibalas = _auto_reply_dm(tok, cid, konten)
            _asal_dm = "Direct Message (DM • Auto-Replied)" if _dibalas else "Direct Message (DM)"
            _kirim_webhook(wh, "DM MASUK", f"Token #{idx} ({uname})", pengirim, konten, f"{WEB_CH}/@me/{cid}/{lmid}", _asal_dm)
            if hp:
                _kirim_notif_hp(f"DM Masuk ({uname})", f"{pengirim}: {konten[:80]}")

def _cek_mention(idx, tok, uid, uname, wh, hp):
    if _is_token_dead(tok):
        return
    r = request_aman("GET", f"{BASE_API}/users/@me/mentions?limit=5", tok, timeout=10)
    if r is None or r.status_code != 200 or not isinstance(r.json(), list) or not r.json():
        return
    mentions = r.json()
    tid = str(mentions[0].get("id", ""))
    if not tid:
        return
    if tok not in CATCHER_STATE["last_mention_ids"]:
        CATCHER_STATE["last_mention_ids"][tok] = tid
        return
    pid = CATCHER_STATE["last_mention_ids"][tok]
    if tid == pid:
        return
    CATCHER_STATE["last_mention_ids"][tok] = tid
    for msg in reversed(mentions):
        mid = str(msg.get("id", ""))
        if not mid or int(mid) <= int(pid):
            continue
        auth = msg.get("author", {})
        if str(auth.get("id", "")) == uid or auth.get("bot"):
            continue
        pengirim, konten = auth.get("username", "User"), msg.get("content") or "[Mention / Reply]"
        gid, cid = msg.get("guild_id", "@me"), msg.get("channel_id", "")
        CATCHER_STATE["total_tertangkap"] += 1; CATCHER_STATE.setdefault("riwayat", []).insert(0, f"[{time.strftime('%H:%M')}] MENTION ({pengirim}): {konten[:55]}"); del CATCHER_STATE["riwayat"][20:]
        _kirim_webhook(wh, "MENTION / REPLY", f"Token #{idx} ({uname})", pengirim, konten, f"{WEB_CH}/{gid}/{cid}/{mid}", f"Channel ID: `{cid}`")
        if hp:
            _kirim_notif_hp(f"Mention ({uname})", f"{pengirim}: {konten[:80]}")

def _worker_catcher():
    try:
        while not CATCHER_STATE["stop_event"].is_set():
            cfg = _baca_config()
            if not cfg.get("catcher_aktif", False) and not CATCHER_STATE.get("paksa_autopost"):
                break
            wh, hp, iv = cfg.get("webhook_catcher", "").strip(), cfg.get("notif_hp_catcher", True), max(35, int(cfg.get("interval_catcher", 40)))
            semua_tok = _baca_tokens()
            pilih_tok_cfg = list(cfg.get("catcher_token_nums", []) or [])
            if CATCHER_STATE.get("paksa_autopost"):
                from bg_state import BG_STATE as _BGS_CT
                _tok_ap = {int(v.get("nomor_token", 0)) for v in (_BGS_CT.get("channel_configs") or {}).values() if int(v.get("nomor_token", 0)) > 0}
                if _tok_ap:
                    pilih_tok_cfg = sorted(set(pilih_tok_cfg) | _tok_ap) if pilih_tok_cfg else sorted(_tok_ap)
            _dp_dead = os.path.join(_CATCHER_RD, "token_dead.json")
            _dead_map = json.load(open(_dp_dead, encoding="utf-8")) if os.path.exists(_dp_dead) else {}
            for idx, tok in enumerate(semua_tok, 1):
                if CATCHER_STATE["stop_event"].is_set():
                    break
                if pilih_tok_cfg and idx not in pilih_tok_cfg:
                    continue
                if _dead_map.get(tok.strip(), False):
                    continue
                if is_token_terkunci(tok)[0] or is_token_cooldown(tok)[0]:
                    continue
                uid, uname = _profil_token(tok)
                if not uid:
                    continue
                try:
                    from bg_state import BG_STATE as _BGS_W
                    _BGS_W["_bg_silent_req"] = True
                    _cek_dm(idx, tok, uid, uname, wh, hp)
                    if CATCHER_STATE["stop_event"].wait(1.2):
                        break
                    _cek_mention(idx, tok, uid, uname, wh, hp)
                except Exception:
                    pass
                finally:
                    try:
                        from bg_state import BG_STATE as _BGS_W
                        _BGS_W["_bg_silent_req"] = False
                    except Exception:
                        pass
                if CATCHER_STATE["stop_event"].wait(1.8):
                    break
            bersihkan_memori_ringan()
            CATCHER_STATE["stop_event"].wait(iv + __import__("random").uniform(3.0, 8.0))
    finally:
        CATCHER_STATE["aktif"] = False

def mulai_background_catcher(paksa=False):
    if paksa:
        CATCHER_STATE["paksa_autopost"] = True
    if not paksa and not _baca_config().get("catcher_aktif", False):
        return
    if CATCHER_STATE["aktif"] and CATCHER_STATE.get("thread") and CATCHER_STATE["thread"].is_alive():
        return
    CATCHER_STATE["stop_event"].clear()
    CATCHER_STATE["aktif"] = True
    t = threading.Thread(target=_worker_catcher, name="CatcherWorker", daemon=True)
    CATCHER_STATE["thread"] = t
    t.start()

def hentikan_background_catcher():
    CATCHER_STATE["paksa_autopost"] = False
    CATCHER_STATE["stop_event"].set()
    CATCHER_STATE["aktif"] = False

def menu_catcher():
    from menu import garis_atas, garis_tengah, garis_bawah, cetak_baris
    while True:
        cfg = _baca_config()
        aktif, wh, hp, iv = cfg.get("catcher_aktif", False), cfg.get("webhook_catcher", ""), cfg.get("notif_hp_catcher", True), max(35, int(cfg.get("interval_catcher", 40)))
        bersihkan_layar()
        tampilkan_banner()
        garis_atas("📩 DM & MENTION CATCHER (NOTIFIKASI PEMBELI)")
        st_txt = "AKTIF (BERJALAN)" if aktif else "NONAKTIF"
        cetak_baris(f"{Fore.WHITE}Status Pemantau : {Fore.GREEN if aktif else Fore.RED}{st_txt}", 18 + len(st_txt))
        wh_disp = (wh[:25] + "...") if len(wh) > 28 else (wh if wh else "Belum diatur")
        cetak_baris(f"{Fore.WHITE}Discord Webhook : {Fore.CYAN if wh else Fore.YELLOW}{wh_disp}", 18 + len(wh_disp))
        hp_txt = "ON" if hp else "OFF"
        cetak_baris(f"{Fore.WHITE}Notif Getar HP  : {Fore.GREEN if hp else Fore.RED}{hp_txt} {Fore.WHITE}| Interval: {Fore.YELLOW}{iv}d", 32 + len(hp_txt) + len(str(iv)))
        tot = CATCHER_STATE["total_tertangkap"]
        cetak_baris(f"{Fore.WHITE}Lead Tertangkap : {Fore.GREEN}{tot} Pesan", 24 + len(str(tot)))
        garis_tengah()
        tgl = "Matikan Catcher" if aktif else "Aktifkan Catcher"
        cetak_baris(f"{Fore.GREEN}[1]{Fore.WHITE} ⚡ {tgl}", 7 + len(tgl))
        cetak_baris(f"{Fore.YELLOW}[2]{Fore.WHITE} 🔗 Pasang / Ubah URL Discord Webhook", 41)
        cetak_baris(f"{Fore.YELLOW}[3]{Fore.WHITE} 📱 Toggle Notifikasi HP (Termux:API)", 40)
        cetak_baris(f"{Fore.YELLOW}[4]{Fore.WHITE} ⏱️  Atur Interval Pengecekan ({iv}d)", 36 + len(str(iv)))
        _tk_c = cfg.get("catcher_token_nums", [])
        _tk_disp = ",".join(f"#{x}" for x in _tk_c) if _tk_c else "Semua Token"
        cetak_baris(f"{Fore.CYAN}[5]{Fore.WHITE} 🧪 Kirim Tes Notifikasi Sekarang", 37)
        cetak_baris(f"{Fore.MAGENTA}[6]{Fore.WHITE} 🎯 Filter Token Catcher ({_tk_disp})", 32 + len(_tk_disp))
        _ar_on = cfg.get("autoreply_dm_aktif", False)
        _ar_lbl = "ON" if _ar_on else "OFF"
        cetak_baris(f"{Fore.GREEN}[7]{Fore.WHITE} 🤖 Auto-Reply DM Pembeli ({Fore.GREEN if _ar_on else Fore.RED}{_ar_lbl}{Fore.WHITE})", 34 + len(_ar_lbl))
        _rc_on = cfg.get("remote_ctrl_aktif", False)
        _rc_lbl = "ON" if _rc_on else "OFF"
        cetak_baris(f"{Fore.CYAN}[8]{Fore.WHITE} 🎮 Remote Control Discord ({Fore.GREEN if _rc_on else Fore.RED}{_rc_lbl}{Fore.WHITE})", 35 + len(_rc_lbl))
        cetak_baris(f"{Fore.RED}[0]{Fore.WHITE} 🔙 Kembali ke Menu Utama", 28)
        garis_bawah()
        p = input_menyatu(Fore.GREEN + "➤ Pilih opsi [0-8]: ", lanjut_frame=False).strip()
        if p == "0":
            break
        elif p == "1":
            sb = not aktif
            if sb and not wh and not hp:
                print(Fore.RED + "\n[!] Pasang URL Webhook atau aktifkan Notif HP dulu!")
                time.sleep(2)
                continue
            cfg["catcher_aktif"] = sb
            _simpan_config(cfg)
            mulai_background_catcher() if sb else hentikan_background_catcher()
            print(Fore.GREEN + "\n[✓] Catcher AKTIF!" if sb else Fore.YELLOW + "\n[!] Catcher dimatikan.")
            time.sleep(1.5)
        elif p == "2":
            u = input(Fore.WHITE + "\n➤ URL Webhook (kosongkan untuk hapus): ").strip()
            if u and not u.startswith("https://"):
                print(Fore.RED + "[!] URL harus diawali https://")
            else:
                cfg["webhook_catcher"] = u
                _simpan_config(cfg)
                print(Fore.GREEN + "[✓] Webhook tersimpan.")
            time.sleep(1.5)
        elif p == "3":
            cfg["notif_hp_catcher"] = not hp
            _simpan_config(cfg)
            print(Fore.GREEN + f"[✓] Notif HP: {'ON' if cfg['notif_hp_catcher'] else 'OFF'}")
            time.sleep(1.2)
        elif p == "4":
            v = input(Fore.WHITE + "\n➤ Jeda cek detik (min 15): ").strip()
            if v.isdigit() and int(v) >= 15:
                cfg["interval_catcher"] = int(v)
                _simpan_config(cfg)
                print(Fore.GREEN + "[✓] Interval disimpan.")
            else:
                print(Fore.RED + "[!] Minimal 15 detik.")
            time.sleep(1.5)
        elif p == "5":
            print(Fore.CYAN + "\n[*] Mengirim tes...")
            ok = _kirim_webhook(wh, "TES KONEKSI", "Token #1", "Pembeli_Test", "Halo gan, item masih ready?", f"{WEB_CH}/@me", "Tes Catcher")
            if hp:
                _kirim_notif_hp("Tes Petong Catcher", "Notifikasi HP terhubung!")
            print(Fore.GREEN + "[✓] Tes terkirim!" if (ok or hp) else Fore.RED + "[!] Gagal mengirim tes.")
            time.sleep(2)
        elif p == "6":
            v = input(Fore.WHITE + "\n➤ Nomor token untuk Catcher (misal: 2 atau 2,3 | kosongkan = semua): ").strip()
            if not v:
                cfg["catcher_token_nums"] = []
                _simpan_config(cfg)
                print(Fore.GREEN + "[✓] Catcher diatur memantau SEMUA token.")
            else:
                nums = sorted(list({int(x.strip()) for x in v.split(",") if x.strip().isdigit() and int(x.strip()) > 0}))
                if nums:
                    cfg["catcher_token_nums"] = nums
                    _simpan_config(cfg)
                    print(Fore.GREEN + f"[✓] Catcher hanya memantau Token: {nums}")
                else:
                    print(Fore.RED + "[!] Input nomor token tidak valid.")
            time.sleep(1.5)

        elif p == "7":
            def_txt = "Halo! Stok masih ready ya, silakan cek atau tanya info world."
            def_kw = "ready,stok,stock,ada,world,harga,price,berapa,buy,beli"
            while True:
                c7 = _baca_config()
                ar_on = c7.get("autoreply_dm_aktif", False)
                ar_txt = c7.get("autoreply_dm_teks") or def_txt
                ar_kw = c7.get("autoreply_dm_keywords") or def_kw
                ar_cd = int(c7.get("autoreply_dm_cd", 600))
                tag_t = " (Default)" if not c7.get("autoreply_dm_teks") else ""
                tag_k = " (Default)" if not c7.get("autoreply_dm_keywords") else ""
                tag_c = " (Default)" if "autoreply_dm_cd" not in c7 else ""
                bersihkan_layar(); tampilkan_banner()
                garis_atas("🤖 PENGATURAN AUTO-REPLY DM PEMBELI")
                st_ar = "ON (AKTIF)" if ar_on else "OFF (MATI)"
                cetak_baris(f"{Fore.WHITE}Status Auto-Reply : {Fore.GREEN if ar_on else Fore.RED}{st_ar}", 20 + len(st_ar))
                cetak_baris(f"{Fore.WHITE}Cooldown / Pembeli: {Fore.CYAN}{ar_cd // 60} Menit{Fore.YELLOW}{tag_c}", 26 + len(str(ar_cd // 60)) + len(tag_c))
                garis_tengah()
                cetak_baris(f"{Fore.YELLOW}📝 Teks Balasan{tag_t}:", 18 + len(tag_t))
                for _b in (ar_txt[:44], ar_txt[44:88]):
                    if _b: cetak_baris(f"{Fore.CYAN}   {_b}", 3 + len(_b))
                cetak_baris(f"{Fore.YELLOW}🔑 Kata Kunci{tag_k}:", 16 + len(tag_k))
                import textwrap as _tw7
                for _bk7 in _tw7.wrap(ar_kw, width=43) or [ar_kw]:
                    cetak_baris(f"{Fore.WHITE}   {_bk7}", 3 + len(_bk7))
                garis_tengah()
                cetak_baris(f"{Fore.GREEN}[1]{Fore.WHITE} ⚡ {'Matikan' if ar_on else 'Aktifkan'} Auto-Reply DM", 31)
                _st2 = f"{Fore.CYAN}[Default]" if not c7.get("autoreply_dm_teks") else f"{Fore.GREEN}[Custom]"
                _pl2 = "[Default]" if not c7.get("autoreply_dm_teks") else "[Custom]"
                cetak_baris(f"{Fore.YELLOW}[2]{Fore.WHITE} 📝 Ubah Teks Balasan {_st2}", 26 + len(_pl2))
                _st3 = f"{Fore.CYAN}[Default]" if not c7.get("autoreply_dm_keywords") else f"{Fore.GREEN}[Custom]"
                _pl3 = "[Default]" if not c7.get("autoreply_dm_keywords") else "[Custom]"
                cetak_baris(f"{Fore.YELLOW}[3]{Fore.WHITE} 🔑 Ubah Kata Kunci {_st3}", 24 + len(_pl3))
                _cd_m = ar_cd // 60
                _st4 = f"{Fore.CYAN}[Default]" if "autoreply_dm_cd" not in c7 else f"{Fore.GREEN}[Custom]"
                _pl4 = "[Default]" if "autoreply_dm_cd" not in c7 else "[Custom]"
                cetak_baris(f"{Fore.YELLOW}[4]{Fore.WHITE} ⏱️  Cooldown ({Fore.CYAN}{_cd_m} Menit{Fore.WHITE}) {_st4}", 25 + len(str(_cd_m)) + len(_pl4))
                cetak_baris(f"{Fore.CYAN}[5]{Fore.WHITE} 🔄 Reset ke Setingan Default", 32)
                cetak_baris(f"{Fore.RED}[0]{Fore.WHITE} 🔙 Kembali ke Menu Catcher", 29)
                garis_bawah()
                op7 = input_menyatu(Fore.GREEN + "➤ Pilih opsi [0-5]: ", lanjut_frame=False).strip()
                if op7 == "0": break
                elif op7 == "1":
                    if not ar_on and not c7.get("autoreply_dm_teks"): c7["autoreply_dm_teks"] = def_txt
                    c7["autoreply_dm_aktif"] = not ar_on; _simpan_config(c7)
                    print(Fore.GREEN + f"\n[✓] Auto-Reply DM: {'ON' if c7['autoreply_dm_aktif'] else 'OFF'}"); time.sleep(1.2)
                elif op7 == "2":
                    tb = input_menyatu(Fore.CYAN + "➤ Teks balasan baru (Kosong = Batal): ", lanjut_frame=False).strip()
                    if tb: c7["autoreply_dm_teks"] = tb; _simpan_config(c7); print(Fore.GREEN + "[✓] Tersimpan."); time.sleep(1.2)
                elif op7 == "3":
                    tkw = input_menyatu(Fore.CYAN + "➤ Kata kunci (pisah koma, Kosong = Batal): ", lanjut_frame=False).strip()
                    if tkw: c7["autoreply_dm_keywords"] = tkw; _simpan_config(c7); print(Fore.GREEN + "[✓] Tersimpan."); time.sleep(1.2)
                elif op7 == "4":
                    tcd = input_menyatu(Fore.CYAN + "➤ Cooldown menit (min 1, Kosong = Batal): ", lanjut_frame=False).strip()
                    if tcd.isdigit() and int(tcd) >= 1: c7["autoreply_dm_cd"] = int(tcd) * 60; _simpan_config(c7); print(Fore.GREEN + "[✓] Tersimpan."); time.sleep(1.2)
                elif op7 == "5":
                    for k in ("autoreply_dm_teks", "autoreply_dm_keywords", "autoreply_dm_cd"): c7.pop(k, None)
                    _simpan_config(c7); print(Fore.GREEN + "\n[✓] Direset ke setingan Default!"); time.sleep(1.2)

        elif p == "8":
            while True:
                c8 = _baca_config()
                rc_on = c8.get("remote_ctrl_aktif", False)
                rc_id = str(c8.get("remote_owner_id", "")).strip()
                bersihkan_layar(); tampilkan_banner()
                garis_atas("🎮 REMOTE CONTROL VIA DISCORD DM")
                st_rc = "ON (AKTIF)" if rc_on else "OFF (MATI)"
                cetak_baris(f"{Fore.WHITE}Status Remote   : {Fore.GREEN if rc_on else Fore.RED}{st_rc}", 18 + len(st_rc))
                id_disp = rc_id if rc_id else "Sesama Token Saja (Default)"
                cetak_baris(f"{Fore.WHITE}Owner User ID   : {Fore.CYAN}{id_disp[:28]}", 18 + len(id_disp[:28]))
                garis_tengah()
                cetak_baris(f"{Fore.YELLOW}Perintah DM: {Fore.CYAN}!status !start !stop !help", 42)
                garis_tengah()
                cetak_baris(f"{Fore.GREEN}[1]{Fore.WHITE} ⚡ {'Matikan' if rc_on else 'Aktifkan'} Remote Control", 33)
                cetak_baris(f"{Fore.YELLOW}[2]{Fore.WHITE} 🆔 Atur Discord User ID Pemilik", 35)
                cetak_baris(f"{Fore.RED}[0]{Fore.WHITE} 🔙 Kembali ke Menu Catcher", 29)
                garis_bawah()
                op8 = input_menyatu(Fore.GREEN + "➤ Pilih opsi [0-2]: ", lanjut_frame=False).strip()
                if op8 == "0": break
                elif op8 == "1":
                    c8["remote_ctrl_aktif"] = not rc_on; _simpan_config(c8)
                    print(Fore.GREEN + f"\n[✓] Remote Control: {'ON' if c8['remote_ctrl_aktif'] else 'OFF'}"); time.sleep(1.2)
                elif op8 == "2":
                    oid = input_menyatu(Fore.CYAN + "➤ Masukkan User ID Discord Anda (Angka): ", lanjut_frame=False).strip()
                    if oid.isdigit() and len(oid) >= 15:
                        c8["remote_owner_id"] = oid; _simpan_config(c8)
                        print(Fore.GREEN + "[✓] Owner User ID tersimpan."); time.sleep(1.2)
                    elif oid:
                        print(Fore.RED + "[!] User ID harus berupa angka 17-19 digit."); time.sleep(1.5)
