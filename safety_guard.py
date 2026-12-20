import base64, gc, os, json, random, threading, time, requests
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

def tandai_token_mati_401(token, mati=True):
    tk = token.strip().strip('"').strip("'")
    if not tk: return
    for base in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        dp = os.path.join(base, "token_dead.json")
        try:
            d = json.load(open(dp, encoding="utf-8")) if os.path.exists(dp) else {}
            if mati: d[tk] = True
            else: d.pop(tk, None)
            with open(dp + ".tmp", "w", encoding="utf-8") as f:
                json.dump(d, f); f.flush(); os.fsync(f.fileno())
            os.replace(dp + ".tmp", dp)
        except Exception:
            pass

def tandai_token_terkunci(token, alasan="CAPTCHA / VERIFIKASI"):
    _LOCKED_TOKENS[token] = alasan
    _COOLDOWN_UNTIL[token] = time.time() + 86400

def is_token_terkunci(token):
    if token in _LOCKED_TOKENS:
        return True, _LOCKED_TOKENS[token]
    return False, ""

def buat_headers_aman(token, referer="https://discord.com"):
    tk = token.strip().strip('"').strip("'")
    if tk not in _HEADERS_CACHE:
        ua = "Mozilla/5.0 (Linux; Android 13; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36"
        p = {"os":"Android","browser":"Chrome","device":"","system_locale":"id-ID","browser_user_agent":ua,"browser_version":"143.0.0.0","os_version":"13","referrer":"","referring_domain":"","referrer_current":"","referring_domain_current":"","release_channel":"stable","client_build_number":472910,"client_event_source":None,"has_client_mods":False}
        b64 = base64.b64encode(json.dumps(p, separators=(",",":")).encode()).decode()
        _HEADERS_CACHE[tk] = {"Authorization":tk,"User-Agent":ua,"Accept":"*/*","Accept-Language":"id-ID,id;q=0.9,en-US;q=0.8","Origin":"https://discord.com","Sec-Ch-Ua":'"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',"Sec-Ch-Ua-Mobile":"?1","Sec-Ch-Ua-Platform":'"Android"',"Sec-Fetch-Dest":"empty","Sec-Fetch-Mode":"cors","Sec-Fetch-Site":"same-origin","X-Discord-Locale":"id","X-Discord-Timezone":"Asia/Jakarta","X-Super-Properties":b64}
    h = dict(_HEADERS_CACHE[tk]); h["Referer"] = referer
    return h

def _load_cd_disk():
    try:
        if os.path.exists("token_cooldown.json"):
            return json.load(open("token_cooldown.json", encoding="utf-8"))
    except Exception:
        pass
    return {}

def _save_cd_disk(data):
    try:
        json.dump(data, open("token_cooldown.json", "w", encoding="utf-8"))
    except Exception:
        pass

def is_token_cooldown(token):
    terkunci, alasan = is_token_terkunci(token)
    if terkunci:
        return True, 86400
    tk_k = token[-16:] if len(token) >= 16 else token
    until = max(_COOLDOWN_UNTIL.get(token, 0), float(_load_cd_disk().get(tk_k, 0)))
    if time.time() < until:
        _COOLDOWN_UNTIL[token] = until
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
        if _WARN_COUNT[token] >= 1:
            _t_end = time.time() + 7200
            _COOLDOWN_UNTIL[token] = _t_end
            _d_cd = _load_cd_disk()
            _d_cd[token[-16:] if len(token) >= 16 else token] = _t_end
            _save_cd_disk(_d_cd)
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
        time.sleep(random.uniform(0.5, 1.2))
        resp = sess.request(method, url, **kwargs)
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
