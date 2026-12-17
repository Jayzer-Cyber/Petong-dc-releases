import base64, gc, json, os, random, threading, time, requests
from requests.adapters import HTTPAdapter

_TOKEN_LOCKS, _GLOBAL_LOCK, _SESSIONS = {}, threading.Lock(), {}
_COOLDOWN_UNTIL, _WARN_COUNT, _LOCKED_TOKENS, _HEADERS_CACHE, _LAST_POST = {}, {}, {}, {}, {}

def _get_lock(t):
    with _GLOBAL_LOCK:
        return _TOKEN_LOCKS.setdefault(t, threading.Lock())

def get_session(t):
    with _GLOBAL_LOCK:
        if t not in _SESSIONS:
            s = requests.Session()
            s.mount("https://", HTTPAdapter(pool_connections=4, pool_maxsize=4, max_retries=0))
            _SESSIONS[t] = s
        return _SESSIONS[t]

def bersihkan_memori_ringan():
    with _GLOBAL_LOCK:
        if len(_HEADERS_CACHE) > 25: _HEADERS_CACHE.clear()
    gc.collect()

def tandai_token_terkunci(t, alasan="CAPTCHA / VERIFIKASI"):
    _LOCKED_TOKENS[t], _COOLDOWN_UNTIL[t] = alasan, time.time() + 86400

def is_token_terkunci(t):
    return (True, _LOCKED_TOKENS[t]) if t in _LOCKED_TOKENS else (False, "")

def buat_headers_aman(token, referer="https://discord.com"):
    tk = token.strip()
    if tk not in _HEADERS_CACHE:
        ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
        props = {"os":"Windows","browser":"Chrome","device":"","system_locale":"id-ID","browser_user_agent":ua,"browser_version":"134.0.0.0","os_version":"10","referrer":"","referring_domain":"","referrer_current":"","referring_domain_current":"","release_channel":"stable","client_build_number":482510,"client_event_source":None,"has_client_mods":False}
        b64 = base64.b64encode(json.dumps(props, separators=(",", ":")).encode()).decode()
        _HEADERS_CACHE[tk] = {"Authorization":tk,"User-Agent":ua,"Accept":"*/*","Accept-Language":"id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7","Origin":"https://discord.com","Sec-Ch-Ua":'"Chromium";v="134", "Not:A-Brand";v="24", "Google Chrome";v="134"',"Sec-Ch-Ua-Mobile":"?0","Sec-Ch-Ua-Platform":'"Windows"',"Sec-Fetch-Dest":"empty","Sec-Fetch-Mode":"cors","Sec-Fetch-Site":"same-origin","X-Debug-Options":"bugReporterEnabled","X-Discord-Locale":"id","X-Discord-Timezone":"Asia/Jakarta","X-Super-Properties":b64}
    h = dict(_HEADERS_CACHE[tk])
    h["Referer"] = referer if referer.startswith("https://discord.com") else "https://discord.com"
    return h

def is_token_cooldown(t):
    if is_token_terkunci(t)[0]: return True, 86400
    tk_k = t[-16:] if len(t) >= 16 else t
    disk = json.load(open("token_cooldown.json")) if os.path.exists("token_cooldown.json") else {}
    until = max(_COOLDOWN_UNTIL.get(t, 0), float(disk.get(tk_k, 0)))
    return (True, int(until - time.time())) if time.time() < until else (False, 0)

def catat_respons_api(t, code, resp=None):
    if resp is not None:
        try:
            rem, rst = resp.headers.get("X-RateLimit-Remaining"), resp.headers.get("X-RateLimit-Reset-After")
            if rem is not None and int(float(rem)) <= 1 and rst:
                _COOLDOWN_UNTIL[t] = max(_COOLDOWN_UNTIL.get(t, 0), time.time() + min(float(rst) + random.uniform(1.0, 2.5), 35.0))
        except Exception: pass
        if code in (400, 401, 403):
            try:
                d = resp.json()
                if "captcha_key" in d or d.get("code") in (40002, 40003, 20026):
                    tandai_token_terkunci(t, f"LOCKED ({d.get('code', 'CAPTCHA')})"); return
            except Exception: pass
    if code in (200, 201, 204): _WARN_COUNT[t] = 0
    elif code == 429:
        _WARN_COUNT[t] = _WARN_COUNT.get(t, 0) + 1
        if _WARN_COUNT[t] >= 2:
            _COOLDOWN_UNTIL[t] = time.time() + 900; _WARN_COUNT[t] = 0

def request_aman(method, url, token, referer="https://discord.com", **kw):
    if is_token_cooldown(token)[0]: return None
    with _get_lock(token):
        if method.upper() == "POST" and url.endswith("/messages"):
            gap = (_LAST_POST.get(token, 0) + random.uniform(4.5, 8.5)) - time.time()
            if gap > 0: time.sleep(gap)
        h = buat_headers_aman(token, referer=referer)
        h.update({k: v for k, v in kw.pop("headers", {}).items() if k.lower() != "authorization"})
        if method.upper() in ("POST", "PUT", "PATCH"):
            h.setdefault("Content-Type", "application/json")
            if url.endswith("/messages") and isinstance(kw.get("json"), dict):
                kw["json"].setdefault("nonce", str(int(time.time()*1000)*4194304 + random.randint(1000, 999999)))
                kw["json"].setdefault("tts", False)
        kw["headers"] = h; kw.setdefault("timeout", 15)
        time.sleep(random.uniform(0.7, 1.5))
        r = get_session(token).request(method, url, **kw)
        if method.upper() == "POST" and url.endswith("/messages"): _LAST_POST[token] = time.time()
        if not url.endswith("/typing"): catat_respons_api(token, r.status_code, resp=r)
        return r

def simulasi_mengetik(cid, token, durasi=None):
    if not is_token_cooldown(token)[0]:
        try:
            request_aman("POST", f"https://discord.com{cid}/typing", token, referer=f"https://discord.com{cid}", timeout=6)
            time.sleep(durasi if durasi is not None else random.uniform(1.8, 3.5))
        except Exception: pass
