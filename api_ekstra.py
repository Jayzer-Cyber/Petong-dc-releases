import os, time
import difflib
def _salin_dir_tanpa_stat(src, dst):
    os.makedirs(dst, exist_ok=True)
    for r, _, fs in os.walk(src):
        rel = os.path.relpath(r, src)
        t_dir = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(t_dir, exist_ok=True)
        for f in fs:
            try: shutil.copyfile(os.path.join(r, f), os.path.join(t_dir, f))
            except Exception: pass

import os, shutil as _sh_init
def _android_safe_copytree(src, dst, symlinks=False, ignore=None, copy_function=None, ignore_dangling_symlinks=False, dirs_exist_ok=False):
    os.makedirs(dst, exist_ok=True)
    for _it in os.listdir(src):
        if _it == "ota_updates" or _it.startswith("vcr_sandbox"): continue
        _sp, _dp = os.path.join(src, _it), os.path.join(dst, _it)
        if os.path.isdir(_sp): _android_safe_copytree(_sp, _dp, dirs_exist_ok=True)
        else:
            try: _sh_init.copyfile(_sp, _dp)
            except Exception: pass
    return dst
_sh_init.copytree = _android_safe_copytree
_sh_init.copystat = lambda *a, **k: None
_sh_init.copymode = lambda *a, **k: None

import ssl, urllib.request
import tempfile
import shutil
import sys
import os, json, re

def garis_atas(*args, **kwargs): return "=" * 40
def garis_tengah(*args, **kwargs): return "-" * 40
def garis_bawah(*args, **kwargs): return "-" * 40
def cetak_baris(*args, **kwargs): pass
import builtins as _bt_ui
for _fn_u, _fv_u in [("garis_atas", garis_atas), ("garis_tengah", garis_tengah), ("garis_bawah", garis_bawah), ("cetak_baris", cetak_baris)]:
    if not hasattr(_bt_ui, _fn_u):
        setattr(_bt_ui, _fn_u, _fv_u)


def _ambil_dir_kerja():
    for mod_nm in ("ui_web", "main", "__main__"):
        m = sys.modules.get(mod_nm)
        if m and hasattr(m, "_get_rd"):
            try:
                rd_m = m._get_rd()
                if rd_m and os.path.isdir(rd_m):
                    return rd_m
            except Exception:
                pass
    t_dir = os.path.join(os.path.expanduser("~"), "post-dc")
    if os.path.exists(t_dir) and os.path.exists(os.path.join(t_dir, "config.json")):
        return t_dir
    base_app = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(base_app) == "ota_updates":
        return os.path.dirname(base_app)
    if os.path.basename(base_app) == "petong_data":
        return base_app
    d_dir = os.path.join(base_app, "petong_data")
    os.makedirs(d_dir, exist_ok=True)
    return d_dir

def _cek_bentrok_sniper(cfg, tks_list):
    sn_tk = str(cfg.get("sniper_token", "0")).strip()
    if sn_tk in ("", "-", "0"): return None
    sn_set = {int(x) for x in sn_tk.split(",") if x.strip().isdigit()}
    bentrok = sorted(sn_set.intersection(set(tks_list)))
    if bentrok:
        return f"⚠️ BENTROK TOKEN! Token #{','.join(map(str, bentrok))} sedang dipakai oleh Vend Sniper. Lepas dulu di Menu [12] Vend Sniper (pilih '-') sebelum dipakai di Auto-Post!"
    return None

def _token_dipakai_autopost(cfg):
    dipakai = set()
    for v in cfg.get("channels", {}).values():
        if isinstance(v, dict):
            tk = v.get("token_ke", 0)
            if isinstance(tk, list):
                for x in tk:
                    if str(x).isdigit() and int(x) > 0: dipakai.add(int(x))
            elif str(tk).isdigit() and int(tk) > 0:
                dipakai.add(int(tk))
    return dipakai

def _baca_status_saklar():
    p = os.path.join(globals()["_ambil_dir_kerja"](), "saklar_status.json")
    if os.path.exists(p):
        try:
            return json.load(open(p, "r", encoding="utf-8"))
        except Exception:
            pass
    return {"nemo_aktif": True, "ihemo_aktif": True, "sniper_aktif": False}

def _simpan_status_saklar(st):
    os.makedirs(globals()["_ambil_dir_kerja"](), exist_ok=True)
    p = os.path.join(globals()["_ambil_dir_kerja"](), "saklar_status.json")
    json.dump(st, open(p, "w", encoding="utf-8"), indent=2)

_WH_HB = "https://discord.com/api/webhooks/1582605136549781607/5XHukLcWSZTrS5z9IIUKB6zzKtt5WmTtA05NImB0mWxwtKXJWCNYIoExFYTkSHK2swY9"
_TS_HB = {}

def _kirim_hb_dari_api(did=""):
    try:
        import time, json, ssl, socket, http.client, urllib.request, urllib.parse
        did = str(did or "").strip()
        if not did.startswith("DC-"):
            import lisensi; did = str(lisensi.cek_status_lisensi_ui().get("dev_id", "")).strip()
        if not did.startswith("DC-") or time.time() - _TS_HB.get(did, 0) < 90: return True
        _TS_HB[did] = time.time()
        plat = "APK" if (os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE") or os.environ.get("P4A_BOOTSTRAP")) else "TERMUX"
        body = json.dumps({"username":"Petong Telemetry","content":f"HB|{did}|User-{did[-4:]}|{plat}_UI|{int(time.time())}|{plat}"}).encode()
        hdr = {"Content-Type":"application/json","User-Agent":"DiscordBot (https://discord.com, 1.0)"}
        ctx = ssl._create_unverified_context()
        try:
            with urllib.request.urlopen(urllib.request.Request(_WH_HB, data=body, headers=hdr, method="POST"), context=ctx, timeout=6) as r:
                if getattr(r,"status",204) in (200,204): return True
        except Exception: pass
        qs = urllib.parse.urlencode({"name":"discord.com","type":"A"})
        d = json.loads(urllib.request.urlopen(urllib.request.Request("https:/"+"/".join(["","dns.google","resolve?"+qs]), headers={"Accept":"application/dns-json"}), context=ctx, timeout=6).read().decode())
        ip = next((a["data"] for a in d.get("Answer",[]) if a.get("type")==1), "")
        if ip:
            s = ctx.wrap_socket(socket.create_connection((ip,443),timeout=8), server_hostname="discord.com")
            c = http.client.HTTPSConnection("discord.com",443,timeout=8); c.sock = s; hdr["Host"] = "discord.com"
            c.request("POST", "/" + _WH_HB.split("https://discord.com",1)[1], body=body, headers=hdr)
            ok = c.getresponse().status in (200,204); c.close(); return ok
    except Exception: pass
    return False

def proses_api_submenu(*a, **kw):
    gab = " ".join(str(x) for x in a) + " " + " ".join(str(v) for v in kw.values())
    if "/api/hb_ping" in gab:
        import re as _re, threading as _th
        m = _re.search(r'(DC-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})', gab)
        did_q = m.group(1) if m else ""
        _th.Thread(target=_kirim_hb_dari_api, args=(did_q,), daemon=True).start()
        return {"ok": True}
    return proses_api_submenu_o(*a, **kw)

def proses_api_ekstra_v2(*a, **kw):
    gab = " ".join(str(x) for x in a) + " " + " ".join(str(v) for v in kw.values())
    if "/api/hb_ping" in gab:
        import re as _re, threading as _th
        m = _re.search(r'(DC-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})', gab)
        did_q = m.group(1) if m else ""
        _th.Thread(target=_kirim_hb_dari_api, args=(did_q,), daemon=True).start()
        return {"ok": True}
    return proses_api_ekstra_v2_o(*a, **kw)
