import os
import base64, gc, json, random, threading, time, requests
from requests.adapters import HTTPAdapter

_TOKEN_LOCKS = {}
_GLOBAL_LOCK = threading.Lock()
_SESSIONS = {}
_COOLDOWN_UNTIL = {}
_WARN_COUNT = {}
_LOCKED_TOKENS = {}
_HEADERS_CACHE = {}

def _get_lock(token):
    with _GLOBAL_LOCK:
        if token not in _TOKEN_LOCKS:
            _TOKEN_LOCKS[token] = threading.Lock()
        return _TOKEN_LOCKS[token]

def get_session(token):
    with _GLOBAL_LOCK:
        if token not in _SESSIONS:
            s = requests.Session()
            adapter = HTTPAdapter(pool_connections=4, pool_maxsize=4, max_retries=0)
            s.mount("https://", adapter)
            s.mount("http://", adapter)
            _SESSIONS[token] = s
        return _SESSIONS[token]

def bersihkan_memori_ringan():
    with _GLOBAL_LOCK:
        if len(_HEADERS_CACHE) > 25:
            _HEADERS_CACHE.clear()
    gc.collect()

def tandai_token_terkunci(token, alasan="CAPTCHA / VERIFIKASI"):
    _LOCKED_TOKENS[token] = alasan
    _COOLDOWN_UNTIL[token] = time.time() + 86400

def is_token_terkunci(token):
    if token in _LOCKED_TOKENS:
        return True, _LOCKED_TOKENS[token]
    return False, ""

def buat_headers_aman(token, referer="https://discord.com"):
    tk_clean = token.strip()
    if tk_clean not in _HEADERS_CACHE:
        props = {
            "os": "Android",
            "browser": "Chrome",
            "device": "",
            "system_locale": "id-ID",
            "browser_user_agent": "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
            "browser_version": "131.0.0.0",
            "os_version": "13",
            "referrer": "",
            "referring_domain": "",
            "referrer_current": "",
            "referring_domain_current": "",
            "release_channel": "stable",
            "client_build_number": 346892,
            "client_event_source": None
        }
        b64_props = base64.b64encode(json.dumps(props, separators=(",", ":")).encode()).decode()
        _HEADERS_CACHE[tk_clean] = {
            "Authorization": tk_clean,
            "User-Agent": props["browser_user_agent"],
            "Accept": "*/*",
            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
                        "Origin": "https://discord.com",
            "X-Discord-Locale": "id",
            "X-Discord-Timezone": "Asia/Jakarta",
            "X-Super-Properties": b64_props,
        }
    hdrs = dict(_HEADERS_CACHE[tk_clean])
    hdrs["Referer"] = referer
    return hdrs

def is_token_cooldown(token):
    terkunci, alasan = is_token_terkunci(token)
    if terkunci:
        return True, 86400
    until = _COOLDOWN_UNTIL.get(token, 0)
    if time.time() < until:
        return True, int(until - time.time())
    return False, 0

def catat_respons_api(token, status_code, resp=None):
    if resp is not None:
        try:
            rem = resp.headers.get("X-RateLimit-Remaining")
            reset_after = resp.headers.get("X-RateLimit-Reset-After")
            if rem is not None and int(float(rem)) <= 1 and reset_after is not None:
                jeda_aman = min(float(reset_after) + random.uniform(0.6, 1.5), 30.0)
                _COOLDOWN_UNTIL[token] = max(_COOLDOWN_UNTIL.get(token, 0), time.time() + jeda_aman)
        except Exception:
            pass

        if status_code == 401:
            tandai_token_mati_401(token, True)
        if status_code in (400, 401, 403):
            try:
                ctype = resp.headers.get("Content-Type", "")
                if "application/json" in ctype:
                    data = resp.json()
                    if "captcha_key" in data or data.get("code") in (40002, 40003, 20026):
                        tandai_token_terkunci(token, f"LOCKED/CAPTCHA ({data.get('code', 'CAPTCHA')})")
                        return
            except Exception:
                pass

    if status_code in (200, 201, 204):
        _WARN_COUNT[token] = 0
        return
    if status_code == 429:
        _WARN_COUNT[token] = _WARN_COUNT.get(token, 0) + 1
        if _WARN_COUNT[token] >= 3:
            _COOLDOWN_UNTIL[token] = time.time() + 900
            _WARN_COUNT[token] = 0

def request_aman(method, url, token, referer="https://discord.com", **kwargs):
    cd, _ = is_token_cooldown(token)
    if cd:
        return None
    lock = _get_lock(token)
    with lock:
        sess = get_session(token)
        hdrs = buat_headers_aman(token, referer=referer)
        if "headers" in kwargs and isinstance(kwargs["headers"], dict):
            for k, v in kwargs["headers"].items():
                if k.lower() != "authorization":
                    hdrs[k] = v
        kwargs["headers"] = hdrs
        if method.upper() in ("POST", "PUT", "PATCH"):
            hdrs.setdefault("Content-Type", "application/json")
        kwargs.setdefault("timeout", 15)
        time.sleep(random.uniform(0.4, 0.9))
        resp = None
        if not url.endswith("/typing") and "https://discord.com" in url:
            try:
                _br = __import__("api_ekstra").bridge_http_browser(method, url, token, kwargs.get("json"))
                if _br and isinstance(_br.get("status"), int) and _br["status"] > 0:
                    resp = type("R", (), {"status_code": _br["status"], "text": str(_br.get("data", {})), "headers": {"Content-Type": "application/json"}, "json": lambda s, x=_br.get("data", {}): x})()
            except Exception:
                resp = None
        if resp is None:
            open(os.path.join(os.path.dirname(__file__),"bridge_debug.log"),"a").write("TIMEOUT_NO_BROWSER: "+str(url)+"\n")
            return None
        if not url.endswith("/typing"):
            catat_respons_api(token, resp.status_code, resp=resp)
        return resp

def simulasi_mengetik(ch_id, token, durasi=None):
    cd, _ = is_token_cooldown(token)
    if cd:
        return
    try:
        url = f"https://discord.com" + f"/api/v9/channels/{ch_id}/typing"
        request_aman("POST", url, token, referer=f"https://discord.com{ch_id}", timeout=6)
        time.sleep(durasi if durasi is not None else random.uniform(1.1, 2.2))
    except Exception:
        pass


def _norm_tk(token):
    return (token or "").strip().strip('"').strip("'")

def tandai_token_mati_401(token, mati=True):
    import json
    tk = _norm_tk(token)
    if not tk: return
    for b in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        dp = os.path.join(b, "token_dead.json")
        try:
            d = json.load(open(dp, encoding="utf-8")) if os.path.exists(dp) else {}
            if mati: d[tk] = True
            else: d.pop(tk, None)
            with open(dp + ".tmp", "w", encoding="utf-8") as f:
                json.dump(d, f); f.flush(); os.fsync(f.fileno())
            os.replace(dp + ".tmp", dp)
        except Exception: pass

def pastikan_gateway_aktif(token):
    return

_DOH_DC = {}
_orig_u3 = None
def _res_doh(host):
    if host in _DOH_DC and time.time() - _DOH_DC[host][1] < 300:
        return _DOH_DC[host][0]
    try:
        import urllib.request
        req = urllib.request.Request(f"https://dns.google/resolve?name={host}&type=A", headers={"Accept": "application/dns-json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            for a in json.loads(r.read().decode()).get("Answer", []):
                if a.get("type") == 1 and a.get("data"):
                    _DOH_DC[host] = (a["data"].strip(), time.time())
                    return _DOH_DC[host][0]
    except Exception:
        pass
    return None

def _pasang_doh_dc():
    global _orig_u3
    if _orig_u3 is not None:
        return
    try:
        import urllib3.util.connection as u3c
        _orig_u3 = u3c.create_connection
        def _pconn(addr, *a, **kw):
            h, p = addr
            if isinstance(h, str) and (h == "discord.com" or h.endswith(".discord.com") or h.endswith(".discord.gg")):
                try:
                    return _orig_u3(addr, *a, **kw)
                except Exception:
                    ip = _res_doh(h)
                    if ip:
                        return _orig_u3((ip, p), *a, **kw)
                    raise
            return _orig_u3(addr, *a, **kw)
        u3c.create_connection = _pconn
    except Exception:
        pass
_pasang_doh_dc()


def reset_session(token):
    tk = (token or "").strip().strip('"').strip("'")
    with _GLOBAL_LOCK:
        s = _SESSIONS.pop(tk, None)
        if s is not None:
            try:
                s.close()
            except Exception:
                pass


# === HYBRID_BOT_USER_HOOK ===
try:
    from bot_official_adapter import BOT_UA as _BOT_UA
    _bh_orig = buat_headers_aman
    def buat_headers_aman(token, *a, **kw):
        h = _bh_orig(token, *a, **kw)
        t = (token or "").strip()
        if isinstance(h, dict) and t.startswith("Bot "):
            h["Authorization"] = t
            h["User-Agent"] = _BOT_UA
            for k in ["X-Super-Properties", "X-Debug-Options", "X-Discord-Locale", "X-Discord-Timezone"]:
                h.pop(k, None)
        return h
except Exception:
    pass
# === END_HYBRID_HOOK ===

def bersihkan_status_mati_token(token):
    tandai_token_mati_401(token, False)

def tunggu_jeda_lintas_fitur(*a, **kw):
    import random, time
    time.sleep(random.uniform(0.35, 0.85))
    return 0

def py(*a, **kw):
    return None

# === AUTO_STUB_SAFE ===
def catat_aktivitas_fitur(*a, **kw):
    return None
