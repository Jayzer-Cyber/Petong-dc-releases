import base64
def _uid_b64(tk):
    try:
        b = (tk or "").strip().strip('"').strip("'").split(".")[0]
        b += "=" * ((4 - len(b) % 4) % 4)
        u = base64.b64decode(b).decode("utf-8", errors="ignore").strip()
        return u if u.isdigit() else ""
    except Exception:
        return ""
import time
from colorama import Fore
from utils import tampilkan_progress_kirim
from safety_guard import request_aman

BASE_API = "https://discord.com" + "/api/v9"
USER_API = "https://discord.com"

def _ambil_token(headers):
    if isinstance(headers, dict):
        return headers.get("Authorization", "")
    return str(headers or "")

def hapus_pesan_lama(ch_id, cfg, headers):
    token = _ambil_token(headers)
    if not token:
        return
    ref = "https://discord.com"
    try:
        msg_id = cfg["last_message_id"]
        if not msg_id:
            if not cfg["user_id"]:
                cfg["user_id"] = _uid_b64(token)
            if cfg["user_id"]:
                r_msgs = request_aman("GET", f"{BASE_API}/channels/{ch_id}/messages?limit=20", token, referer=ref, timeout=15)
                if r_msgs is not None and r_msgs.status_code == 200:
                    msg_id = next((m["id"] for m in r_msgs.json() if m.get("author", {}).get("id") == cfg["user_id"]), None)
        if msg_id:
            r_del = request_aman("DELETE", f"{BASE_API}/channels/{ch_id}/messages/{msg_id}", token, referer=ref, timeout=15)
            if r_del is not None and r_del.status_code in (200, 204):
                cfg["last_message_id"] = None
    except Exception:
        pass

_CACHE_SLOWMODE = {}

def cek_slowmode_channel(ch_id, headers):
    now = time.time()
    if ch_id in _CACHE_SLOWMODE and (now - _CACHE_SLOWMODE[ch_id][1]) < 600:
        return _CACHE_SLOWMODE[ch_id][0]
    token = _ambil_token(headers)
    if not token:
        return 0
    try:
        r = request_aman("GET", f"{BASE_API}/channels/{ch_id}", token, referer=f"https://discord.com/channels/@me/{ch_id}", timeout=10)
        if r is not None and r.status_code == 200:
            val = int(r.json().get("rate_limit_per_user", 0))
            _CACHE_SLOWMODE[ch_id] = (val, now)
            return val
    except Exception:
        pass
    return 0

def verifikasi_pesan_terkirim(ch_id, msg_id, headers):
    if not msg_id:
        return False, "ID pesan kosong"
    token = _ambil_token(headers)
    if not token:
        return False, "Token kosong"
    ref = "https://discord.com"
    for langkah in range(3):
        tampilkan_progress_kirim(70 + (langkah * 8), f"Verifikasi server ({langkah + 1}/3)...", Fore.YELLOW)
        time.sleep(1)
    for _ in range(2):
        try:
            r_cek = request_aman("GET", f"{BASE_API}/channels/{ch_id}/messages?limit=20", token, referer=ref, timeout=15)
            if r_cek is None:
                return False, "Token dalam jeda keamanan"
            if r_cek.status_code == 200:
                for m in r_cek.json():
                    if m.get("id") == msg_id:
                        return True, "Terverifikasi muncul di channel"
                return False, "Terhapus AutoMod/Bot server"
            elif r_cek.status_code == 429:
                time.sleep(min(float(r_cek.json().get("retry_after", 3)) + 1, 6))
            else:
                return False, f"Gagal cek HTTP {r_cek.status_code}"
        except Exception as e:
            return False, f"Timeout cek: {e}"
    return False, "Rate limit saat cek"

_CACHE_UID_SELF = {}

def cek_pesan_terakhir_sendiri(ch_id, token, semua_tokens=None):
    ref = "https://discord.com"
    semua_tk = semua_tokens or [token]
    for tk in semua_tk:
        if tk not in _CACHE_UID_SELF:
            _CACHE_UID_SELF[tk] = _uid_b64(tk)
    uid_kita = {u for u in _CACHE_UID_SELF.values() if u}
    if not uid_kita:
        return False
    r = request_aman("GET", f"{BASE_API}/channels/{ch_id}/messages?limit=1", token, referer=ref, timeout=8)
    if r is not None and r.status_code == 200:
        arr = r.json()
        if isinstance(arr, list) and arr:
            last_auth = str(next(iter(arr), {}).get("author", {}).get("id", ""))
            return last_auth in uid_kita
    return False


def cek_waktu_mute_realtime(channel_id, headers):
    from datetime import datetime, timezone
    tok = _ambil_token(headers)
    gid = ""
    try:
        r_ch = request_aman("GET", f"{BASE_API}/channels/{channel_id}", tok, referer=f"https://discord.com/channels/@me/{channel_id}", timeout=8)
        if r_ch is not None and r_ch.status_code == 200:
            d_ch = r_ch.json()
            gid = str(d_ch.get("guild_id") or "")
            if gid:
                r_mem = request_aman("GET", f"{BASE_API}/guilds/{gid}/members/@me", tok, referer=f"https://discord.com/channels/{gid}/{channel_id}", timeout=8)
                if r_mem is not None and r_mem.status_code == 200:
                    cdu = r_mem.json().get("communication_disabled_until")
                    if cdu:
                        dt_end = datetime.fromisoformat(cdu.replace("Z", "+00:00"))
                        sisa_to = int((dt_end - datetime.now(timezone.utc)).total_seconds())
                        if sisa_to > 0:
                            return sisa_to, "TIMEOUT DC"
    except Exception:
        pass
    return 0, gid
