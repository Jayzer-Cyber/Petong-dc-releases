import random
from ui_input import input_menyatu as input_frame_vf, reset_frame_input
from ui_input import input_menyatu as input_frame_vf, reset_frame_input
from ui_input import input_menyatu, reset_frame_input
import sys
from colorama import Fore
import re
import gc, json, os, re, time, unicodedata, urllib.parse, requests
from datetime import datetime, timezone, timedelta
from colorama import Fore, init
from utils import bersihkan_layar as _cls, tampilkan_banner

init(autoreset=True)
POST_DC_DIR = "."
CONFIG_PATH = os.path.join(POST_DC_DIR, "config.json")
TOKEN_PATH = os.path.join(POST_DC_DIR, "token.txt")
PESAN_DIR = os.path.join(POST_DC_DIR, "pesan")
API_V9 = "https://discord.com" + "/api/v9"
IW = 50
HARI_SCAN = 7

C_RESET, C_CYAN, C_GREEN = "\033[0m", "\033[96m", "\033[92m"
C_YELLOW, C_RED, C_WHITE, C_GRAY = "\033[93m", "\033[91m", "\033[97m", "\033[90m"


def _lebar_teks_bersih_vf(s):
    import unicodedata
    bersih = re.sub(r'\033\[[0-9;]*[mGK]', '', s)
    w = 0
    for ch in bersih:
        if unicodedata.combining(ch) or ch == '\ufe0f':
            continue
        w += 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1
    return w


def _hapus_vf(prompt=""):
    bersih_prompt = prompt.lstrip("\n")
    awal_nl = "\n" if prompt.startswith("\n") else ""
    kolom_kursor = 3 + _lebar_teks_bersih_vf(bersih_prompt)
    sys.stdout.write(
        f"{awal_nl}{Fore.CYAN}╔══════════════════════════════════════════════════╗\n"
        f"{Fore.CYAN}║ {bersih_prompt}\033[52G{Fore.CYAN}║\n"
        f"{Fore.CYAN}╚══════════════════════════════════════════════════╝\033[1A\033[{kolom_kursor}G"
    )
    sys.stdout.flush()
    hasil = input()
    sys.stdout.write("\n")
    sys.stdout.flush()
    return hasil


def bersihkan_layar(): _cls(); tampilkan_banner()

def vw(t):
    c = re.sub(r'\033\[[0-9;]*m', '', t)
    return sum(0 if (unicodedata.combining(x) or x == '\ufe0f') else (2 if unicodedata.east_asian_width(x) in ('W', 'F') else 1) for x in c)

def pad(t, w): return t + (" " * max(0, w - vw(t)))

def trunc(t, mw):
    if vw(t) <= mw: return t
    o, w = "", 0
    for x in t:
        if unicodedata.combining(x) or x == '\ufe0f': o += x; continue
        cw = 2 if unicodedata.east_asian_width(x) in ('W', 'F') else 1
        if w + cw > mw: return o
        o += x; w += cw
    return o

def clean_name(s): return re.sub(r'^\d+[_\-\s]*', '', os.path.splitext(s)[0]).strip()

def bersihkan_teks_dc(teks):
    t = unicodedata.normalize("NFKC", teks).replace("\r", "").replace("\ufe0f", "")
    _map_emoji_huruf = {}
    for _i in range(26):
        _map_emoji_huruf[0x1F170 + _i] = chr(65 + _i)
        _map_emoji_huruf[0x1F1E6 + _i] = chr(65 + _i)
    t = t.translate(_map_emoji_huruf)
    t = re.sub(r'<a?:(bgls?|dls?|wls?):\d+>', r' \1 ', t, flags=re.IGNORECASE)
    t = re.sub(r':(bgls?|dls?|wls?):', r' \1 ', t, flags=re.IGNORECASE)
    t = re.sub(r'<a?:[a-zA-Z0-9_]+:\d+>', ' ', t)
    t = re.sub(r'[*_~`>|\u200b-\u200f\ufeff]', '', t)
    return "".join(ch for ch in t if ch == "\n" or ord(ch) >= 32)

def load_cfg():
    try: return json.load(open(CONFIG_PATH, encoding="utf-8"))
    except Exception: return {"channels": {}}

def load_tokens():
    for fn in ("tokens.txt", "token.txt"):
        p = os.path.join(POST_DC_DIR, fn)
        if os.path.exists(p) and os.path.getsize(p) > 5:
            return [l.strip().strip('"').strip("'") for l in open(p, encoding="utf-8") if l.strip()]
    return []

def get_headers(tokens, token_ke=1):
    raw_k = token_ke[0] if isinstance(token_ke, list) and token_ke else token_ke
    idx = max(0, min(int(raw_k) - 1, len(tokens) - 1))
    return __import__("safety_guard").buat_headers_aman(tokens[idx])

def get_kategori_list():
    cfg = load_cfg()
    res = []
    if not os.path.exists(PESAN_DIR): return res
    for srv in sorted(os.listdir(PESAN_DIR)):
        sp = os.path.join(PESAN_DIR, srv)
        if not os.path.isdir(sp): continue
        subs = [d for d in sorted(os.listdir(sp)) if os.path.isdir(os.path.join(sp, d))]
        if subs:
            for d in subs:
                dp = os.path.join(sp, d)
                txts = sorted([f for f in os.listdir(dp) if f.endswith(".txt")])
                siap, isi_c, ch_c = 0, 0, 0
                for f in txts:
                    fp, rel = os.path.join(dp, f), f"{srv}/{d}/{f}"
                    ai = os.path.exists(fp) and os.path.getsize(fp) > 0
                    ac = any(v.get("file") == rel for v in cfg.get("channels", {}).values())
                    if ai: isi_c += 1
                    if ac: ch_c += 1
                    if ai and ac: siap += 1
                tag = "Nemo" if "nemo" in srv.lower() else ("iHemo" if "ihemo" in srv.lower() else clean_name(srv))
                res.append({"dir": f"{srv}/{d}", "nama": f"[{tag}] {clean_name(d)}", "total": len(txts), "siap": siap, "isi": isi_c, "ch": ch_c})
        else:
            txts = sorted([f for f in os.listdir(sp) if f.endswith(".txt")])
            siap, isi_c, ch_c = 0, 0, 0
            for f in txts:
                fp, rel = os.path.join(sp, f), f"{srv}/{f}"
                ai = os.path.exists(fp) and os.path.getsize(fp) > 0
                ac = any(v.get("file") == rel for v in cfg.get("channels", {}).values())
                if ai: isi_c += 1
                if ac: ch_c += 1
                if ai and ac: siap += 1
            res.append({"dir": srv, "nama": clean_name(srv), "total": len(txts), "siap": siap, "isi": isi_c, "ch": ch_c})
    return res

def buat_min_snowflake(hari_scan=7):
    batas = datetime.now(timezone.utc) - timedelta(days=hari_scan)
    ms_discord = int(batas.timestamp() * 1000) - 1420070400000
    return str(max(0, ms_discord) << 22)

_VF_GUILD_CACHE = {}
def _load_vf_cache_disk():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vf_guild_cache.json")
    try:
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))
    except Exception:
        pass
    return {}

def _save_vf_cache_disk(d):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vf_guild_cache.json")
    try:
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(d, f); f.flush(); os.fsync(f.fileno())
        os.replace(p + ".tmp", p)
    except Exception:
        pass

def deteksi_guild_ids(cfg, tokens):
    sg = __import__("safety_guard")
    guild_map = {}
    disk_c = _load_vf_cache_disk()
    srv_ok = set()
    srv_coba = {}
    if isinstance(cfg, list):
        items_iter = []
        for x in cfg:
            if isinstance(x, (tuple, list)) and len(x) >= 2 and isinstance(x[1], dict):
                items_iter.append((str(x[0]), x[1]))
            elif isinstance(x, dict):
                items_iter.append((str(x.get("real_cid") or x.get("cid") or x.get("id") or ""), x))
    else:
        items_iter = list((cfg.get("channels", {}) if isinstance(cfg, dict) else {}).items())
    for ch_key, inf in items_iter:
        if not isinstance(inf, dict):
            continue
        cid = str(inf.get("real_cid") or str(ch_key).split(":")[0]).strip()
        if not cid.isdigit():
            continue
        raw_tk = inf.get("token_ke") or inf.get("tokens") or 1
        tk_list = raw_tk if isinstance(raw_tk, list) else [raw_tk]
        tk = int(tk_list[0]) if tk_list and str(tk_list[0]).isdigit() else 1
        if tk < 1 or tk > len(tokens):
            tk = 1
        srv_name = str(inf.get("file", "")).split("/")[0] or "default"
        srv_key = (tk, srv_name)
        disk_key = f"{tk}:{srv_name}"
        if srv_key in srv_ok:
            continue
        if disk_key in disk_c and str(disk_c[disk_key]).isdigit():
            gid = str(disk_c[disk_key])
            _VF_GUILD_CACHE[srv_key] = gid
            guild_map[gid] = tk
            srv_ok.add(srv_key)
            continue
        if srv_key in _VF_GUILD_CACHE:
            guild_map[_VF_GUILD_CACHE[srv_key]] = tk
            srv_ok.add(srv_key)
            continue
        # Maksimal 2 percobaan per server agar tidak spam endpoint /channels
        if srv_coba.get(srv_key, 0) >= 2:
            continue
        srv_coba[srv_key] = srv_coba.get(srv_key, 0) + 1
        try:
            t_str = tokens[tk - 1]
            time.sleep(1.2)
            r = sg.request_aman("GET", f"{API_V9}/channels/{cid}", t_str, referer="https://discord.com", timeout=12)
            if r is None: continue
            if r is not None and r.status_code == 401:
                sg.tandai_token_mati_401(t_str, True)
                break
            elif r.status_code == 200:
                gid = str(r.json().get("guild_id") or "")
                if gid.isdigit():
                    _VF_GUILD_CACHE[srv_key] = gid
                    disk_c[disk_key] = gid
                    _save_vf_cache_disk(disk_c)
                    guild_map[gid] = tk
                    srv_ok.add(srv_key)
        except Exception:
            pass
    return guild_map

_VF_PAGE_CACHE = {}

def stream_search_guild(guild_id, keyword, headers, max_hal=3):
    q_enc = urllib.parse.quote(keyword)
    for hal in range(max_hal):
        offset = hal * 25
        _teks_hal = f" └─ Memindai Halaman {hal + 1}/{max_hal} ({(hal + 1)*25} pesan)..."
        sys.stdout.write(f"\033[1A\r{C_CYAN}│{C_RESET}{C_GRAY}{pad(_teks_hal, IW)}{C_RESET}{C_CYAN}│{C_RESET}\n{C_CYAN}╰{'─'*IW}╯{C_RESET}")
        sys.stdout.flush()
        url = f"{API_V9}/guilds/{guild_id}/messages/search?content={q_enc}&offset={offset}"
        sukses = False
        for _ in range(3):
            try:
                _sg = __import__("safety_guard")
                _tk_vf = headers.get("Authorization", "")
                _sg.tunggu_jeda_lintas_fitur(_tk_vf, fitur_sekarang="vend_finder", min_jeda=1.5)
                time.sleep(random.uniform(1.1, 2.0))
                hdr_vf = dict(headers)
                hdr_vf["Referer"] = "https://discord.com/channels/" + str(guild_id)
                try:
                    _ck = (str(guild_id), keyword.lower(), offset)
                    if _ck in _VF_PAGE_CACHE and (time.time() - _VF_PAGE_CACHE[_ck][0]) < 90:
                        class _FakeR:
                            status_code = 200
                            def json(self): return _VF_PAGE_CACHE[_ck][1]
                        r = _FakeR()
                    else:
                        r = _sg.request_aman("GET", url, _tk_vf, referer=hdr_vf["Referer"], timeout=15)
                        if getattr(r, "status_code", 0) == 200:
                            try: _VF_PAGE_CACHE[_ck] = (time.time(), r.json())
                            except Exception: pass
                except Exception:
                    if hasattr(_sg, "reset_session"):
                        _sg.reset_session(_tk_vf)
                    time.sleep(0.8)
                    r = _sg.request_aman("GET", url, _tk_vf, referer=hdr_vf["Referer"], timeout=15)
                if r is None:
                    time.sleep(0.6)
                    continue
                _sg.catat_aktivitas_fitur(_tk_vf, "vend_finder")
                _sg.catat_respons_api(_tk_vf, r.status_code, resp=r)
                if r.status_code == 200:
                    data = r.json()
                    total_res = data.get("total_results", 0)
                    blok_msgs = data.get("messages", [])
                    if not blok_msgs:
                        del r, data
                        gc.collect()
                        print("")
                        return
                    batch = []
                    for grup in blok_msgs:
                        for m in grup:
                            if m.get("hit"):
                                batch.append({
                                    "id": m.get("id"),
                                    "channel_id": m.get("channel_id"),
                                    "content": m.get("content", ""),
                                    "timestamp": m.get("timestamp", ""),
                                    "author": {"username": m.get("author", {}).get("username", "?")}
                                })
                    habis = len(blok_msgs) < 25 or (offset + 25) >= total_res
                    del r, data, blok_msgs
                    gc.collect()
                    yield batch
                    if habis:
                        print("")
                        return
                    sukses = True
                    break
                elif r.status_code in (202, 429):
                    ra = float(r.json().get("retry_after", 2))
                    del r
                    time.sleep(min(ra + 0.4, 5))
                else:
                    print(f"\n{C_RED}[!] HTTP {r.status_code}{C_RESET}")
                    return
            except Exception as e:
                print(f"\n{C_RED}[!] Error: {e}{C_RESET}")
                return
        if not sukses:
            break
        time.sleep(random.uniform(0.9, 1.8))
    print("")

def _cari_pola_world(sumber, bl):
    pola_list = [
        r'(?:^|[\s•►▸»|/,(])(?:at+|di|in|go+\s+to+|go+t?o*|remember)(?:\s+|[:=@]+\s*)(?:[^\w\s]\s*)*(?:(?:wls?|dls?|bgls?)\s+)*([a-zA-Z0-9]{2,24})\b',
        r'(?:^|\s)@\s*([a-zA-Z0-9]{2,24})\b',
        r'[▶►▸»➤➡👉🚪🌍🌎🌏📍]\s*([A-Z0-9]{2,24})\b',
        r'(?:^|[\s•►▸»|/,(])(?:(?:vend|vending)(?:\s+world)?|world)(?:\s+|[:=@]+\s*)(?:[^\w\s]\s*)*([a-zA-Z0-9]{2,24})\b',
    ]
    for pola in pola_list:
        for m in re.finditer(pola, sumber, re.IGNORECASE):
            k = m.group(1).upper()
            sisa_teks = sumber[m.end():m.end()+8].lower()
            if k.isdigit() and re.match(r'^\s*(?:bgls?|dls?|wls?|each|ea)\b', sisa_teks):
                continue
            if k.lower() not in bl and not re.fullmatch(r"\d+letters?", k, re.IGNORECASE):
                return k
    return None

def ekstrak_world(teks_bersih, baris_target, kw_words=None):
    bl = {
        "wl", "wls", "dl", "dls", "bgl", "bgls", "each", "ea", "rate",
        "stock", "stok", "discord", "dm", "pm", "here", "vend", "vending",
        "seed", "seeds", "block", "blocks", "item", "items", "cheap", "sell",
        "selling", "buy", "buying", "wts", "wtb", "sold", "out", "restock",
        "fast", "pure", "open", "close", "closed", "offer", "offers", "nego",
        "firm", "world", "link", "msg", "message", "me", "not", "go", "goto",
        "at", "di", "in", "to", "anywhere", "all", "ride", "rides", "hand",
        "hands", "shop", "store", "price", "real", "new", "update", "if",
        "for", "with", "and", "or", "pls", "please", "ty", "thx", "online", "offline", "the", "a", "an", "my", "this", "that", "our", "your", "any", "some", "etc", "sale", "range", "name", "names", "letter", "letters", "arabic", "english", "glitch", "rare", "info", "more", "many", "super", "owner", "blingin", "chain", "crown", "cape", "wings", "wing", "ring", "sword", "staff", "mask", "hat", "hats", "shirt", "shirts", "pants", "shoes", "eyes", "eye", "hair"
    }
    if kw_words:
        bl.update(w.lower() for w in kw_words)

    # 1. Prioritas utama: pola lokasi eksplisit di segmen item maupun seluruh pesan
    w = _cari_pola_world(baris_target, bl) or _cari_pola_world(teks_bersih, bl)
    if w:
        return w

    # 2. Fallback: baris berdiri sendiri di pesan asli (bukan segmen potongan koma)
    for baris in teks_bersih.splitlines():
        kandidat = re.sub(r'^[^\w]+|[^\w]+$', '', baris.strip())
        if re.fullmatch(r'[a-zA-Z0-9]{2,24}', kandidat) and not kandidat.isdigit():
            if kandidat.lower() not in bl:
                return kandidat.upper()

    # 3. Fallback akhir baris judul promo (misal: "SELL ANY BLOCK IZPAR" / "SELL CHEAP SEED NAMA")
    for baris in teks_bersih.splitlines():
        m_end = re.search(
            r'\b(?:any\s+)?(?:blocks?|seeds?|items?|packs?|cheap|here)\s+([A-Z0-9]{2,24})(?:\s+(?:no\s*link|nolink|fast|cheap))?\s*$',
            baris.strip(),
            re.IGNORECASE
        )
        if m_end:
            k = m_end.group(1).upper()
            if not k.isdigit() and k.lower() not in bl:
                return k
    return "DM"

def format_harga_wl(wl, polos=False):
    if wl is None:
        return "Cek Pesan"
    if wl >= 10000:
        bgl = int(wl // 10000)
        sisa_dl = (wl % 10000) / 100
        return f"{bgl} BGL {sisa_dl:g} DL" if sisa_dl > 0 else f"{bgl} BGL"
    if wl >= 100:
        return f"{wl / 100:g} DL"
    return f"{wl:g} WL"

def _ekstrak_angka_harga(teks_sub, kw_words):
    m = re.search(r'(\d+(?:[.,]\d+)?)[\s:\-]*(bgls?|dls?|wls?)\b', teks_sub, re.IGNORECASE)
    if m:
        val = float(m.group(1).replace(",", "."))
        s = m.group(2).lower()
        unit = "bgl" if s.startswith("bgl") else ("dl" if s.startswith("dl") else "wl")
        mult = 10000 if unit == "bgl" else (100 if unit == "dl" else 1)
        return val * mult, False, unit
    mr = re.search(r'\b(\d+)\s*/\s*(1|wl)\b', teks_sub, re.IGNORECASE)
    if mr and float(mr.group(1)) > 0:
        return round(1.0 / float(mr.group(1)), 3), False, "wl"
    s_tanpa_kw = teks_sub.lower()
    for w in kw_words:
        s_tanpa_kw = s_tanpa_kw.replace(w, " ")
    m_polos = re.search(r'(?:^|\s|:|=|-|@)\s*(\d+(?:[.,]\d+)?)\s*(?!\s*letters?\b)(?:$|\s|each|ea)', s_tanpa_kw)
    if m_polos:
        try:
            val = float(m_polos.group(1).replace(",", "."))
            if 1 <= val <= 500000:
                return val, True, None
        except ValueError:
            pass
    return None, False, None

def _cari_harga_di_segmen(segmen, kw_words):
    if kw_words:
        words_clean = [w.strip() for w in kw_words if w and w.strip()]
        if words_clean:
            frasa_penuh = r"\s+".join(re.escape(w) for w in words_clean)
            m_kw = re.search(rf"\b{frasa_penuh}\b", segmen, re.IGNORECASE)
            if not m_kw:
                kandidat_m = []
                for w in words_clean:
                    for m in re.finditer(rf"\b{re.escape(w)}\b", segmen, re.IGNORECASE):
                        sub_cek = re.split(r"\b(?:buy|buying|sell|selling|wts|wtb)\b", segmen[m.start():][1:], maxsplit=1, flags=re.IGNORECASE)[0]
                        skor = sum(1 for kw in words_clean if re.search(rf"\b{re.escape(kw)}\b", segmen[m.start()] + sub_cek, re.IGNORECASE))
                        kandidat_m.append((skor, -len(w), m.start(), m))
                if kandidat_m:
                    kandidat_m.sort(key=lambda x: (-x[0], x[1], x[2]))
                    m_kw = kandidat_m[0][3]
            if m_kw:
                setelah_kw = segmen[m_kw.start():]
                potong_item = re.split(r"\b(?:buy|buying|sell|selling|wts|wtb)\b", setelah_kw[1:], maxsplit=1, flags=re.IGNORECASE)[0]
                irisan_setelah = setelah_kw[0] + potong_item
                h, polos, unit = _ekstrak_angka_harga(irisan_setelah, words_clean)
                if h is not None:
                    return h, polos, unit
                sebelum_kw = segmen[:m_kw.start()]
                potong_sblm = re.split(r"\b(?:buy|buying|sell|selling|wts|wtb)\b", sebelum_kw, flags=re.IGNORECASE)[-1]
                h, polos, unit = _ekstrak_angka_harga(potong_sblm, words_clean)
                if h is not None:
                    return h, polos, unit
    return _ekstrak_angka_harga(segmen, kw_words)

def ekstrak_harga_wl(teks_bersih, segmen_target, kw_words=None):
    kw_words = kw_words or []
    if segmen_target:
        h, polos, unit = _cari_harga_di_segmen(segmen_target, kw_words)
        if h is not None:
            return h, polos, unit
    return None, False, None

def format_waktu_relatif(ts_str):
    try:
        detik = int((datetime.now(timezone.utc) - datetime.fromisoformat(ts_str)).total_seconds())
        if detik < 60: return f"{detik} detik lalu"
        if detik < 3600: return f"{detik // 60} menit lalu"
        if detik < 86400: return f"{detik // 3600} jam lalu"
        return f"{detik // 86400} hari lalu"
    except Exception: return "-"

def bungkus_teks_kotak(teks, lebar_maks):
    res = []
    for p in teks.splitlines():
        p = p.strip()
        if not p: res.append(""); continue
        b = ""
        for k in p.split(" "):
            if vw(k) > lebar_maks:
                if b: res.append(b); b = ""
                while vw(k) > lebar_maks: pt = trunc(k, lebar_maks); res.append(pt); k = k[len(pt):]
                b = k
            elif not b: b = k
            elif vw(b + " " + k) <= lebar_maks: b += " " + k
            else: res.append(b); b = k
        if b: res.append(b)
    return res

HISTORY_PATH = os.path.join(POST_DC_DIR, ".vf_history.json")

def salin_ke_clipboard(teks):
    import subprocess
    for cmd in (["termux-clipboard-set"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"], ["pbcopy"]):
        try:
            subprocess.run(cmd, input=teks.encode("utf-8"), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            continue
    return False

def muat_riwayat_vf():
    try:
        data = json.load(open(HISTORY_PATH, encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []

def simpan_riwayat_vf(kw):
    kw_clean = kw.strip()
    if not kw_clean: return
    riw = [x for x in muat_riwayat_vf() if x.lower() != kw_clean.lower()]
    riw.insert(0, kw_clean)
    try:
        json.dump(riw[:5], open(HISTORY_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception:
        pass

def umur_pesan_detik(ts_str):
    try:
        return max(0, int((datetime.now(timezone.utc) - datetime.fromisoformat(ts_str)).total_seconds()))
    except Exception:
        return float("inf")

def analisis_jam_ramai(hasil_list):
    from datetime import datetime, timezone, timedelta
    from collections import Counter
    wib = timezone(timedelta(hours=7))
    jam_counts = Counter()
    total_valid = 0
    for it in hasil_list:
        ts_str = it.get("ts", "")
        if not ts_str:
            continue
        try:
            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00")).astimezone(wib)
            jam_counts[dt.hour] += 1
            total_valid += 1
        except Exception:
            continue
    if total_valid < 2:
        return None
    top3 = jam_counts.most_common(3)
    ringkas = []
    for h, cnt in top3:
        pct = int(round((cnt / total_valid) * 100))
        ringkas.append(f"{h:02d}:00({pct}%)")
    jam_puncak = top3[0][0]
    return " | ".join(ringkas), f"{jam_puncak:02d}:00-{(jam_puncak + 1) % 24:02d}:00 WIB"

def hitung_ringkasan_spread(hasil_list):
    buy_vals = [x["wl"] for x in hasil_list if x.get("tipe") == "BUY" and x.get("wl") != float("inf")]
    sell_vals = [x["wl"] for x in hasil_list if x.get("tipe") == "SELL" and x.get("wl") != float("inf")]
    if not buy_vals or not sell_vals: return None
    top_buy, low_sell = max(buy_vals), min(sell_vals)
    return top_buy, low_sell, top_buy - low_sell

def pilih_mode_transaksi():
    while True:
        bersihkan_layar(); reset_frame_input()
        print(f"{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(' ⚡ VEND FINDER - PILIH MODE PENCARIAN', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[01]{C_RESET} 🛒 {C_GREEN}SELL{C_RESET}       {C_WHITE}(Cari Penjual / Stok Vend){C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[02]{C_RESET} 💰 {C_YELLOW}BUY{C_RESET}        {C_WHITE}(Cari Pembeli / Buying List){C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[03]{C_RESET} 🔄 {C_CYAN}BUY & SELL{C_RESET} {C_WHITE}(Tampilkan Semua Penawaran){C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}├{'─'*IW}┤\n│{pad(f' {C_RED}[0]{C_RESET} ❌ {C_WHITE}Keluar{C_RESET}', IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
        p = input_frame_vf(f"\n{C_GREEN}➤ Pilih mode [1-3] atau: {C_RESET}").strip().lower()
        if p == "0": return None
        if p in ("1", "01", "sell", "s"): return "SELL"
        if p in ("2", "02", "buy", "b"): return "BUY"
        if p in ("3", "03", "all", "both", "buy & sell", "buy&sell"): return "BUY & SELL"

def pilih_target(mode='SELL'):
    from target_picker import pilih_target_keranjang
    return pilih_target_keranjang(mode)

def _pilih_target_lama(mode='SELL'):
    kat = None
    while True:
        bersihkan_layar(); reset_frame_input()
        chs = load_cfg().get("channels", {})
        if kat is None:
            kats = get_kategori_list()
            print(f"{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(f' ⚡ VEND FINDER [{mode}]', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
            for i, k in enumerate(kats, 1):
                st = f"{C_GREEN}[{k['ch']} ChID]{C_RESET} " if k["ch"] > 0 else f"{C_RED}[0 ChID]{C_RESET} "
                nm = trunc(k["nama"], IW - 7 - vw(st))
                print(f"{C_CYAN}│{C_RESET}{pad(f' {C_CYAN}[{i:02d}]{C_RESET} {C_WHITE}{nm}{C_RESET}', IW - vw(st))}{st}{C_CYAN}│{C_RESET}")
            print(f"{C_CYAN}├{'─'*IW}┤\n│{pad(f' {C_CYAN}[A]{C_RESET} 🌐 {C_YELLOW}Cari Semua Kategori (Global Cepat){C_RESET}', IW)}{C_CYAN}│")
            print(f"│{pad(f' {C_RED}[0]{C_RESET} ❌ {C_WHITE}Keluar{C_RESET}', IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
            p = input_frame_vf(f"\n{C_GREEN}➤ Pilih kategori [0-{len(kats)}] atau [A]: {C_RESET}").strip().lower()
            if p == "0": return None, None
            if p == "a": return "Semua Kategori (Global)", [(next(iter(c.split(":")))[0], i) for c, i in chs.items() if i.get("file")]
            if p.isdigit() and 1 <= int(p) <= len(kats): kat = kats[int(p) - 1]["dir"]
        else:
            dp = os.path.join(PESAN_DIR, kat)
            txts = sorted([f for f in os.listdir(dp) if f.endswith(".txt")]) if os.path.exists(dp) else []
            print(f"{C_CYAN}╭{'─'*IW}╮\n│{C_WHITE}{pad(f' 📂 {clean_name(kat)}', IW)}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
            for i, f in enumerate(txts, 1):
                rel = f"{kat}/{f}"
                jc = sum(1 for v in chs.values() if v.get("file") == rel)
                st = f"{C_GREEN}[{jc} Ch]{C_RESET} " if jc > 0 else f"{C_RED}[0 Ch]{C_RESET} "
                nm = trunc(clean_name(f), IW - 7 - vw(st))
                print(f"{C_CYAN}│{C_RESET}{pad(f' {C_CYAN}[{i:02d}]{C_RESET} {C_WHITE}{nm}{C_RESET}', IW - vw(st))}{st}{C_CYAN}│{C_RESET}")
            print(f"{C_CYAN}├{'─'*IW}┤\n│{pad(f' {C_CYAN}[A]{C_RESET} 🌐 {C_YELLOW}Scan Semua Sub-Kategori{C_RESET}', IW)}{C_CYAN}│")
            print(f"│{pad(f' {C_CYAN}[0]{C_RESET} 🔙 {C_WHITE}Kembali ke Daftar Kategori{C_RESET}', IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
            p = input_frame_vf(f"\n{C_GREEN}➤ Pilih [1-{len(txts)}], [A], atau: {C_RESET}").strip().lower()
            if p == "0": kat = None
            elif p == "a": return clean_name(kat) + " (Semua)", [(c, i) for c, i in chs.items() if i.get("file", "").startswith(f"{kat}/")]
            elif p.isdigit() and 1 <= int(p) <= len(txts):
                rel = f"{kat}/{txts[int(p) - 1]}"
                return clean_name(txts[int(p) - 1]), [(c, i) for c, i in chs.items() if i.get("file") == rel]

def inferensi_satuan_otomatis(hasil_list):
    import math, statistics

    sampel_wl = [
        it["raw_val"] for it in hasil_list
        if not it.get("is_polos")
        and it.get("raw_val") is not None
        and it["raw_val"] > 0
        and "service" not in it.get("sub", "").lower()
        and "customer" not in it.get("snippet", "").lower()
    ]
    if not sampel_wl:
        sampel_wl = [
            it["raw_val"] for it in hasil_list
            if not it.get("is_polos") and it.get("raw_val") is not None and it["raw_val"] > 0
        ]
    median_wl = statistics.median(sampel_wl) if sampel_wl else None

    ada_skala_dl = any(
        it.get("is_polos") and it.get("raw_val") is not None and 100 <= it["raw_val"] <= 999
        for it in hasil_list
    )

    for it in hasil_list:
        if it.get("is_polos") and it.get("raw_val") is not None and it["raw_val"] > 0:
            v = it["raw_val"]
            if median_wl is not None:
                kandidat = [
                    (v, abs(math.log10(v / median_wl))),
                    (v * 100, abs(math.log10((v * 100) / median_wl))),
                    (v * 10000, abs(math.log10((v * 10000) / median_wl))),
                ]
                wl_final, log_jarak = min(kandidat, key=lambda x: x[1])
                if log_jarak > 1.0:
                    wl_final = (v * 100) if (100 <= v <= 999 or (ada_skala_dl and 2 <= v <= 99)) else v
            else:
                wl_final = (v * 100) if (100 <= v <= 999 or (ada_skala_dl and 2 <= v <= 99)) else v

            it["wl"] = wl_final
            it["hrg"] = format_harga_wl(wl_final, polos=False)
    return hasil_list

def menu_vend_finder():
    reset_frame_input()
    tokens = load_tokens()
    if not tokens: print(Fore.RED + "[!] Token kosong!"); return
    while True:
        print(f"\n{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(' 🌐 PILIH TARGET SERVER VEND FINDER', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[1]{C_RESET} {C_WHITE}🦖 The Lost Nemo Saja{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[2]{C_RESET} {C_WHITE}🦉 iHemo’s Legacy Saja{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_CYAN}[3]{C_RESET} {C_WHITE}🌐 Keduanya Sekaligus (Nemo + iHemo){C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}│{pad(f' {C_RED}[0]{C_RESET} {C_WHITE}⬅️  Kembali ke Menu Utama{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}╰{'─'*IW}╯{C_RESET}")
        _p_srv_vf = input_frame_vf(f"{C_CYAN}➤ Pilih server [0-3] (Enter = iHemo [2]): {C_RESET}").strip() or "2"
        if _p_srv_vf == "0": break
        mode_cari = pilih_mode_transaksi()
        if mode_cari is None: break
        nama, targets = pilih_target(mode_cari)
        if nama is None: continue
        if _p_srv_vf == "1":
            targets = [(c, inf) for c, inf in targets if "The Lost Nemo" in str(inf.get("file", "")) or str(inf.get("file", "")).startswith("01_")]
        elif _p_srv_vf == "2":
            targets = [(c, inf) for c, inf in targets if "iHemo" in str(inf.get("file", "")) or str(inf.get("file", "")).startswith("02_")]
        if not targets: input_frame_vf(Fore.RED + "\n[!] Belum ada Channel ID. Enter..."); continue
        riwayat = muat_riwayat_vf()
        if riwayat:
            print(f"\n{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(' 🕒 RIWAYAT PENCARIAN TERAKHIR', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
            for idx_r, r_item in enumerate(riwayat, 1):
                print(f"{C_CYAN}│{pad(f' {C_CYAN}[{idx_r}]{C_RESET} {C_WHITE}{trunc(r_item, IW - 7)}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
            print(f"{C_CYAN}╰{'─'*IW}╯{C_RESET}")
            kw_in = input_frame_vf(f"{C_CYAN}➤ Nama item atau pilih [1-{len(riwayat)}]: {C_RESET}").strip()
            kw = riwayat[int(kw_in) - 1] if (kw_in.isdigit() and 1 <= int(kw_in) <= len(riwayat)) else kw_in
        else:
            kw = input_frame_vf(f"\n{C_CYAN}➤ Nama item (cth: Royal Red Panda Spirit): {C_RESET}").strip()
        if not kw: continue
        simpan_riwayat_vf(kw)
        h_in = input_frame_vf(f"{C_CYAN}➤ Jumlah halaman cek (1-40, Enter = 3 hal): {C_RESET}").strip()
        if "-" in h_in and h_in.split("-")[-1].strip().isdigit():
            h_in = h_in.split("-")[-1].strip()
        hal_pilih = int(h_in) if (h_in.isdigit() and 1 <= int(h_in) <= 40) else 3
        bersihkan_layar(); reset_frame_input()
        import textwrap as _tw
        _judul_cari = f"⚡ Mencari '{kw}' via Fast Search (Maks {hal_pilih} Hal)..."
        _baris_cari = _tw.wrap(_judul_cari, width=48, subsequent_indent="   ") or [_judul_cari]
        print(f"{C_CYAN}╭{'─'*IW}╮{C_RESET}")
        for _bc in _baris_cari:
            print(f"{C_CYAN}│{C_RESET}{C_YELLOW}{pad(' ' + _bc, IW)}{C_RESET}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}├{'─'*IW}┤{C_RESET}")
        print(f"{C_CYAN}│{C_RESET}{C_GRAY}{pad(' └─ Menyiapkan pencarian...', IW)}{C_RESET}{C_CYAN}│{C_RESET}")
        print(f"{C_CYAN}╰{'─'*IW}╯{C_RESET}", end="", flush=True)
        target_map, all_chs = dict(targets), load_cfg().get("channels", {})
        guild_map = deteksi_guild_ids(targets, tokens)
        if not guild_map: input_frame_vf(Fore.RED + "[!] Gagal deteksi server. Enter..."); continue
        hasil, seen, kw_words = [], set(), kw.lower().split()
        for gid, tk in guild_map.items():
            for batch in stream_search_guild(gid, kw, __import__('safety_guard').buat_headers_aman(tokens[max(0, min(len(tokens)-1, (tk[0] if isinstance(tk,list) and tk else tk)-1))]), max_hal=hal_pilih):
                for m in batch:
                    mid, cid = m.get("id"), str(m.get("channel_id", ""))
                    if mid in seen or (nama != "Semua Kategori (Global)" and cid not in target_map): continue
                    seen.add(mid)
                    file_rel = all_chs.get(cid, {}).get("file", "")
                    if "/" in file_rel:
                        p_kat, p_sub = file_rel.split("/", 1)
                        kat_nama, sub_nama = clean_name(p_kat), clean_name(p_sub)
                    else:
                        kat_nama, sub_nama = "Lainnya", f"Ch-{cid[-4:]}"
                    kt_raw = m.get("content", "").strip()
                    if not kt_raw: continue
                    kt = bersihkan_teks_dc(kt_raw)
                    kl = kt.lower()
                    if not all(k in kl for k in kw_words): continue
                    pola_beli = r'(?:^[\s\W_]*(?:also\s+|and\s+)?(?:f?wtb|f?buying|f?buy|lf|buying\s+list|wtb\s+list)\b|\b(?:also\s+buy|wtb|buying|buy)\b)'
                    pola_jual = r'(?:^[\s\W_]*(?:also\s+|and\s+)?(?:f?wts|f?selling|f?sell|selling\s+list|wts\s+list)\b|\b(?:also\s+sell|wts|selling|sell)\b)'
                    baris_cocok = []
                    blok_mode = None
                    for ln in kt.splitlines():
                        ln_s = ln.strip()
                        if not ln_s: continue
                        ln_l = ln_s.lower()
                        has_sell_hdr = bool(re.search(r'\b(?:f?wts|f?sell|f?selling)\b', ln_l))
                        has_buy_hdr = bool(re.search(r'\b(?:f?wtb|f?buy|f?buying|lf)\b', ln_l))
                        if has_sell_hdr and not has_buy_hdr:
                            blok_mode = "SELL"
                        elif has_buy_hdr and not has_sell_hdr:
                            blok_mode = "BUY"
                        segmen_awal = [
                            s.strip() for s in re.split(r'(?<!\d),(?!\d)|[;|•]+|/(?!\s*(?:\d+|wls?|dls?|bgls?)\b)', ln_s, flags=re.IGNORECASE)
                            if s.strip()
                        ]
                        for seg in segmen_awal:
                            pecahan = [p.strip() for p in re.split(r'(?=\b(?:f?wtb|f?buying|f?buy|lf|f?wts|f?selling|f?sell)\b)', seg, flags=re.IGNORECASE) if p.strip()]
                            for p in pecahan:
                                p_l = p.lower()
                                p_sell = bool(re.search(r'\b(?:f?wts|f?sell|f?selling)\b', p_l))
                                p_buy = bool(re.search(r'\b(?:f?wtb|f?buy|f?buying|lf)\b', p_l))
                                if p_sell and not p_buy:
                                    p_mode = "SELL"
                                elif p_buy and not p_sell:
                                    p_mode = "BUY"
                                else:
                                    p_mode = blok_mode
                                if mode_cari == "SELL" and p_mode == "BUY":
                                    continue
                                if mode_cari == "BUY" and p_mode == "SELL":
                                    continue
                                if all(k in p_l for k in kw_words):
                                    baris_cocok.append((p, p_mode))
                    if not baris_cocok:
                        continue
                    baris_item, seg_mode_item = baris_cocok[0]
                    if mode_cari in ("SELL", "BUY"):
                        tipe_item = mode_cari
                    else:
                        tipe_item = seg_mode_item or ("BUY" if (re.search(pola_beli, kl) and not re.search(pola_jual, kl)) else "SELL")
                    baris_item_bersih = baris_item
                    kw_pertama = next(iter(kw_words), "")
                    if baris_item_bersih and kw_pertama:
                        pos_kw = baris_item_bersih.lower().find(kw_pertama)
                        if pos_kw > 0:
                            baris_item_bersih = baris_item_bersih[pos_kw:].strip()
                    wl, is_polos, unit_eks = ekstrak_harga_wl(kt, baris_item_bersih, kw_words)
                    if re.search(r'\bdm\b', baris_item, re.IGNORECASE) and not re.search(r'\b(?:at|in|world|visit|vend|go)\b', baris_item, re.IGNORECASE):
                        wld_hasil = "DM"
                    elif tipe_item == "BUY":
                        wld_hasil = ekstrak_world(baris_item, baris_item, kw_words)
                    elif "world" in sub_nama.lower() and re.search(r"(?:\b(?:dm|msg|pm)\s+me\b|\bdm\s*$)", kl, re.MULTILINE):
                        wld_hasil = "DM"
                    elif "world" in sub_nama.lower() and not re.search(r"\b(?:at+|di|in|go+\s+to+|go+t?o*|@)\b", kl):
                        wld_hasil = "List World"
                    else:
                        wld_hasil = ekstrak_world(kt, baris_item, kw_words)
                    sort_val = (wl * 100 if is_polos else wl) if wl is not None else float("inf"); hasil.append({"wl": sort_val, "raw_val": wl, "is_polos": is_polos, "unit": unit_eks, "hrg": format_harga_wl(wl, is_polos), "wld": wld_hasil, "usr": m.get("author", {}).get("username", "?"), "kat": kat_nama, "sub": sub_nama, "snippet": re.sub(r"\s+", " ", baris_item_bersih or kt), "tipe": tipe_item, "kt": kt_raw, "ts": m.get("timestamp", "")})
        gc.collect()
        hasil = inferensi_satuan_otomatis(hasil)
        hasil.sort(key=lambda x: (x["wl"] == float("inf"), -x["wl"] if mode_cari == "BUY" else x["wl"]))
        # Deduplikasi iklan spam dari penjual + world + cuplikan yang sama
        from sniper_core import muat_blacklist, tambah_blacklist
        _bl_data = muat_blacklist()
        hasil_unik, seen_spam = [], set()
        for it in hasil:
            if it["usr"].lower() in _bl_data["users"] or it["wld"].upper() in _bl_data["worlds"]:
                continue
            is_royal = "royal" in it["snippet"].lower(); kunci_spam = (it["usr"].lower(), it["wld"].lower(), is_royal) if it["wld"] != "DM" else (it["usr"].lower(), it["snippet"][:30].lower())
            if kunci_spam in seen_spam:
                continue
            seen_spam.add(kunci_spam)
            hasil_unik.append(it)
        hasil = hasil_unik

        hal_skrg = 0
        per_hal = max(1, len(hasil))
        hasil_asli = list(hasil)
        filter_maks_jam = None
        filter_maks_wl = None
        while True:
            bersihkan_layar(); reset_frame_input()
            hasil = [
                it for it in hasil_asli
                if (filter_maks_jam is None or umur_pesan_detik(it.get("ts", "")) <= filter_maks_jam * 3600)
                and (filter_maks_wl is None or it.get("wl", float("inf")) <= filter_maks_wl)
            ]
            total_hal = max(1, (len(hasil) + per_hal - 1) // per_hal)
            hal_skrg = max(0, min(hal_skrg, total_hal - 1))
            mulai = hal_skrg * per_hal
            akhir = min(mulai + per_hal, len(hasil))
            maks = hasil[mulai:akhir]

            _hdr_atas = f" ⚡ HASIL [{mode_cari}] ({hal_pilih}H) | {len(hasil)} Hasil (H.{hal_skrg+1}/{total_hal})"
            _baris_kw = bungkus_teks_kotak(f"└─ Item: {kw}", IW - 2)
            print(f"{C_CYAN}╭{'─'*IW}╮{C_RESET}")
            print(f"{C_CYAN}│{C_YELLOW}{pad(trunc(_hdr_atas, IW), IW)}{C_RESET}{C_CYAN}│{C_RESET}")
            for _bk in _baris_kw:
                print(f"{C_CYAN}│ {C_WHITE}{pad(_bk, IW - 1)}{C_RESET}{C_CYAN}│{C_RESET}")
            if filter_maks_jam is not None or filter_maks_wl is not None:
                _f_info = []
                if filter_maks_jam is not None: _f_info.append(f"<{filter_maks_jam}j")
                if filter_maks_wl is not None: _f_info.append(f"≤{format_harga_wl(filter_maks_wl)}")
                print(f"{C_CYAN}│ {C_YELLOW}{pad('🔍 Filter: ' + ', '.join(_f_info), IW - 1)}{C_RESET}{C_CYAN}│{C_RESET}")
            if mode_cari == "BUY & SELL":
                _sp = hitung_ringkasan_spread(hasil)
                if _sp:
                    _t_buy, _l_sell, _diff = _sp
                    _c_sp = C_GREEN if _diff > 0 else (C_RED if _diff < 0 else C_YELLOW)
                    _tanda = "+" if _diff > 0 else ("-" if _diff < 0 else "")
                    _teks_sp = f"📈 Buy:{format_harga_wl(_t_buy)} | Sell:{format_harga_wl(_l_sell)} ({_tanda}{format_harga_wl(abs(_diff))})"
                    print(f"{C_CYAN}│ {_c_sp}{pad(trunc(_teks_sp, IW - 1), IW - 1)}{C_RESET}{C_CYAN}│{C_RESET}")
            _pk = analisis_jam_ramai(hasil)
            if _pk:
                _pk_list, _pk_best = _pk
                _teks_pk = f"🔥 Jam Ramai: {_pk_list}"
                print(f"{C_CYAN}│ {C_YELLOW}{pad(trunc(_teks_pk, IW - 1), IW - 1)}{C_RESET}{C_CYAN}│{C_RESET}")
                _teks_rec = f"💡 Saran Auto-Post: {_pk_best}"
                print(f"{C_CYAN}│ {C_GREEN}{pad(trunc(_teks_rec, IW - 1), IW - 1)}{C_RESET}{C_CYAN}│{C_RESET}")
            print(f"{C_CYAN}├{'─'*IW}┤{C_RESET}")
            if not hasil:
                print(f"{C_CYAN}│{C_RED}{pad(f' Tidak ada hasil yang cocok.', IW)}{C_RESET}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
                if filter_maks_jam is not None or filter_maks_wl is not None:
                    input_frame_vf(f"\n{C_YELLOW}Filter terlalu ketat. Enter untuk reset filter...{C_RESET}")
                    filter_maks_jam = None; filter_maks_wl = None; hal_skrg = 0
                    continue
                input_frame_vf("\nEnter..."); break

            for idx_lokal, it in enumerate(maks):
                no_urut = mulai + idx_lokal + 1
                hc = C_GREEN if it["wl"] != float("inf") else C_GRAY
                _hrg = pad(it['hrg'], 10); _wld = trunc(f"DM : @{it['usr']}" if it['wld'] == "DM" else it['wld'], 16); print(f"{C_CYAN}│{pad(f' {C_CYAN}[{no_urut:02d}]{C_RESET} {hc}{_hrg}{C_RESET} │ World: {C_YELLOW}{_wld}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _kat = trunc(it["kat"], 18); _sub = trunc(it["sub"], 18); print(f"{C_CYAN}│{pad(f' {C_CYAN} 📂 {_kat} > #{_sub}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _tag_c = C_YELLOW if it.get("tipe") == "BUY" else C_GREEN
                _tag_t = f"[{it.get('tipe', 'SELL')}] " if mode_cari == "BUY & SELL" else ""
                _snip = trunc(it["snippet"], IW - 9 - len(_tag_t)); print(f"{C_CYAN}│{pad(f'     {C_GRAY}└─ {_tag_c}{_tag_t}{C_GRAY}{_snip}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                if idx_lokal < len(maks) - 1:
                    print(f"{C_CYAN}├{'·'*IW}┤{C_RESET}")

            print(f"{C_CYAN}├{'─'*IW}┤")
            nav_str = f" {C_CYAN}[{mulai+1}-{akhir}]{C_RESET} Detail"
            if hal_skrg > 0:
                nav_str += f"  {C_YELLOW}[P]{C_RESET} Prev"
            if hal_skrg < total_hal - 1:
                nav_str += f"  {C_YELLOW}[N]{C_RESET} Next"
            nav_str += f"  {C_CYAN}[F]{C_RESET} Filter  {C_RED}[0]{C_RESET} Lagi"
            print(f"│{pad(nav_str, IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")

            op = input_frame_vf(f"\n{C_GREEN}➤ Pilih [{mulai+1}-{akhir}], [F] Filter, [0] Cari Lagi: {C_RESET}").strip().lower()
            if op == "f":
                bersihkan_layar(); reset_frame_input()
                print(f"{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(' 🔍 FILTER CEPAT HASIL PENCARIAN', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
                print(f"{C_CYAN}│{pad(f' {C_CYAN}[1]{C_RESET} ⏱️  {C_WHITE}Maksimal 1 Jam Terakhir{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}│{pad(f' {C_CYAN}[2]{C_RESET} ⏱️  {C_WHITE}Maksimal 24 Jam Terakhir{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}│{pad(f' {C_CYAN}[3]{C_RESET} 💰 {C_WHITE}Atur Batas Harga Maksimal (WL){C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}│{pad(f' {C_YELLOW}[4]{C_RESET} 🔄 {C_WHITE}Reset Semua Filter{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}├{'─'*IW}┤\n│{pad(f' {C_RED}[0]{C_RESET} ❌ {C_WHITE}Batal{C_RESET}', IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
                f_op = input_frame_vf(f"\n{C_GREEN}➤ Pilih filter [1-4] atau: {C_RESET}").strip()
                if f_op == "1": filter_maks_jam = 1; hal_skrg = 0
                elif f_op == "2": filter_maks_jam = 24; hal_skrg = 0
                elif f_op == "3":
                    h_max = input_frame_vf(f"{C_CYAN}➤ Harga maksimal WL (cth: 500 = 5 DL): {C_RESET}").strip()
                    if h_max.replace(".", "", 1).isdigit(): filter_maks_wl = float(h_max); hal_skrg = 0
                elif f_op == "4": filter_maks_jam = None; filter_maks_wl = None; hal_skrg = 0
                continue
            if op == "0" or not op:
                break
            if op == "n" and hal_skrg < total_hal - 1:
                hal_skrg += 1
                continue
            if op == "p" and hal_skrg > 0:
                hal_skrg -= 1
                continue
            if op.isdigit() and (mulai + 1) <= int(op) <= akhir:
                pl = hasil[int(op) - 1]
                bersihkan_layar(); reset_frame_input()
                hc = C_GREEN if pl["wl"] != float("inf") else C_GRAY
                w_rel = format_waktu_relatif(pl.get("ts", ""))
                print(f"{C_CYAN}╭{'─'*IW}╮\n│{C_YELLOW}{pad(f' DETAIL PESAN #{int(op):02d}', IW)}{C_RESET}{C_CYAN}│\n├{'─'*IW}┤{C_RESET}")
                _hrg2 = pl["hrg"]; print(f"{C_CYAN}│{pad(f' Harga    : {hc}{_hrg2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _wld2 = trunc(f"DM : @{pl['usr']}" if pl["wld"] == "DM" else pl["wld"], 35); print(f"{C_CYAN}│{pad(f' World    : {C_YELLOW}{_wld2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _kat2 = trunc(pl["kat"], 35); print(f"{C_CYAN}│{pad(f' Kategori : {C_WHITE}{_kat2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _sub2 = trunc(pl["sub"], 34); print(f"{C_CYAN}│{pad(f' Channel  : {C_CYAN}#{_sub2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                _lbl_usr = "Pembeli " if pl.get("tipe") == "BUY" else "Penjual "
                _usr2 = trunc(pl["usr"], 35); print(f"{C_CYAN}│{pad(f' {_lbl_usr} : {C_WHITE}{_usr2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}│{pad(f' Waktu    : {C_GRAY}{w_rel}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}├{'─'*IW}┤\n│{C_YELLOW}{pad(' ISI PESAN:', IW)}{C_RESET}{C_CYAN}│\n├{'·'*IW}┤{C_RESET}")
                for b_txt in bungkus_teks_kotak(bersihkan_teks_dc(pl["kt"]), IW - 2):
                    wb = C_GREEN if (any(w in b_txt.lower() for w in kw_words) and b_txt.strip()) else C_WHITE
                    print(f"{C_CYAN}│ {wb}{trunc(b_txt, IW - 2)}{C_RESET}\033[{IW + 2}G{C_CYAN}│{C_RESET}")
                print(f"{C_CYAN}├{'─'*IW}┤\n│{pad(f' {C_GREEN}[W]{C_RESET} Salin World  {C_CYAN}[U]{C_RESET} User {C_RED}[B]{C_RESET} Blokir {C_YELLOW}[Enter]{C_RESET}', IW)}{C_CYAN}│\n╰{'─'*IW}╯{C_RESET}")
                d_op = input_frame_vf(f"\n{C_GREEN}➤ Pilihan [W/U/B/Enter]: {C_RESET}").strip().lower()
                if d_op == "w":
                    _wld2 = trunc(f"DM : @{pl['usr']}" if pl["wld"] == "DM" else pl["wld"], 35); print(f"{C_CYAN}│{pad(f' World    : {C_YELLOW}{_wld2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                    msg_c = f"{C_GREEN}✅ Disalin: {_ts} (Enter...){C_RESET}" if salin_ke_clipboard(_ts) else f"{C_YELLOW}📋 Salin manual: {_ts} (Enter...){C_RESET}"
                    input_frame_vf(msg_c)
                elif d_op == "b":
                    tambah_blacklist(pl["usr"], pl["wld"])
                    _wld2 = trunc(f"DM : @{pl['usr']}" if pl["wld"] == "DM" else pl["wld"], 35); print(f"{C_CYAN}│{pad(f' World    : {C_YELLOW}{_wld2}{C_RESET}', IW)}{C_CYAN}│{C_RESET}")
                    input_frame_vf(f"{C_RED}🚫 Penjual/World masuk Blacklist! (Enter...){C_RESET}")
                elif d_op == "u":
                    msg_u = f"{C_GREEN}✅ User disalin: {pl['usr']} (Enter...){C_RESET}" if salin_ke_clipboard(pl["usr"]) else f"{C_YELLOW}📋 Salin manual: {pl['usr']} (Enter...){C_RESET}"
                    input_frame_vf(msg_u)

if __name__ == "__main__": menu_vend_finder()

if __name__ == "__main__":
    menu_vend_finder()


# === HYBRID_VF_HOOK ===
try:
    from bot_official_adapter import headers_bot as _vf_hbot
    _gh_orig = get_headers
    def get_headers(token, *a, **kw):
        t = (token or "").strip()
        if t.startswith("Bot "):
            return _vf_hbot(t)
        return _gh_orig(token, *a, **kw)
except Exception:
    pass
# === END_HYBRID_VF_HOOK ===
