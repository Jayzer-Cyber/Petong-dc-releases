import base64 as _b64_tk
def _get_uid_token(t):
    parts = t.strip().strip('"').strip("'").split(".")
    if len(parts) != 3 or len(t.strip()) < 50:
        return ""
    try:
        pad = "=" * ((4 - len(parts[0]) % 4) % 4)
        uid = _b64_tk.b64decode(parts[0] + pad).decode("utf-8")
        return uid if uid.isdigit() else ""
    except Exception:
        return ""

def _cek_user_me_aman(t):
    t_clean = t.strip().strip('"').strip("'")
    uid = _get_uid_token(t_clean)
    if not uid:
        return False, "Token Tidak Valid"
    rd_k = globals().get("_ambil_dir_kerja", lambda: os.getcwd())()
    # 1. Ambil nama user dari token_names.json (atau 1x fetch publik jika belum ada)
    nama_usr = ""
    np = os.path.join(rd_k, "token_names.json")
    mp = {}
    try:
        if os.path.exists(np):
            mp = json.load(open(np, encoding="utf-8"))
            nama_usr = str(mp.get(uid, "")).strip().lstrip("@")
    except Exception:
        mp = {}
    # 2. Cek apakah token tercatat mati 401 di token_dead.json
    is_dead = False
    for base_d in (rd_k, os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        dp = os.path.join(base_d, "token_dead.json")
        try:
            if os.path.exists(dp) and json.load(open(dp, encoding="utf-8")).get(t_clean):
                is_dead = True
                break
        except Exception:
            pass
    if is_dead:
        lbl = f"MATI (@{nama_usr})" if nama_usr else f"MATI (ID:{uid[-6:]})"
        return False, lbl
    if not nama_usr:
        try:
            sg = __import__("safety_guard")
            r = None  # Zero-ping anti-revoke 401
            if r.status_code == 200:
                nama_usr = str(r.json().get("username", "")).strip()
                if nama_usr:
                    mp[uid] = nama_usr
                    with open(np + ".tmp", "w", encoding="utf-8") as fn:
                        json.dump(mp, fn, indent=2); fn.flush(); os.fsync(fn.fileno())
                    os.replace(np + ".tmp", np)
        except Exception:
            pass
    return True, (nama_usr if nama_usr else f"ID:{uid[-6:]}")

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


def _reset_semua_token_mati_memori():
    try:
        BG_STATE["stats_token"] = {}
        BG_STATE["last_info"] = ""
        import safety_guard as _sg_r
        if hasattr(_sg_r, "bersihkan_status_token_mati"):
            _sg_r.bersihkan_status_token_mati()
        rd_r = (globals().get("_ambil_dir_kerja") or (lambda: os.getcwd()))()
        for d_r in {rd_r, os.getcwd(), os.path.join(rd_r, "petong_data"), os.path.join(os.getcwd(), "petong_data")}:
            for fn_r in ("token_dead.json", "token_cooldown.json"):
                fp_r = os.path.join(d_r, fn_r)
                if os.path.exists(fp_r):
                    open(fp_r, "w", encoding="utf-8").write("{}")
    except Exception:
        pass

def proses_api_submenu(path, body_str):
    data = json.loads(body_str) if isinstance(body_str, str) and body_str.strip() else (body_str if isinstance(body_str, dict) else {})
    if path == "/api/preset":
        import preset_manager
        return preset_manager.proses_preset(data if isinstance(data, dict) else {})
    if path == "/api/bersihkan_duplikat_pesan":
        try:
            import ui_web as _uw_clean
            if hasattr(_uw_clean, "_bersihkan_struktur_pesan_resmi"):
                _uw_clean._bersihkan_struktur_pesan_resmi()
        except Exception:
            pass
        return {"ok": True}
    if path in ("/api/bridge_pull", "/api/bridge_push"): return handle_bridge_api(path, d if isinstance(d:=data, dict) else {})
    if path == "/api/status_semua_pesan":
        try:
            rd = globals()["_ambil_dir_kerja"]()
            psn = os.path.join(rd, "pesan")
            cfg_p = os.path.join(rd, "config.json")
            os.makedirs(psn, exist_ok=True)
            cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
            ch_old = cfg.get("channels") or {}
            meta_bn, teks_bn = {}, {}
            for ok, ov in ch_old.items():
                if not isinstance(ov, dict): continue
                rel = ok.split(":", 1)[1].strip() if ":" in str(ok) else ov.get("file", str(ok))
                cid = ok.split(":", 1)[0].strip() if ":" in str(ok) else str(ov.get("channel_id") or ov.get("chid") or "").strip()
                srv = "nemo" if "nemo" in rel.lower() else ("ihemo" if "ihemo" in rel.lower() else "")
                bn = re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+[_\-\.\s]+", "", os.path.basename(rel)[:-4].lower()))
                if srv and bn:
                    p_m = meta_bn.get((srv, bn), {})
                    if cid.isdigit(): p_m["cid"] = cid
                    if ov.get("token_ke"): p_m["token_ke"] = ov["token_ke"]
                    if ov.get("jeda"): p_m["jeda"] = ov["jeda"]
                    meta_bn[(srv, bn)] = p_m
            for r, _, fs in os.walk(psn):
                for fn in fs:
                    if not fn.endswith(".txt"): continue
                    fp = os.path.join(r, fn)
                    rel = os.path.relpath(fp, psn).replace("\\", "/")
                    srv = "nemo" if "nemo" in rel.lower() else ("ihemo" if "ihemo" in rel.lower() else "")
                    bn = re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+[_\-\.\s]+", "", fn[:-4].lower()))
                    lns = open(fp, encoding="utf-8", errors="ignore").read().splitlines()
                    cid_f = next((x.split("=", 1)[1].strip() for x in lns if x.strip().upper().startswith(("CHANNEL_ID=", "CID=")) and x.split("=", 1)[1].strip().isdigit()), "")
                    body = [x for x in lns if not x.strip().upper().startswith(("CHANNEL_ID=", "CID="))]
                    if srv and bn:
                        if cid_f and not meta_bn.get((srv, bn), {}).get("cid"):
                            meta_bn.setdefault((srv, bn), {})["cid"] = cid_f
                        if "\n".join(body).strip() and (srv, bn) not in teks_bn:
                            teks_bn[(srv, bn)] = body
            sn, si = False, False
            for yd in sorted(os.listdir(psn), key=lambda x: (0 if ("・" in x and "'" in x) else (1 if "・" in x else 2), x)):
                yp = os.path.join(psn, yd)
                if not os.path.isdir(yp) or yd.startswith("00_"): continue
                yl = yd.lower()
                if "nemo" in yl and not sn: sn = True
                elif "ihemo" in yl and not si: si = True
                else:
                    shutil.rmtree(yp, ignore_errors=True); continue
                for sd in list(os.listdir(yp)):
                    sp = os.path.join(yp, sd)
                    if os.path.isdir(sp) and ("・" not in sd or "nemo" in sd.lower() or "ihemo" in sd.lower()) and not sd.startswith("00_"):
                        shutil.rmtree(sp, ignore_errors=True)
                    elif os.path.isdir(sp):
                        for fn in list(os.listdir(sp)):
                            if fn.endswith(".txt") and "・" not in fn:
                                try: os.remove(os.path.join(sp, fn))
                                except Exception: pass
            files_out, ch_baru = {}, {}
            hijau = kuning = merah = 0
            for r, _, fs in sorted(os.walk(psn)):
                rel_d = os.path.relpath(r, psn).replace("\\", "/")
                if rel_d == ".": continue
                srv = "nemo" if "nemo" in rel_d.lower() else ("ihemo" if "ihemo" in rel_d.lower() else "")
                if not srv: continue
                for fn in sorted(fs):
                    if not fn.endswith(".txt"): continue
                    fp = os.path.join(r, fn)
                    rel_f = f"{rel_d}/{fn}"
                    bn = re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+[_\-\.\s]+", "", fn[:-4].lower()))
                    m = meta_bn.get((srv, bn), {})
                    cid = m.get("cid", "")
                    body = teks_bn.get((srv, bn), [])
                    ada_isi = bool("\n".join(body).strip())
                    if cid or ada_isi:
                        out_lns = ([f"CHANNEL_ID={cid}"] if cid else []) + body
                        open(fp, "w", encoding="utf-8").write("\n".join(out_lns).strip() + "\n")
                    if cid and cid.isdigit():
                        ch_baru[f"{cid}:{rel_f}"] = {"file": rel_f, "jeda": m.get("jeda", 0), "token_ke": m.get("token_ke", 1)}
                        if ada_isi:
                            st = "hijau"; hijau += 1
                        else:
                            st = "kuning"; kuning += 1
                    else:
                        st = "merah"; merah += 1
                    files_out[rel_f] = {"status": st, "cid": cid, "ada_isi": ada_isi}
            if ch_baru:
                cfg["channels"] = ch_baru
                json.dump(cfg, open(cfg_p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            return {"ok": True, "files": files_out, "hijau": hijau, "kuning": kuning, "merah": merah}
        except Exception as _ex_st:
            return {"ok": False, "msg": str(_ex_st)}
    if path == "/api/maint_bgm_lokal":
        try:
            import base64, ssl, urllib.request
            rd = globals()["_ambil_dir_kerja"]()
            os.makedirs(rd, exist_ok=True)
            mp3_p = os.path.join(rd, "maint_bgm.mp3")
            url_p = os.path.join(rd, ".maint_bgm_url.txt")
            d_in = json.loads(body_str) if body_str else {}
            target_url = str(d_in.get("url") or "").strip()
            if not target_url:
                u_gh = "https://githubusercontent.com/Jayzer-Cyber/Auto-Post-Chanel-DC/main/lisensi_status.json"
                st_d = json.loads(urllib.request.urlopen(u_gh, context=ssl._create_unverified_context(), timeout=8).read().decode("utf-8", errors="ignore"))
                target_url = str(st_d.get("maint_bgm_url") or "").strip()
            if not target_url:
                return {"ok": False, "b64": ""}
            cached_url = open(url_p, encoding="utf-8").read().strip() if os.path.exists(url_p) else ""
            if (not os.path.exists(mp3_p)) or os.path.getsize(mp3_p) < 1024 or cached_url != target_url:
                req = urllib.request.Request(target_url, headers={"User-Agent": "Mozilla/5.0"})
                raw_mp3 = urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=20).read()
                if len(raw_mp3) >= 1024:
                    open(mp3_p, "wb").write(raw_mp3)
                    open(url_p, "w", encoding="utf-8").write(target_url)
            if os.path.exists(mp3_p) and os.path.getsize(mp3_p) >= 1024:
                b64_s = base64.b64encode(open(mp3_p, "rb").read()).decode("ascii")
                return {"ok": True, "b64": "data:audio/mpeg;base64," + b64_s}
            return {"ok": False, "b64": ""}
        except Exception as _ex_bgm:
            return {"ok": False, "msg": str(_ex_bgm), "b64": ""}
    if path == "/api/impor_chid":
        import urllib.request, builtins, io, contextlib
        d = json.loads(body_str) if body_str else {}
        mentah = (d.get("voucher") or d.get("kode") or d.get("url") or "").strip()
        pilihan_srv = str(d.get("server_pilihan") or "1").strip()
        m_url = re.search(r'https?://gist\.githubusercontent\.com/[^\s"\x27]+', mentah)
        if not m_url:
            return {"ok": False, "msg": "Link Gist tidak ditemukan!"}
        try:
            isi_py = urllib.request.urlopen(urllib.request.Request(m_url.group(0), headers={"User-Agent": "Mozilla/5.0"}), context=ssl._create_unverified_context(), timeout=15).read().decode("utf-8", errors="ignore")
            rd_asli = globals()["_ambil_dir_kerja"]() if os.path.isdir(globals()["_ambil_dir_kerja"]()) else os.path.dirname(os.path.abspath(__file__))
            _cp_awal = os.path.join(rd_asli, "config.json")
            _jml_sebelum = len(json.load(open(_cp_awal, encoding="utf-8")).get("channels", {})) if os.path.exists(_cp_awal) else 0
            import time as _tm_vcr
            for _old_v in os.listdir(rd_asli):
                if _old_v.startswith(".vcr_sandbox"):
                    shutil.rmtree(os.path.join(rd_asli, _old_v), ignore_errors=True)
            sbx = os.path.join(rd_asli, f".vcr_sandbox_{int(_tm_vcr.time()*1000)}")
            sbx_pd = os.path.join(sbx, "post-dc")
            sbx_psn = os.path.join(sbx_pd, "pesan")
            os.makedirs(sbx_psn, exist_ok=True)
            _sumber_pesan = os.path.join(rd_asli, "pesan") if os.path.isdir(os.path.join(rd_asli, "pesan")) else rd_asli
            for it in os.listdir(_sumber_pesan):
                sp = os.path.join(_sumber_pesan, it)
                if it.startswith(("01_", "02_")) and os.path.isdir(sp):
                    _salin_dir_tanpa_stat(sp, os.path.join(sbx_pd, it))
                    _salin_dir_tanpa_stat(sp, os.path.join(sbx_psn, it))
            _cfg_sbx_init = os.path.join(sbx_pd, "config.json")
            _cfg_asal = os.path.join(rd_asli, "config.json") if os.path.isfile(os.path.join(rd_asli, "config.json")) else os.path.join(_sumber_pesan, "config.json")
            if os.path.isfile(_cfg_asal):
                shutil.copyfile(_cfg_asal, _cfg_sbx_init)
            else:
                json.dump({"channels": {}}, open(_cfg_sbx_init, "w", encoding="utf-8"), indent=2)
            for _tf in ("tokens.txt", "token.txt"):
                _tfp = os.path.join(rd_asli, _tf)
                if os.path.isfile(_tfp) and os.path.getsize(_tfp) > 5:
                    shutil.copyfile(_tfp, os.path.join(sbx_pd, "tokens.txt"))
                    shutil.copyfile(_tfp, os.path.join(sbx_pd, "token.txt"))
                    break

            # FIX CHID V3: Siapkan lokasi token yang diminta voucher
            sbx_dc = os.path.join(sbx, "dc")
            os.makedirs(sbx_dc, exist_ok=True)

            _token_src = None
            for _candidate in (
                os.path.join(sbx_pd, "tokens.txt"),
                os.path.join(sbx_pd, "token.txt"),
                os.path.join(rd_asli, "tokens.txt"),
                os.path.join(rd_asli, "token.txt")
            ):
                if os.path.isfile(_candidate) and os.path.getsize(_candidate) > 0:
                    _token_src = _candidate
                    break

            if _token_src:
                for _nama in ("tokens.txt", "token.txt"):
                    _dst = os.path.join(sbx_dc, _nama)
                    with open(_token_src, "rb") as _src:
                        with open(_dst, "wb") as _out:
                            shutil.copyfileobj(_src, _out)
                    try:
                        os.chmod(_dst, 0o777)
                    except OSError:
                        pass

            cwd_lama = os.getcwd()
            home_lama = os.environ.get("HOME", "")
            os.environ["HOME"] = sbx
            try:
                import lisensi as _lis_vcr
                os.environ["PETONG_DEV_ID"] = str(_lis_vcr.dapatkan_device_id() or "")
            except Exception:
                pass
            os.chdir(sbx_pd)
            urutan = ["1", "2"] if pilihan_srv == "3" else [pilihan_srv]
            hasil_gabung = []
            old_in, old_ex, old_argv, _orig_urlopen = builtins.input, os._exit, list(sys.argv), urllib.request.urlopen
            def old_urlopen(req, *a, **kw):
                if "context" not in kw:
                    kw["context"] = ssl._create_unverified_context()
                return _orig_urlopen(req, *a, **kw)
            sys.argv[0] = os.path.join(tempfile.gettempdir(), "ot_chid_aman.py")
            os._exit = lambda code=0: (_ for _ in ()).throw(SystemExit(code))
            try:
                for idx_p, srv_kode in enumerate(urutan):
                    tahan_burn = (idx_p < len(urutan) - 1)
                    if tahan_burn:
                        def _urlopen_tahan(req, *a, **kw):
                            if hasattr(req, "get_method") and req.get_method() == "DELETE":
                                class _Dummy:
                                    def read(self): return b"{}"
                                    def __enter__(self): return self
                                    def __exit__(self, *x): pass
                                return _Dummy()
                            return old_urlopen(req, *a, **kw)
                        urllib.request.urlopen = _urlopen_tahan
                    else:
                        urllib.request.urlopen = old_urlopen

                    out_buf = io.StringIO()
                    builtins.input = lambda prompt="", k=srv_kode: k if "server" in str(prompt).lower() else ("2" if "jeda" in str(prompt).lower() else "1")
                    _orig_dunder_stdout = sys.__stdout__
                    sys.__stdout__ = out_buf
                    try:
                        with contextlib.redirect_stdout(out_buf):
                            import types as _tp
                            try:
                                import colorama as _rc_api
                            except Exception:
                                _rc_api = None
                            if _rc_api is None and "colorama" not in sys.modules:
                                try:
                                    import colorama
                                except ImportError:
                                    _cm = _tp.ModuleType("colorama")
                                    _cm.Fore = type("F", (), {"__getattr__": lambda s, n: ""})()
                                    _cm.init = lambda **kw: None
                                    sys.modules["colorama"] = _cm
                            os.makedirs(sbx_pd, exist_ok=True)
                        if os.path.isdir(os.path.join(rd_asli, "pesan")) and not os.path.exists(os.path.join(sbx_pd, "pesan")): shutil.copytree(os.path.join(rd_asli, "pesan"), os.path.join(sbx_pd, "pesan"), dirs_exist_ok=True)
                        for _fn_tk in ("token.txt", "tokens.txt", "config.json"):
                            _src_tk = os.path.join(rd_asli, _fn_tk)
                            if os.path.isfile(_src_tk):
                                try: shutil.copyfile(_src_tk, os.path.join(sbx_pd, _fn_tk))
                                except Exception: pass
                        _cfg_sbx_init = os.path.join(sbx_pd, "config.json")
                        if not os.path.exists(_cfg_sbx_init):
                            open(_cfg_sbx_init, "w", encoding="utf-8").write('{"channels": {}}')
                        try:
                            import ssl as _ssl, requests as _req
                            _ssl._create_default_https_context = _ssl._create_unverified_context
                            _orig_req = _req.Session.request
                            def _req_nossl(self, method, url, **kw):
                                kw["verify"] = False
                                return _orig_req(self, method, url, **kw)
                            _req.Session.request = _req_nossl
                        except Exception:
                            pass
                        try:
                            import lisensi as _lis_m
                            os.environ["PETONG_DEV_ID"] = str(_lis_m.dapatkan_device_id()).strip().upper()
                        except Exception:
                            pass
                        for _scfg in (os.path.join(sbx_pd, "config.json"), os.path.join(sbx, "post-dc", "config.json")):
                            if os.path.exists(_scfg):
                                try:
                                    _sd = json.load(open(_scfg, encoding="utf-8"))
                                    _sd["channels"] = {}
                                    json.dump(_sd, open(_scfg, "w", encoding="utf-8"), indent=2)
                                except Exception:
                                    pass
                        for _sdir in (sbx_pd, os.path.join(sbx, "post-dc", "pesan")):
                            if os.path.isdir(_sdir):
                                for _sr, _, _sfs in os.walk(_sdir):
                                    for _sfn in _sfs:
                                        if _sfn.endswith(".txt"):
                                            _sfp = os.path.join(_sr, _sfn)
                                            try:
                                                _slns = [x for x in open(_sfp, encoding="utf-8", errors="ignore").read().splitlines() if not x.strip().upper().startswith(("CHANNEL_ID=", "CID="))]
                                                open(_sfp, "w", encoding="utf-8").write("\n".join(_slns))
                                            except Exception:
                                                pass
                        _vcr_ns = {"__name__": "__main__", "__file__": sys.argv[0], "garis_atas": garis_atas, "garis_tengah": garis_tengah, "garis_bawah": garis_bawah, "cetak_baris": cetak_baris}; exec(isi_py, _vcr_ns, _vcr_ns)
                    except SystemExit:
                        pass
                    except Exception as _ex_vcr:
                        out_buf.write(f"\n❌ Error: {_ex_vcr}\n")
                    finally:
                        sys.__stdout__ = _orig_dunder_stdout
                    teks = re.sub(r'\x1b\[[0-9;]*m', '', out_buf.getvalue()).strip()
                    baris = [re.sub(r"[═╔╚║╠╣─]+", "", x).strip() for x in teks.splitlines() if re.sub(r"[═╔╚║╠╣─]+", "", x).strip()]
                    if tahan_burn:
                        baris = [x for x in baris if "hangus" not in x.lower()]
                    if baris:
                        hasil_gabung.append(f"[Server {srv_kode}] " + " | ".join(baris[-6:]))
            finally:
                builtins.input, os._exit, urllib.request.urlopen = old_in, old_ex, old_urlopen
                sys.argv[:] = old_argv
                if home_lama: os.environ["HOME"] = home_lama
                os.chdir(cwd_lama)
            _tujuan_psn = os.path.join(rd_asli, "pesan")
            os.makedirs(_tujuan_psn, exist_ok=True)
            _teks_txt_lama = {}
            for _r_pre, _, _fs_pre in os.walk(_tujuan_psn):
                for _fn_pre in _fs_pre:
                    if _fn_pre.endswith(".txt"):
                        _fp_pre = os.path.join(_r_pre, _fn_pre)
                        _rel_pre = os.path.relpath(_fp_pre, _tujuan_psn).replace("\\", "/")
                        try:
                            _lns_pre = [x for x in open(_fp_pre, encoding="utf-8", errors="ignore").read().splitlines() if not x.strip().upper().startswith(("CHANNEL_ID=", "CID="))]
                            if "\n".join(_lns_pre).strip():
                                _teks_txt_lama[_rel_pre] = _lns_pre
                                _teks_txt_lama[_rel_pre.replace("’", "'")] = _lns_pre
                                _teks_txt_lama[_rel_pre.replace("'", "’")] = _lns_pre
                        except Exception:
                            pass
            _bak_yatim = os.path.join(rd_asli, "pesan_yatim_bak")
            if os.path.isdir(_bak_yatim):
                shutil.rmtree(_bak_yatim, ignore_errors=True)
            _cfg_lama_map = {}
            _cfg_meta_lama = {}
            for _cp_in in (os.path.join(rd_asli, "config.json"), os.path.join(_tujuan_psn, "config.json")):
                if os.path.exists(_cp_in):
                    try:
                        _d_old = json.load(open(_cp_in, encoding="utf-8"))
                        for _ok, _ov in (_d_old.get("channels") or {}).items():
                            _ocid = _ok.split(":", 1)[0].strip() if ":" in str(_ok) else (str(_ov.get("channel_id") or _ov.get("chid") or _ov).strip() if isinstance(_ov, dict) else str(_ov).strip())
                            _orel = _ok.split(":", 1)[1].strip() if ":" in str(_ok) else (_ov.get("file", _ok) if isinstance(_ov, dict) else str(_ok))
                            if _orel:
                                _rk_norm = _orel.replace("\\", "/")
                                if _ocid.isdigit():
                                    _cfg_lama_map[_rk_norm] = _ocid
                                if isinstance(_ov, dict):
                                    _cfg_meta_lama[_rk_norm] = dict(_ov)
                    except Exception:
                        pass
            _sudah_nemo = False
            _sudah_ihemo = False
            for _yd in sorted(os.listdir(_tujuan_psn), key=lambda x: (0 if ("・" in x and "'" in x) else (1 if "・" in x else 2), x)):
                _yp = os.path.join(_tujuan_psn, _yd)
                if not os.path.isdir(_yp) or _yd.startswith("00_"):
                    continue
                _yl = _yd.lower()
                if "nemo" in _yl and not _sudah_nemo:
                    _sudah_nemo = True
                elif "ihemo" in _yl and not _sudah_ihemo:
                    _sudah_ihemo = True
                else:
                    shutil.rmtree(_yp, ignore_errors=True)
                    continue
                for _sub_d in list(os.listdir(_yp)):
                    _sp_sub = os.path.join(_yp, _sub_d)
                    if os.path.isdir(_sp_sub):
                        if ("・" not in _sub_d or "nemo" in _sub_d.lower() or "ihemo" in _sub_d.lower()) and not _sub_d.startswith("00_"):
                            shutil.rmtree(_sp_sub, ignore_errors=True)
                        else:
                            for _fn_c in list(os.listdir(_sp_sub)):
                                if _fn_c.endswith(".txt") and "・" not in _fn_c:
                                    try:
                                        os.remove(os.path.join(_sp_sub, _fn_c))
                                    except Exception:
                                        pass
            _SUP_MAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
            def _norm_seg(seg):
                s = str(seg).translate(_SUP_MAP).lower().strip()
                if s.endswith(".txt"):
                    s = s[:-4]
                s = re.sub(r"^\d+[_\-\.\s]+", "", s)
                return re.sub(r"[^a-z0-9]", "", s)
            def _norm_pair(rel_path):
                parts = [x for x in str(rel_path).replace("\\", "/").split("/") if x and x not in (".", "pesan", "post-dc")]
                if len(parts) >= 2:
                    return (_norm_seg(parts[-2]), _norm_seg(parts[-1]))
                return ("", _norm_seg(parts[0])) if parts else ("", "")
            _peta_pair, _peta_single = {}, {}
            def _simpan_peta(rel_path, cid):
                cid = str(cid).strip()
                if not cid.isdigit():
                    return
                kat_n, ch_n = _norm_pair(rel_path)
                if ch_n:
                    if kat_n:
                        _peta_pair[(kat_n, ch_n)] = cid
                    if ch_n not in _peta_single:
                        _peta_single[ch_n] = cid
            for _b in (sbx, sbx_psn, sbx_pd, os.path.join(sbx, "post-dc"), os.path.join(sbx, "pesan")):
                if not _b or not os.path.isdir(_b):
                    continue
                for _r, _, _fs in os.walk(_b):
                    for _fn in _fs:
                        _fp = os.path.join(_r, _fn)
                        _rel = os.path.relpath(_fp, _b).replace("\\", "/")
                        if _fn.endswith(".txt"):
                            try:
                                for _ln in open(_fp, encoding="utf-8", errors="ignore"):
                                    if _ln.strip().upper().startswith(("CHANNEL_ID=", "CID=")):
                                        _cv = _ln.strip().split("=", 1)[1].strip()
                                        if _cv.isdigit():
                                            _simpan_peta(_rel, _cv)
                            except Exception:
                                pass
                        elif _fn == "config.json":
                            try:
                                _d = json.load(open(_fp, encoding="utf-8"))
                                for _k, _v in (_d.get("channels") or {}).items():
                                    _cv = _k.split(":", 1)[0].strip() if ":" in str(_k) else (str(_v.get("channel_id") or _v.get("chid") or _v).strip() if isinstance(_v, dict) else str(_v).strip())
                                    _rf = _k.split(":", 1)[1].strip() if ":" in str(_k) else (_v.get("file", _k) if isinstance(_v, dict) else str(_k))
                                    if _cv.isdigit():
                                        _simpan_peta(_rf, _cv)
                            except Exception:
                                pass
            for _h_txt in hasil_gabung:
                _clean_h = re.sub(r"\x1b\[[0-9;]*m", "", str(_h_txt))
                for _m_ch, _m_id in re.findall(r"([^\n\r\"'\(\)\[\],+?]+?)\s*\((\d{16,22})\)", _clean_h):
                    _simpan_peta(_m_ch.strip(), _m_id.strip())
            if not _peta_pair and not _peta_single:
                shutil.rmtree(sbx, ignore_errors=True)
                return {"ok": False, "msg": "⚠️ Voucher tidak valid atau sudah hangus (1x pakai).\n\nData channel Anda tetap aman."}
            _FALLBACK_IDS = {
                ("nemo", "findsuppliers"): "1106191543452307537",
                ("nemo", "bfgpromoting"): "1106191560846082108",
                ("nemo", "bbmpromoting"): "1106191572573364264",
                ("nemo", "worldspromoting"): "1106191597298798662",
                ("nemo", "sspshoppromoting"): "1106191612339564554",
                ("nemo", "rspshoppromoting"): "1106191627204169828",
                ("nemo", "auctionpromoting"): "1416550150050021518",
                ("nemo", "guildadvertising"): "806442343880196117",
                ("ihemo", "findsuppliers"): "1110225979718258758",
                ("ihemo", "bfgpromoting"): "1110238017844674623",
                ("ihemo", "bbmpromoting"): "1110240593545789553",
                ("ihemo", "worldspromoting"): "1110240789201686601",
                ("ihemo", "sspshoppromoting"): "1110240841638887504",
                ("ihemo", "rspshoppromoting"): "1110240906021449821",
                ("ihemo", "guildadvertising"): "1110258369492680714",
            }
            _srv_kw = "nemo" if str(srv_kode) == "1" else "ihemo"
            _ch_s, _belum_cocok, _tambah_cnt, _tot_file_resmi = {}, [], 0, 0
            for _r_s, _, _fs_s in sorted(os.walk(_tujuan_psn)):
                _rel_d = os.path.relpath(_r_s, _tujuan_psn).replace("\\", "/")
                if _rel_d == ".":
                    continue
                _top_d = _rel_d.split("/")[0]
                if "nemo" not in _top_d.lower() and "ihemo" not in _top_d.lower():
                    continue
                _is_target_srv = (_srv_kw in _top_d.lower())
                for _fn_s in sorted(_fs_s):
                    if not _fn_s.endswith(".txt"):
                        continue
                    _tot_file_resmi += 1
                    _fp_s = os.path.join(_r_s, _fn_s)
                    _rel_f = f"{_rel_d}/{_fn_s}"
                    _isi_lama = open(_fp_s, encoding="utf-8", errors="ignore").read().splitlines() if os.path.exists(_fp_s) else []
                    _cid_lama = next((ln.strip().split("=", 1)[1].strip() for ln in _isi_lama if ln.strip().upper().startswith(("CHANNEL_ID=", "CID=")) and ln.strip().split("=", 1)[1].strip().isdigit()), "")
                    if not _cid_lama:
                        _cid_lama = _cfg_lama_map.get(_rel_f, "") or _cfg_lama_map.get(f"pesan/{_rel_f}", "")
                    _cid_v = _cid_lama
                    if _is_target_srv:
                        _kat_t, _ch_t = _norm_pair(_rel_f)
                        _baru = _peta_pair.get((_kat_t, _ch_t)) or _peta_single.get(_ch_t) or ""
                        if not _baru and _ch_t and _peta_single:
                            _k_nb = _ch_t[7:] if _ch_t.startswith("buysell") else _ch_t
                            for _pk, _pv in _peta_single.items():
                                _pk_nb = _pk[7:] if _pk.startswith("buysell") else _pk
                                if (_k_nb and _k_nb == _pk_nb) or (_ch_t.rstrip("s") == _pk.rstrip("s")):
                                    _baru = _pv
                                    break
                        if not _baru and len(_ch_t) >= 4 and _peta_single:
                            _m_fz = difflib.get_close_matches(_ch_t, list(_peta_single.keys()), n=1, cutoff=0.60)
                            if _m_fz:
                                _baru = _peta_single[_m_fz[0]]
                        if not _baru:
                            for (_fk_s, _fk_c), _fk_id in _FALLBACK_IDS.items():
                                if _fk_s == _srv_kw and (_ch_t == _fk_c or _ch_t.endswith(_fk_c)):
                                    _baru = _fk_id
                                    break
                        if _baru and _baru.isdigit():
                            if _baru != _cid_lama:
                                _tambah_cnt += 1
                            _cid_v = _baru
                            _sisa = _teks_txt_lama.get(_rel_f) or _teks_txt_lama.get(_rel_f.replace("’", "'")) or _teks_txt_lama.get(_rel_f.replace("'", "’")) or [x for x in _isi_lama if not x.strip().upper().startswith(("CHANNEL_ID=", "CID="))]
                            if _sisa:
                                open(_fp_s, "w", encoding="utf-8").write("\n".join([f"CHANNEL_ID={_cid_v}"] + _sisa).strip() + "\n")
                        elif not _cid_v:
                            _belum_cocok.append(_fn_s.replace(".txt", ""))
                    if _cid_v and _cid_v.isdigit():
                        _ent_lama = dict(_cfg_meta_lama.get(_rel_f) or _cfg_meta_lama.get(f"pesan/{_rel_f}") or {})
                        _ent_lama["file"] = _rel_f
                        _ent_lama.setdefault("jeda", 0)
                        _ent_lama.setdefault("token_ke", 1)
                        _ch_s[f"{_cid_v}:{_rel_f}"] = _ent_lama
            for _cp_out in (os.path.join(rd_asli, "config.json"), os.path.join(_tujuan_psn, "config.json")):
                _cfg_o = json.load(open(_cp_out, encoding="utf-8")) if os.path.exists(_cp_out) else {}
                _cfg_o["channels"] = _ch_s
                with open(_cp_out, "w", encoding="utf-8") as _fw_o:
                    json.dump(_cfg_o, _fw_o, indent=2, ensure_ascii=False)
            _tot_n = sum(1 for v in _ch_s.values() if "nemo" in v.get("file", "").lower())
            _tot_i = sum(1 for v in _ch_s.values() if "ihemo" in v.get("file", "").lower())
            _nm_srv_lbl = "Server 1 (The Lost Nemo)" if str(srv_kode) == "1" else "Server 2 (iHemo's Legacy)"
            _st_hangus = "🔥 Hangus (1x Pakai)" if any("hangus" in h.lower() or "terhapus" in h.lower() for h in hasil_gabung) else "✅ Selesai (1x Pakai)"
            _info_jml = f"🎯 Target: {_nm_srv_lbl}\n📥 Terisi Baru: +{_tambah_cnt} Channel\n📊 Total Aktif: {len(_ch_s)}/{_tot_file_resmi or 255} (Nemo: {_tot_n} | iHemo: {_tot_i})\n🔒 Status Voucher: {_st_hangus}"
            if _belum_cocok:
                _info_jml += f"\n⚠️ Sisa ({len(_belum_cocok)}): " + ", ".join(_belum_cocok[:10])
            shutil.rmtree(sbx, ignore_errors=True)
            return {"ok": True, "msg": _info_jml}
        except Exception as e:
            return {"ok": False, "msg": f"Gagal memproses voucher: {e}"}

    data = json.loads(body_str) if body_str else {}
    if path == "/api/jeda_massal":
        srv = data.get("server", "")
        jeda = max(0, int(data.get("jeda", 30)))
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        cnt = 0
        for info in cfg.get("channels", {}).values():
            if not srv or info.get("file", "").startswith(srv):
                info["jeda"] = jeda
                cnt += 1
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"⏱️ Jeda {cnt} channel diubah ke {jeda} detik!"}

    elif path == "/api/token_massal":
        srv = data.get("server", "")
        tks = [int(x.strip()) for x in str(data.get("token_ke", "1")).split(",") if x.strip().isdigit()] or [1]
        val = tks if len(tks) > 1 else tks[0]
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        err_b = _cek_bentrok_sniper(cfg, tks)
        if err_b: return {"ok": False, "msg": err_b}
        cnt = 0
        for info in cfg.get("channels", {}).values():
            if not srv or info.get("file", "").startswith(srv):
                info["token_ke"] = val
                cnt += 1
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"🔑 Token #{data.get('token_ke')} diterapkan ke {cnt} channel!"}

    elif path == "/api/simpan_autofix":
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        cfg["autofix_max_baris"] = max(3, int(data.get("max_baris", 9)))
        cfg["autofix_pemisah"] = str(data.get("pemisah", "|")).strip() or "|"
        cfg["autofix_simpan_file"] = bool(data.get("simpan_file", False))
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "🩹 Pengaturan Auto-Fix Format tersimpan!"}

    elif path == "/api/simpan_reply":
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        cfg["auto_reply_dm"] = str(data.get("teks", "")).strip()
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "💬 Teks Auto-Reply DM tersimpan!"}

    return proses_api_ekstra_v2(path, body_str)

def proses_api_ekstra_v2(path, body_str):
    data = json.loads(body_str) if isinstance(body_str, str) and body_str.strip() else (body_str if isinstance(body_str, dict) else {})
    data = json.loads(body_str) if body_str else {}
    if path == "/api/status":
        import time as _tm_st
        rd = globals()["_ambil_dir_kerja"]()
        cp = os.path.join(rd, "config.json")
        tp = os.path.join(rd, "tokens.txt") if os.path.exists(os.path.join(rd, "tokens.txt")) else os.path.join(rd, "token.txt")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        tkns = [x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip() and not x.strip().startswith("#")] if os.path.exists(tp) else []
        chs_cfg = cfg.get("channels") or {}
        ch_aktif_cnt = sum(1 for v in chs_cfg.values() if isinstance(v, dict) and v.get("file"))
        ch_l = BG_STATE.get("channel_configs") or {}
        items_l, aktif_msg, done_cnt, gagal_list = [], "", 0, list(BG_STATE.get("gagal_log") or [])
        if ch_l:
            now_2 = _tm_st.time()
            urut_2 = sorted(ch_l.items(), key=lambda x: (max(0, int(max(x[1].get("waktu_kirim_berikutnya", 0), x[1].get("waktu_limit_dc", 0)) - now_2)), float(x[1].get("last_sent_at", 0) or 0), float(x[1].get("waktu_kirim_berikutnya", 0) or 0)))
            for idx_2, (_c2, _i2) in enumerate(urut_2, 1):
                nm2 = _i2.get("nama_file", "").replace(".txt", "")
                frel2 = str(_i2.get("file_rel", ""))
                srv2 = "01_" if "01_" in frel2 else ("02_" if "02_" in frel2 else "")
                tk2 = int(_i2.get("nomor_token", 1))
                st2 = _i2.get("status", "siap"); lst2 = _i2.get("last_st", "")
                err2 = _i2.get("pesan_error") or _i2.get("error") or _i2.get("ket_gagal") or ""
                sisa2 = max(0, int(max(_i2.get("waktu_kirim_berikutnya", 0), _i2.get("waktu_limit_dc", 0)) - now_2))
                if sisa2 > 0 and st2 != "gagal": done_cnt += 1
                if st2 == "gagal" or err2:
                    item_g = f"❌ [T#{tk2:02d}] {nm2} — {err2 or 'Gagal kirim'}"
                    if not any(nm2 in x and (err2 or "Gagal") in x for x in gagal_list):
                        gagal_list.append(item_g)
                if st2 == "proses":
                    aktif_msg = f"🎯 ({idx_2}/{len(urut_2)}) {nm2} [T#{tk2:02d}] • Sedang mengirim..."
                items_l.append({"tk": f"T#{tk2:02d}", "srv": srv2, "nama": nm2, "st": st2, "last_st": lst2, "sisa": sisa2, "err": err2})
            if not aktif_msg:
                siap_2 = [c for _, c in urut_2 if not c.get("token_mati") and max(c.get("waktu_kirim_berikutnya", 0), c.get("waktu_limit_dc", 0)) <= now_2]
                aktif_msg = f"🎯 ({done_cnt}/{len(urut_2)}) Berikutnya: {siap_2[0].get('nama_file','').replace('.txt','')}" if siap_2 else f"⏳ ({done_cnt}/{len(urut_2)}) Menunggu jeda..."
        for d_lg in {rd, os.getcwd(), os.path.join(rd, "petong_data")}:
            fp_g = os.path.join(d_lg, "log_gagal.txt")
            if os.path.exists(fp_g):
                for ln_g in open(fp_g, encoding="utf-8", errors="ignore").read().splitlines()[-50:]:
                    if ln_g.strip() and ln_g.strip() not in gagal_list:
                        gagal_list.append(ln_g.strip())
        st_tk2 = BG_STATE.get("stats_token") or {}
        tk_badges = [{"tk": f"T#{k:02d}", "ok": v.get("ok", 0), "lmt": v.get("limit", 0), "mati": bool(v.get("invalid"))} for k, v in sorted(st_tk2.items())]
        log_data = {"total": len(items_l), "done": done_cnt, "aktif_msg": aktif_msg, "last_info": BG_STATE.get("last_info", ""), "kirim_prog": BG_STATE.get("kirim_prog", 0), "kirim_ket": BG_STATE.get("kirim_ket", ""), "kirim_ok": BG_STATE.get("kirim_ok", True), "tokens": tk_badges, "items": items_l}
        return {"ok": True, "aktif": bool(BG_STATE.get("aktif", False)), "jml_token": len(tkns), "jml_ch": ch_aktif_cnt, "log_data": log_data, "logs": BG_STATE.get("last_info", ""), "gagal": "\n".join(gagal_list[-40:]) if gagal_list else "Tidak ada catatan gagal saat ini.", "waktu_jeda": int(cfg.get("waktu_jeda", 30) or 30), "jeda_channel_global": int(cfg.get("jeda_channel_global", 30) or 30), "dev_id": cfg.get("device_id", ""), "tema_app": cfg.get("tema_app", "default"), "tema_bg_url": cfg.get("tema_bg_url", ""), "tema_video_url": cfg.get("tema_video_url", ""), "tema_bgm_url": cfg.get("tema_bgm_url", "")}
    if path == "/api/set_jeda_global":
        wj = max(1, int(data.get("waktu_jeda", 30) or 30))
        rd = globals()["_ambil_dir_kerja"]()
        updated = 0
        for d_cfg in {rd, os.getcwd(), os.path.join(rd, "petong_data"), os.path.join(os.getcwd(), "petong_data")}:
            cp_g = os.path.join(d_cfg, "config.json")
            if os.path.isdir(d_cfg):
                cfg_g = json.load(open(cp_g, encoding="utf-8")) if os.path.exists(cp_g) else {}
                cfg_g["jeda_channel_global"] = wj
                if isinstance(cfg_g.get("channels"), dict):
                    for _k_ch, _v_ch in cfg_g["channels"].items():
                        if isinstance(_v_ch, dict):
                            _v_ch["jeda"] = wj
                tmp_g = cp_g + ".tmp"
                with open(tmp_g, "w", encoding="utf-8") as fg:
                    json.dump(cfg_g, fg, indent=2)
                    fg.flush()
                    os.fsync(fg.fileno())
                os.replace(tmp_g, cp_g)
                updated += 1
        return {"ok": True, "jeda_channel_global": wj, "msg": f"⏱️ Jeda seluruh channel berhasil diatur ke {wj} detik (jeda antar-pesan tetap aman)."}
    if path == "/api/daftar_pemetaan":
        rd = globals()["_ambil_dir_kerja"]()
        cp = os.path.join(rd, "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        chs = cfg.get("channels", {})
        file_to_cfg = {}
        for k, v in chs.items():
            if isinstance(v, dict) and v.get("file"):
                file_to_cfg[v["file"].replace("\\", "/")] = (k, v)
        items = []
        seen_files = set()
        for srv_dir in ("01_The_Lost_Nemo", "02_iHemo"):
            sp = os.path.join(rd, srv_dir)
            if not os.path.isdir(sp):
                continue
            for root_d, _, fnames in os.walk(sp):
                for fn in sorted(fnames):
                    if not fn.endswith(".txt"):
                        continue
                    rel = os.path.relpath(os.path.join(root_d, fn), rd).replace("\\", "/")
                    seen_files.add(rel)
                    if rel in file_to_cfg:
                        k, v = file_to_cfg[rel]
                        items.append({"key": k, "cid": k.partition(":")[0], "file": rel, "jeda": v.get("jeda", 0), "token_ke": v.get("token_ke", 1)})
                    else:
                        items.append({"key": "FILE:" + rel, "cid": "", "file": rel, "jeda": 0, "token_ke": 1})
        for rel, (k, v) in sorted(file_to_cfg.items()):
            if rel not in seen_files:
                items.append({"key": k, "cid": k.partition(":")[0], "file": rel, "jeda": v.get("jeda", 0), "token_ke": v.get("token_ke", 1)})
        items.sort(key=lambda x: x.get("file", ""))
        return {"ok": True, "items": items, "srv_off": cfg.get("server_off", [])}

    elif path == "/api/petakan_terpilih":
        keys = data.get("keys", [])
        tks = [int(x.strip()) for x in str(data.get("token_ke", "1")).split(",") if x.strip().isdigit()] or [1]
        val = tks if len(tks) > 1 else tks[0]
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg.setdefault("channels", {})
        err_b = _cek_bentrok_sniper(cfg, tks)
        if err_b: return {"ok": False, "msg": err_b}
        jml_ok = 0
        for k in keys:
            if k in cfg["channels"]:
                cfg["channels"][k]["token_ke"] = val
                jml_ok += 1
            elif str(k).startswith("FILE:"):
                rel = str(k)[5:]
                cfg["channels"][k] = {"file": rel, "jeda": 0, "token_ke": val}
                jml_ok += 1
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"🔑 Token #{data.get('token_ke')} dipetakan ke {jml_ok} channel terpilih!"}

    elif path == "/api/hapus_cid_file":
        rel = data.get("file", "")
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        hapus = [k for k, v in cfg.get("channels", {}).items() if v.get("file") == rel]
        for k in hapus: del cfg["channels"][k]
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"🗑️ Channel ID untuk file tersebut dihapus!"}

    elif path == "/api/toggle_srv_permanen":
        st_s = _baca_status_saklar()
        b_low = (body_str or "").lower()
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        if "nemo" in b_low or "01_" in b_low:
            st_s["nemo_aktif"] = not st_s.get("nemo_aktif", True)
            _simpan_status_saklar(st_s)
            cfg["server_aktif_nemo"] = st_s["nemo_aktif"]
            json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
            kondisi = "ON" if st_s["nemo_aktif"] else "OFF"
            return {"ok": True, "aktif": st_s["nemo_aktif"], "nemo_aktif": st_s["nemo_aktif"], "ihemo_aktif": st_s.get("ihemo_aktif", True), "msg": f"Saklar Nemo diubah ke {kondisi}"}
        elif "ihemo" in b_low or "02_" in b_low:
            st_s["ihemo_aktif"] = not st_s.get("ihemo_aktif", True)
            _simpan_status_saklar(st_s)
            cfg["server_aktif_ihemo"] = st_s["ihemo_aktif"]
            json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
            kondisi = "ON" if st_s["ihemo_aktif"] else "OFF"
            return {"ok": True, "aktif": st_s["ihemo_aktif"], "nemo_aktif": st_s.get("nemo_aktif", True), "ihemo_aktif": st_s["ihemo_aktif"], "msg": f"Saklar iHemo diubah ke {kondisi}"}
        return {"ok": False, "msg": f"Server tidak dikenali: {body_str}"}

    elif path == "/api/simpan_variasi_full":
        cfg = json.load(open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(globals()["_ambil_dir_kerja"](), "config.json")) else {}
        if data.get("reset"):
            cfg.pop("format_variasi", None)
            json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
            return {"ok": True, "msg": "🔄 Format Variasi dikembalikan ke bawaan default!"}
        cfg["format_variasi"] = {
            "head_world": data.get("head_world", "⚡ **{TAG} {PROMO} AT {WORLD} !!** ⚡"),
            "foot_world": data.get("foot_world", "🚪 **{LOC} {WORLD}**"),
            "head_dm": data.get("head_dm", "⚡ **{TAG} {PROMO} !!** ⚡"),
            "foot_dm": data.get("foot_dm", "📩 **{DM} @{USER}**"),
            "tag_sell": data.get("tag_sell", "WTS|SELL|JUAL"),
            "promo_sell": data.get("promo_sell", "FAST|CHEAP|MURAH"),
            "loc_sell": data.get("loc_sell", "SELL AT|WTS IN|VEND AT"),
            "dm_list": data.get("dm_list", "PM|DM|MSG"),
        }
        json.dump(cfg, open(os.path.join(globals()["_ambil_dir_kerja"](), "config.json"), "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "✨ Semua 8 template Format Variasi tersimpan!"}

    


    elif path == "/api/simpan_hb":
        d = json.loads(body_str) if body_str else {}
        cfg_p = os.path.join(base_dir if 'base_dir' in globals() else globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cfg_p)) if os.path.exists(cfg_p) else {}
        cfg["human_break"] = d
        json.dump(cfg, open(cfg_p, "w"), indent=2)
        return {"ok": True, "msg": "Pengaturan Human Break disimpan"}

    elif path == "/api/simpan_variasi":
        d = json.loads(body_str) if body_str else {}
        cfg_p = os.path.join(base_dir if 'base_dir' in globals() else globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cfg_p)) if os.path.exists(cfg_p) else {}
        cfg["variasi"] = d.get("variasi", d)
        json.dump(cfg, open(cfg_p, "w"), indent=2)
        return {"ok": True, "msg": "Variasi pesan disimpan"}

    elif path == "/api/toggle_sniper":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        st_baru = not bool(cfg.get("sniper_aktif", False))
        cfg["sniper_aktif"] = st_baru
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        st_s = _baca_status_saklar()
        st_s["sniper_aktif"] = st_baru
        _simpan_status_saklar(st_s)
        return {"ok": True, "aktif": st_baru, "msg": "🟢 Radar Sniper: ON" if st_baru else "🔴 Radar Sniper: OFF"}

        return {"ok": True, "aktif": status_baru, "msg": f"Radar Sniper {'ON' if status_baru else 'OFF'}"}

    elif path == "/api/vend_cari":
        d = json.loads(body_str) if body_str else {}
        kata = d.get("query", d.get("item", "")).strip()
        return {"ok": True, "hasil": [], "msg": f"Pencarian vend '{kata}' diproses"}

    elif path == "/api/watchlist_clear":
        cfg_p = os.path.join(base_dir if 'base_dir' in globals() else globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cfg_p)) if os.path.exists(cfg_p) else {}
        cfg["watchlist"] = []
        json.dump(cfg, open(cfg_p, "w"), indent=2)
        return {"ok": True, "msg": "Watchlist Sniper dibersihkan"}

    elif path == "/api/impor_chid_lama":
        import urllib.request, builtins, io, contextlib
        d = json.loads(body_str) if body_str else {}
        mentah = (d.get("kode") or d.get("url") or d.get("voucher") or "").strip()
        pilihan_srv = str(d.get("server_pilihan") or "").strip()
        if not mentah:
            return {"ok": False, "msg": "Tempel perintah curl atau link Gist Voucher CHID dulu!"}
        m_url = re.search(r'https?://gist\.githubusercontent\.com/[^\s"\x27]+', mentah)
        if not m_url:
            return {"ok": False, "msg": "Link Gist tidak ditemukan dalam teks voucher!"}
        url_gist = m_url.group(0)
        try:
            req = urllib.request.Request(url_gist, headers={"User-Agent": "Mozilla/5.0"})
            isi_py = urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=15).read().decode("utf-8", errors="ignore")
            if not pilihan_srv and ("nemo" in isi_py.lower() and "ihemo" in isi_py.lower()):
                return {"ok": True, "butuh_pilihan": True, "msg": "Pilih Server Target"}
            rd_asli = globals()["_ambil_dir_kerja"]() if os.path.isdir(globals()["_ambil_dir_kerja"]()) else os.path.dirname(os.path.abspath(__file__))
            sbx = os.path.join(tempfile.gettempdir(), "vcr_sandbox")
            shutil.rmtree(sbx, ignore_errors=True)
            os.makedirs(sbx, exist_ok=True)
            src_pesan = os.path.join(rd_asli, "pesan") if os.path.isdir(os.path.join(rd_asli, "pesan")) else rd_asli
            for it in os.listdir(src_pesan):
                if it.startswith(("01_", "02_")):
                    sp, dp = os.path.join(src_pesan, it), os.path.join(sbx, it)
                    if os.path.isdir(sp): shutil.copytree(sp, dp, dirs_exist_ok=True)
            for it in ("tokens.txt", "token.txt", "config.json"):
                sp, dp = os.path.join(rd_asli, it), os.path.join(sbx, it)
                if os.path.isfile(sp): shutil.copy2(sp, dp)
            if False:
                if True:
                    if os.path.isdir(sp): shutil.copytree(sp, dp, dirs_exist_ok=True)
                    else: shutil.copy2(sp, dp)
            cwd_lama = os.getcwd()
            os.chdir(sbx)
            out_buf = io.StringIO()
            old_input = builtins.input
            antrean_in = iter(["1", "2"]) if pilihan_srv == "3" else iter([pilihan_srv])
            builtins.input = lambda prompt="": next(antrean_in, "3") if pilihan_srv else "1"
            try:
                old_argv = list(sys.argv); sys.argv[0] = os.path.join(tempfile.gettempdir(), "ot_chid_aman.py"); old_osexit = os._exit
                os._exit = lambda code=0: (_ for _ in ()).throw(SystemExit(code))
                try:
                    with contextlib.redirect_stdout(out_buf):
                        _vcr_ns = {"__name__": "__main__", "__file__": sys.argv[0], "garis_atas": garis_atas, "garis_tengah": garis_tengah, "garis_bawah": garis_bawah, "cetak_baris": cetak_baris}; exec(isi_py, _vcr_ns, _vcr_ns)
                except SystemExit:
                    pass
                finally:
                    os._exit = old_osexit; sys.argv[:] = old_argv
            finally:
                builtins.input = old_input
                os.chdir(cwd_lama)
            sbx_cfg = os.path.join(sbx, "config.json")
            if os.path.isfile(sbx_cfg) and os.path.getsize(sbx_cfg) > 10:
                dst_cfg = os.path.join(rd_asli, "config.json")
                tmp_cfg = dst_cfg + ".tmp"
                shutil.copy2(sbx_cfg, tmp_cfg)
                os.replace(tmp_cfg, dst_cfg)
            dst_pesan_root = os.path.join(rd_asli, "pesan") if os.path.isdir(os.path.join(rd_asli, "pesan")) else rd_asli
            for it in os.listdir(sbx):
                if it.startswith(("01_", "02_")) and os.path.isdir(os.path.join(sbx, it)):
                    shutil.copytree(os.path.join(sbx, it), os.path.join(dst_pesan_root, it), dirs_exist_ok=True)
            teks_out = re.sub(r'\x1b\[[0-9;]*m', '', out_buf.getvalue()).strip()
            ringkas = "\n".join([x.strip() for x in teks_out.splitlines() if x.strip()][-4:])
            return {"ok": True, "msg": ringkas or "Voucher CHID berhasil diterapkan!"}
        except Exception as e:
            return {"ok": False, "msg": f"Gagal memproses voucher: {e}"}

            return {"ok": True, "msg": f"🎟️ {hasil}"}
        except Exception as e:
            return {"ok": False, "msg": f"Info CHID: {e}"}
    elif path == "/api/info_tokens":
        rd = globals()["_ambil_dir_kerja"](); tp = os.path.join(rd, "tokens.txt")
        tkns = [x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tp) else []
        items = []
        for i, t in enumerate(tkns, 1):
            ok_t, usr = _cek_user_me_aman(t)
            mask = (t[:8] + "..." + t[-4:]) if len(t) > 14 else t
            items.append({"no": f"{i:02d}", "mask": mask, "aktif": ok_t, "ket": f"AKTIF (@{usr})" if ok_t and not usr.startswith("HTTP") and usr != "Error" else usr})
        return {"ok": True, "items": items}
    elif path == "/api/hapus_token_ke":
        rd = globals()["_ambil_dir_kerja"](); tp = os.path.join(rd, "tokens.txt")
        idx = int(data.get("idx", 0)) - 1
        tkns = [x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tp) else []
        if 0 <= idx < len(tkns):
            tkns.pop(idx)
            open(tp, "w", encoding="utf-8").write(chr(10).join(tkns) + (chr(10) if tkns else ""))
            return {"ok": True, "msg": f"🗑️ Token #{idx+1:02d} berhasil dihapus!"}
        return {"ok": False, "msg": "Nomor token tidak valid."}
    elif path == "/api/simpan_token":
        _ambil_dir_kerja = globals().get('_ambil_dir_kerja') or (lambda: os.getcwd())
        from bg_state import BG_STATE
        rd = globals()["_ambil_dir_kerja"](); os.makedirs(rd, exist_ok=True)
        tkns = [x.strip() for x in str(data.get("tokens", "")).splitlines() if x.strip()]
        isi_t = chr(10).join(tkns) + (chr(10) if tkns else "")
        open(os.path.join(rd, "tokens.txt"), "w", encoding="utf-8").write(isi_t)
        if os.path.exists(os.path.join(rd, "token.txt")):
            open(os.path.join(rd, "token.txt"), "w", encoding="utf-8").write(isi_t)
        BG_STATE["stats_token"] = {}
        return {"ok": True, "msg": f"💾 {len(tkns)} Token disimpan & status di-reset!"}

    elif path == "/api/cek_token":
        rd_c = globals()["_ambil_dir_kerja"](); tp = os.path.join(rd_c, "tokens.txt")
        tkns = [x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tp) else []
        if not tkns: return {"ok": False, "msg": "Belum ada token."}
        aktif_n, mati_n = 0, 0
        for t in tkns:
            ok_t, _ = _cek_user_me_aman(t)
            if ok_t: aktif_n += 1
            else: mati_n += 1
        return {"ok": True, "msg": f"🩺 Aktif: {aktif_n} | ❌ Mati (401): {mati_n} (Aman tanpa ping berisiko)"}

    elif path == "/api/default_aman":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg.update({
            "waktu_jeda": 45,
            "smart_clean": True,
            "auto_variasi_pesan": True,
            "auto_jitter": True,
            "human_break_aktif": True,
            "human_break_min_pesan": 8,
            "human_break_max_pesan": 12,
            "human_break_min_detik": 180,
            "human_break_max_detik": 300,
            "hapus_pesan_lama": False,
            "auto_fix_format": True,
            "auto_wake_bridge": True,
            "alarm_suara_getar": True,
            "autofix_max_baris": 9,
            "autofix_pemisah": "|",
            "autofix_max_retry": 1
        })
        for v_c in cfg.get("channels", {}).values():
            if isinstance(v_c, dict):
                f_rel = str(v_c.get("file", ""))
                if f_rel.startswith("01_") or "nemo" in f_rel.lower():
                    v_c["jeda"] = 4500
                else:
                    v_c["jeda"] = 0
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "🛡️ Default Prioritas Keamanan Akun diterapkan! (Delay 45d, Jeda Nemo +75m / Total ~90m, iHemo Auto 2j, Human Break 8-12 pesan)"}
    elif path == "/api/simpan_guard":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg["waktu_jeda"] = max(1, int(data.get("waktu_jeda", 30)))
        for k in ("smart_clean", "auto_variasi_pesan", "auto_jitter", "human_break_aktif", "hapus_pesan_lama", "auto_fix_format", "auto_wake_bridge", "alarm_suara_getar"):
            if k in data: cfg[k] = bool(data[k])
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "💾 Guard tersimpan!"}
    elif path == "/api/salin_antar_server":
        rd = globals()["_ambil_dir_kerja"](); cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            app_dir = os.path.dirname(os.path.abspath(__file__))
            for _p_sp in (app_dir, rd):
                if _p_sp and _p_sp not in sys.path: sys.path.insert(0, _p_sp)
            from ui_pesan import salin_pesan_antar_server
            jml = salin_pesan_antar_server(arah=int(data.get("arah", 1)), timpa=bool(data.get("timpa", False)))
            return {"ok": True, "msg": f"✅ Berhasil menyalin {jml} file!"}
        except Exception as e: return {"ok": False, "msg": f"Gagal: {e}"}
        finally: os.chdir(cwd)
    elif path == "/api/hapus_chid_duplikat":
        rd = globals()["_ambil_dir_kerja"]() if os.path.isdir(globals()["_ambil_dir_kerja"]()) else os.path.dirname(os.path.abspath(__file__))
        cp = os.path.join(rd, "config.json")
        if not os.path.exists(cp):
            return {"ok": False, "msg": "File config.json tidak ditemukan!"}
        cfg = json.load(open(cp, encoding="utf-8"))
        channels = cfg.get("channels", {})
        seen_files = set()
        dup_count = 0
        orphan_count = 0
        for cid in sorted(list(channels.keys())):
            info = channels[cid]
            rel_f = info.get("file", "") if isinstance(info, dict) else str(info)
            full_fp = (os.path.join(rd, "pesan", rel_f) if os.path.isfile(os.path.join(rd, "pesan", rel_f)) else os.path.join(rd, rel_f)) if rel_f else ""
            if not rel_f or not os.path.exists(full_fp):
                del channels[cid]
                orphan_count += 1
            elif rel_f in seen_files:
                del channels[cid]
                dup_count += 1
            else:
                seen_files.add(rel_f)
        cfg["channels"] = channels
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        parts = []
        if dup_count > 0: parts.append(f"{dup_count} Channel ID ganda dihapus")
        if orphan_count > 0: parts.append(f"{orphan_count} Channel ID file hilang dibersihkan")
        return {"ok": True, "msg": "🧹 " + " & ".join(parts) + "!" if parts else f"✅ Semua {len(channels)} Channel ID sudah bersih & tidak ada yang ganda!"}
    elif path in ("/api/bersih_duplikat", "/api/bersihkan_duplikat"):
        import sys as _sys_bd
        _m_bd = _sys_bd.modules.get("__main__") or _sys_bd.modules.get("main")
        rd = _m_bd._get_rd() if (_m_bd and hasattr(_m_bd, "_get_rd")) else globals()["_ambil_dir_kerja"](); d = 0
        scan_dirs = [os.path.join(rd, "pesan"), rd]
        seen_fp = set()
        for _extra_d in (os.path.join(rd, "pesan_template"), os.path.join(rd, "pesan", "pesan_template")):
            if os.path.isdir(_extra_d):
                for _rx, _, _fx in os.walk(_extra_d):
                    d += sum(1 for _f in _fx if _f.endswith(".txt"))
                shutil.rmtree(_extra_d, ignore_errors=True)
        _pd_chk = os.path.join(rd, "pesan")
        if os.path.isdir(_pd_chk):
            _ada_em = any("・" in x for x in os.listdir(_pd_chk) if os.path.isdir(os.path.join(_pd_chk, x)))
            if _ada_em:
                for _it_old in list(os.listdir(_pd_chk)):
                    _fp_old = os.path.join(_pd_chk, _it_old)
                    if os.path.isdir(_fp_old) and _it_old.startswith(("01_", "02_")) and "・" not in _it_old:
                        for _rx, _, _fx in os.walk(_fp_old):
                            d += sum(1 for _f in _fx if _f.endswith(".txt"))
                        shutil.rmtree(_fp_old, ignore_errors=True)
            _sn_map = {}
            for _rx, _, _fx in os.walk(_pd_chk, topdown=False):
                for _fn in sorted(_fx):
                    if _fn.endswith(".txt"):
                        _fp_f = os.path.join(_rx, _fn)
                        _rel_f = os.path.relpath(_fp_f, _pd_chk).replace(chr(92), "/")
                        _nk = "/".join(re.sub(r"[^a-z0-9]", "", seg.lower()) for seg in _rel_f.split("/"))
                        _tx = open(_fp_f, "r", encoding="utf-8", errors="ignore").read().strip()
                        _hc = ("CHANNEL_ID=" in _tx or "CID=" in _tx or "CHID:" in _tx)
                        if _nk in _sn_map:
                            _pfp, _phc = _sn_map[_nk]
                            if (_hc and not _phc) or (_hc == _phc and "・" in _fp_f and "・" not in _pfp):
                                os.remove(_pfp); d += 1; _sn_map[_nk] = (_fp_f, _hc)
                            else:
                                os.remove(_fp_f); d += 1
                        else:
                            _sn_map[_nk] = (_fp_f, _hc)
                if _rx != _pd_chk and os.path.isdir(_rx) and not os.listdir(_rx):
                    try: os.rmdir(_rx)
                    except Exception: pass
            for _it_p in os.listdir(_pd_chk):
                _fp_p = os.path.join(_pd_chk, _it_p)
                if os.path.isdir(_fp_p) and not _it_p.startswith(("01_", "02_")):
                    for _rx, _, _fx in os.walk(_fp_p):
                        d += sum(1 for _f in _fx if _f.endswith(".txt"))
                    shutil.rmtree(_fp_p, ignore_errors=True)
        for sd in scan_dirs:
            if not os.path.isdir(sd): continue
            for r, dirs, fs in os.walk(sd):
                dirs[:] = [x for x in dirs if not x.startswith(("ota_updates", "vcr_sandbox", ".git", "__pycache__"))]
                for fn in fs:
                    if re.search(r'_tk\d+\.txt$', fn, re.I):
                        fp_del = os.path.abspath(os.path.join(r, fn))
                        if fp_del not in seen_fp and os.path.isfile(fp_del):
                            os.remove(fp_del); seen_fp.add(fp_del); d += 1
        return {"ok": True, "msg": f"🧹 {d} file duplikat dibersihkan!"}
    elif path == "/api/simpan_catcher_full":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg.update({"catcher_aktif": bool(data.get("catcher_aktif")), "catcher_webhook": str(data.get("webhook", "")).strip(), "catcher_interval": max(5, int(data.get("interval", 15))), "catcher_token_filter": str(data.get("token_filter", "")).strip(), "auto_reply_aktif": bool(data.get("ar_aktif")), "auto_reply_dm": str(data.get("ar_teks", "")).strip(), "auto_reply_keywords": str(data.get("ar_kw", "")).strip(), "auto_reply_cooldown": max(1, int(data.get("ar_cd", 5))), "remote_dm_aktif": bool(data.get("rc_aktif")), "remote_owner_id": str(data.get("rc_owner", "")).strip()})
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "📡 Pengaturan Catcher & DM tersimpan!"}
    elif path == "/api/tes_webhook_catcher":
        import ssl, urllib.request
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        wh = (str(data.get("webhook", "")).strip() or cfg.get("catcher_webhook", "")).strip()
        if not wh.startswith("http"): return {"ok": False, "msg": "❌ URL Webhook kosong!"}
        try:
            req = urllib.request.Request(wh, data=json.dumps({"content": "✅ Tes Notifikasi Petong DC Berhasil!"}).encode(), headers={"Content-Type": "application/json", "User-Agent": "Petong"})
            urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=10)
            return {"ok": True, "msg": "🧪 Tes terkirim ke Webhook!"}
        except Exception as e: return {"ok": False, "msg": f"Gagal: {e}"}
    elif path == "/api/radar_log":
        rp = os.path.join(globals()["_ambil_dir_kerja"](), "sniper_radar.log")
        return {"ok": True, "log": open(rp, encoding="utf-8", errors="ignore").read()[-2500:] if os.path.exists(rp) else "[RADAR] Belum ada log pantauan."}
    elif path == "/api/simpan_pesan":
        rd = globals()["_ambil_dir_kerja"]()
        rel = str(data.get("file", "")).strip()
        fp = os.path.join(rd, "pesan", rel) if os.path.isfile(os.path.join(rd, "pesan", rel)) else os.path.join(rd, rel)
        if not rel or not os.path.exists(fp): return {"ok": False, "msg": "File tidak ditemukan!"}
        cid = str(data.get("cid", "")).strip()
        jeda = max(0, int(data.get("jeda", 0) or 0))
        tk_raw = str(data.get("token_ke", "1")).strip()
        tks = [int(x.strip()) for x in tk_raw.split(",") if x.strip().isdigit()] or [1]
        tk_val = tks if len(tks) > 1 else tks[0]
        isi = str(data.get("isi", "")).strip()
        open(fp, "w", encoding="utf-8").write(isi + (chr(10) if isi else ""))
        cp = os.path.join(rd, "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        err_b = _cek_bentrok_sniper(cfg, tks)
        if err_b: return {"ok": False, "msg": err_b}
        ch = cfg.setdefault("channels", {})
        for k_old in [k for k, v in ch.items() if isinstance(v, dict) and v.get("file") == rel]: del ch[k_old]
        if cid:
            ch[f"{cid}:{rel}"] = {"file": rel, "jeda": jeda, "token_ke": tk_val}
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        return {"ok": True, "msg": "💾 Pesan & Channel ID tersimpan!"}

    elif path == "/api/simpan_variasi":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        fv = cfg.setdefault("format_variasi", {})
        for k in ("tag_sell", "loc_sell", "emo_head", "emo_foot"):
            if k in data: fv[k] = str(data[k])
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "🎨 Variasi tersimpan!"}

    elif path == "/api/salin_server":
        rd = globals()["_ambil_dir_kerja"](); cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            app_dir = os.path.dirname(os.path.abspath(__file__))
            for _p_sp in (app_dir, rd):
                if _p_sp and _p_sp not in sys.path: sys.path.insert(0, _p_sp)
            from ui_pesan import salin_pesan_antar_server
            jml = salin_pesan_antar_server(arah=int(data.get("arah", 1)), timpa=bool(data.get("timpa", False)))
            return {"ok": True, "msg": f"✅ Berhasil menyalin {jml} file!"}
        except Exception as e: return {"ok": False, "msg": f"Gagal: {e}"}
        finally: os.chdir(cwd)

    elif path == "/api/bersihkan_duplikat":
        rd = globals()["_ambil_dir_kerja"](); d = 0
        scan_d = os.path.join(rd, "pesan") if os.path.isdir(os.path.join(rd, "pesan")) else rd
        for r, _, fs in os.walk(scan_d):
            if os.path.relpath(r, scan_d).startswith(("01_", "02_")):
                for fn in fs:
                    if re.search(r'_tk\d+\.txt$', fn, re.I):
                        os.remove(os.path.join(r, fn)); d += 1
        return {"ok": True, "msg": f"🧹 {d} file duplikat dibersihkan!"}

    elif path == "/api/toggle_autopost":
        try:
            import sys
            app_dir = os.path.dirname(os.path.abspath(__file__))
            if app_dir not in sys.path: sys.path.insert(0, app_dir)
            from bg_state import BG_STATE
            import engine_autopost
            rd = globals()["_ambil_dir_kerja"](); cp = os.path.join(rd, "config.json")
            cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
            st_baru = not bool(BG_STATE.get("aktif", False))
            cfg["autopost_aktif"] = st_baru
            cfg["filter_server"] = str(data.get("server", "")).strip()
            cfg["filter_token"] = str(data.get("tokens_filter", "")).strip()
            json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
            rd_a = globals()["_ambil_dir_kerja"]()
            srv_f = str(data.get("server", "")).strip()
            tk_f = str(data.get("tokens_filter", "")).strip()
            BG_STATE["filter_server_autopost"] = [srv_f] if srv_f else None
            BG_STATE["filter_token_autopost"] = [int(x.strip()) for x in tk_f.split(",") if x.strip().isdigit()] if tk_f else None
            if st_baru:
                os.chdir(rd_a)
                _reset_semua_token_mati_memori()
                BG_STATE["last_error"] = ""
                engine_autopost.mulai_background_autopost()
                import time as _t_wait
                _t_wait.sleep(0.35)
                if not BG_STATE.get("aktif", False):
                    err_m = BG_STATE.get("last_error") or "Tidak ada channel siap kirim (pastikan Token, Channel ID, dan Pesan sudah diisi)."
                    cfg["autopost_aktif"] = False
                    json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
                    return {"ok": False, "aktif": False, "msg": f"⚠️ Gagal mulai: {err_m}"}
            else:
                BG_STATE["stop_event"].set()
                BG_STATE["aktif"] = False
        except Exception as e:
            return {"ok": False, "msg": f"Gagal engine: {e}"}
        return {"ok": True, "aktif": st_baru, "msg": "▶ Auto-Post DIAKTIFKAN!" if st_baru else "⏹ Auto-Post DIHENTIKAN!"}

    elif path == "/api/reset_jadwal":
        _reset_semua_token_mati_memori()
        _ambil_dir_kerja = globals().get('_ambil_dir_kerja') or (lambda: os.getcwd())
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        if os.path.exists(cp):
            c_r = json.load(open(cp, encoding="utf-8"))
            for v_c in c_r.get("channels", {}).values():
                if isinstance(v_c, dict): v_c["waktu_berikutnya"] = 0; v_c["waktu_limit_dc"] = 0
            json.dump(c_r, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "⏱️ Jadwal posting berhasil di-reset (siap kirim langsung)!"}

    elif path == "/api/toggle_sniper":
        st_s = _baca_status_saklar()
        st_s["sniper_aktif"] = not bool(st_s.get("sniper_aktif", False))
        _simpan_status_saklar(st_s)
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg["sniper_aktif"] = st_s["sniper_aktif"]
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "aktif": st_s["sniper_aktif"], "msg": "🎯 Vend Sniper Radar ON!" if st_s["sniper_aktif"] else "⏹ Vend Sniper Radar OFF!"}

    elif path == "/api/watchlist_get":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        return {"ok": True, "watchlist": cfg.get("sniper_watchlist", []), "blacklist": cfg.get("sniper_blacklist", [])}

    elif path == "/api/watchlist_add":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        item = str(data.get("item", "")).strip()
        harga = int(data.get("harga", 0) or 0)
        if not item: return {"ok": False, "msg": "Nama item kosong!"}
        wl = cfg.setdefault("sniper_watchlist", [])
        wl.append({"item": item, "max_wl": harga})
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"➕ {item} (Max {harga} WL) ditambahkan ke Watchlist!"}

    elif path == "/api/blacklist_add":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        kata = str(data.get("kata", "")).strip()
        if not kata: return {"ok": False, "msg": "Kata/World kosong!"}
        bl = cfg.setdefault("sniper_blacklist", [])
        if kata not in bl: bl.append(kata)
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": f"🚫 '{kata}' ditambahkan ke Blacklist!"}

    elif path == "/api/watchlist_clear":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg["sniper_watchlist"] = []; cfg["sniper_blacklist"] = []
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "🗑️ Watchlist & Blacklist dikosongkan!"}

    elif path == "/api/vend_cari":
        rd = globals()["_ambil_dir_kerja"](); item = str(data.get("item", "")).strip()
        if not item: return {"ok": False, "msg": "Masukkan nama item dulu!"}
        cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            if rd not in sys.path: sys.path.insert(0, rd)
            import sniper_radar
            if hasattr(sniper_radar, "cari_vend_cepat"):
                res_v = sniper_radar.cari_vend_cepat(item)
                return {"ok": True, "hasil": str(res_v)}
            return {"ok": True, "hasil": f"🔍 Pencarian '{item}' selesai. Cek log radar."}
        except Exception as e: return {"ok": True, "hasil": f"Info Vend Finder: {e}"}
        finally: os.chdir(cwd)

    elif path == "/api/catcher":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg["catcher_aktif"] = not bool(cfg.get("catcher_aktif", False))
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "📡 DM Catcher AKTIF!" if cfg["catcher_aktif"] else "⏹ DM Catcher NONAKTIF!"}

    elif path == "/api/backup_buat":
        import zipfile
        from datetime import datetime, timezone, timedelta
        rd = globals()["_ambil_dir_kerja"]()
        dl_dir = "/sdcard/Download/PetongDC_Backup" if os.path.isdir("/sdcard/Download") else rd
        os.makedirs(dl_dir, exist_ok=True)
        ts_str = datetime.now(timezone(timedelta(hours=7))).strftime("%Y%m%d_%H%M%S")
        nama_zip = f"Backup_PetongDC_{ts_str}.zip"
        zp = os.path.join(dl_dir, nama_zip)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
            for r, _, fs in os.walk(rd):
                if ".vcr_sandbox" in r: continue
                for fn in fs:
                    if fn.endswith((".json", ".txt")) and not fn.endswith(".zip"):
                        fp = os.path.join(r, fn)
                        zf.write(fp, os.path.relpath(fp, rd))
        zips_lama = sorted([os.path.join(dl_dir, f) for f in os.listdir(dl_dir) if f.startswith("Backup_PetongDC_") and f.endswith(".zip")], key=os.path.getmtime, reverse=True)
        for z_old in zips_lama[2:]:
            try: os.remove(z_old)
            except Exception: pass
        return {"ok": True, "msg": f"💾 Backup berhasil disimpan (Maks 2 file terbaru disimpan, file terlama otomatis dihapus):\n\n📂 Download/PetongDC_Backup/\n📄 {nama_zip}"}

    elif path == "/api/browse_zip":
        cur_dir = str(data.get("dir") or "/sdcard").strip()
        if not os.path.isdir(cur_dir):
            cur_dir = "/sdcard" if os.path.isdir("/sdcard") else os.path.expanduser("~")
        dirs, zips = [], []
        try:
            for fn in sorted(os.listdir(cur_dir)):
                if fn.startswith("."): continue
                fp = os.path.join(cur_dir, fn)
                if os.path.isdir(fp):
                    dirs.append({"nama": fn, "path": fp})
                elif os.path.isfile(fp) and fn.lower().endswith(".zip"):
                    sz = os.path.getsize(fp)
                    zips.append({"nama": fn, "path": fp, "size": f"{sz//1024} KB" if sz>=1024 else f"{sz} B"})
        except Exception:
            pass
        parent_dir = os.path.dirname(cur_dir) if cur_dir not in ("/", "/sdcard", "/storage/emulated/0") else ""
        return {"ok": True, "dir": cur_dir, "parent": parent_dir, "dirs": dirs, "zips": zips}

    elif path == "/api/backup_terbaru":
        import base64
        rd = globals()["_ambil_dir_kerja"]()
        for d in ["/sdcard/Download/PetongDC_Backup", "/sdcard/Download", rd]:
            if not os.path.isdir(d): continue
            zips = sorted([os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(".zip") and "backup" in f.lower()], key=os.path.getmtime, reverse=True)
            if zips and os.path.isfile(zips[0]):
                zp = zips[0]
                return {"ok": True, "nama": os.path.basename(zp), "size_kb": max(1, os.path.getsize(zp)//1024), "zip_b64": base64.b64encode(open(zp, "rb").read()).decode("ascii")}
        return {"ok": False, "msg": "Belum ada file backup .zip di Termux."}

    elif path == "/api/tarik_termux_lokal":
        import base64, urllib.request, tempfile, zipfile
        rd = globals()["_ambil_dir_kerja"]()
        try:
            req = urllib.request.Request("http://127.0.0.1:18998", data=b"{}", headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as r:
                d_res = json.loads(r.read().decode("utf-8"))
            if not d_res.get("ok") or not d_res.get("zip_b64"):
                return {"ok": False, "msg": d_res.get("msg", "Backup Termux tidak ditemukan.")}
            tmp_d = tempfile.mkdtemp(prefix="tmx_rst_")
            zp = os.path.join(tmp_d, d_res.get("nama", "backup_termux.zip"))
            with open(zp, "wb") as fz:
                fz.write(base64.b64decode(d_res["zip_b64"]))
            return proses_api_ekstra_v2("/api/backup_restore", json.dumps({"path": zp}))
        except Exception as e:
            return {"ok": False, "msg": f"Gagal terhubung ke Termux (18998): {e}"}

    elif path == "/api/backup_list":
        rd = globals()["_ambil_dir_kerja"]()
        daftar, seen = [], set()
        for d in ["/sdcard/Download/PetongDC_Backup", "/sdcard/Download", rd]:
            if not os.path.isdir(d): continue
            try:
                for fn in sorted(os.listdir(d), reverse=True):
                    if not fn.lower().endswith(".zip"): continue
                    if not any(k in fn.lower() for k in ("backup_petongdc", "petongdc_backup", "backup")): continue
                    fp = os.path.join(d, fn)
                    if fp in seen or not os.path.isfile(fp): continue
                    seen.add(fp); sz = os.path.getsize(fp)
                    daftar.append({"nama": fn, "path": fp, "size": f"{sz//1024} KB" if sz>=1024 else f"{sz} B"})
            except Exception: pass
        return {"ok": True, "files": daftar}

    elif path == "/api/backup_restore":
        import zipfile, tempfile, base64
        rd = globals()["_ambil_dir_kerja"]()
        zp = str(data.get("path") or "").strip()
        b64_zip = str(data.get("zip_b64") or "").strip()
        nama_up = str(data.get("nama") or "backup_pilihan.zip").strip()
        tmp = tempfile.mkdtemp(prefix="petong_rst_")
        try:
            if b64_zip:
                if "," in b64_zip: b64_zip = b64_zip.split(",", 1)[1]
                nama_bersih = os.path.basename(nama_up.replace(":", "_")) or "backup_hp.zip"
                if not nama_bersih.lower().endswith(".zip"):
                    nama_bersih += ".zip"
                zp = os.path.join(tmp, nama_bersih)
                with open(zp, "wb") as fz: fz.write(base64.b64decode(b64_zip))
            if not zp or not os.path.exists(zp) or not zipfile.is_zipfile(zp):
                return {"ok": False, "msg": "❌ File backup .zip tidak ditemukan atau format tidak valid!"}
            def _norm(rp):
                rp = rp.replace("\\","/").strip("/")
                if rp.startswith("pesan/"): rp = rp[6:]
                out = []
                for idx, seg in enumerate(rp.split("/")):
                    if idx == 0 and (seg.startswith("01_") or "nemo" in seg.lower()): out.append("01_The_Lost_Nemo")
                    elif idx == 0 and (seg.startswith("02_") or "ihemo" in seg.lower()): out.append("02_iHemo")
                    else: out.append(re.sub(r"[^\x20-\x7E]+","",seg).strip() or seg)
                return "/".join(out)
            ext_dir = os.path.join(tmp, "ext")
            os.makedirs(ext_dir, exist_ok=True)
            with zipfile.ZipFile(zp, "r") as zf:
                for m in zf.namelist():
                    if ".." not in m and not m.startswith("/"): zf.extract(m, ext_dir)
            src = ext_dir
            subs = [os.path.join(ext_dir,x) for x in os.listdir(ext_dir) if os.path.isdir(os.path.join(ext_dir,x))]
            if len(subs)==1 and not os.path.exists(os.path.join(ext_dir,"config.json")) and not any(os.path.basename(x).startswith(("01_","02_","pesan")) for x in subs): src = subs[0]
            cnt = 0
            for r_s, _, fs_s in os.walk(src):
                for fn_s in fs_s:
                    if fn_s.endswith(".zip"): continue
                    fp_s = os.path.join(r_s, fn_s)
                    rel = os.path.relpath(fp_s, src).replace("\\","/")
                    if rel in ("token.txt","tokens.txt"): dst = os.path.join(rd, "tokens.txt")
                    elif rel == "config.json": dst = os.path.join(rd, "config.json")
                    else:
                        rn = _norm(rel)
                        if not rn.startswith(("01_","02_")): continue
                        dst = os.path.join(rd, rn)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if os.path.exists(dst):
                        try: os.chmod(dst, 0o666)
                        except Exception: pass
                    shutil.copyfile(fp_s, dst); cnt += 1
            cp = os.path.join(rd, "config.json")
            if os.path.exists(cp):
                try:
                    c = json.load(open(cp, encoding="utf-8")); ch_n = {}
                    for k, v in c.get("channels",{}).items():
                        if isinstance(v,dict) and v.get("file"):
                            fn_n = _norm(v["file"]); v["file"] = fn_n; ch_n[f"{k.partition(':')[0]}:{fn_n}"] = v
                        else: ch_n[k] = v
                    c["channels"] = ch_n; json.dump(c, open(cp,"w",encoding="utf-8"), indent=2, ensure_ascii=False)
                except Exception: pass
            return {"ok": cnt>0, "msg": f"♻️ Berhasil memulihkan {cnt} file dari:\n{os.path.basename(zp)}" if cnt else "⚠️ File backup ZIP kosong!"}
        except Exception as e:
            return {"ok": False, "msg": f"❌ Gagal restore: {e}"}
        finally:
            if tmp and os.path.exists(tmp): shutil.rmtree(tmp, ignore_errors=True)

    elif path == "/api/toggle_opsi":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        key = str(data.get("key", ""))
        if key:
            cfg[key] = not bool(cfg.get(key, True if key in ("auto_jitter", "auto_variasi_pesan", "smart_clean", "human_break_aktif", "auto_wake_bridge", "alarm_suara_getar") else False))
            json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
            return {"ok": True, "val": cfg[key], "msg": f"Pengaturan diubah menjadi {'ON' if cfg[key] else 'OFF'}!"}
        return {"ok": False, "msg": "Key tidak valid"}

    elif path == "/api/hapus_log":
        try:
            from bg_state import BG_STATE as _BGS0
            _BGS0.pop("gagal_log", None)
        except Exception:
            pass
        _rd_lg = (globals().get("_ambil_dir_kerja") or (lambda: os.getcwd()))()
        for _d_lg in {_rd_lg, os.getcwd(), os.path.join(_rd_lg, "petong_data"), os.path.join(os.getcwd(), "petong_data")}:
            for _f_lg in ("log_gagal.txt", "gagal.log", "error.log", "autopost.log"):
                _p_lg = os.path.join(_d_lg, _f_lg)
                if os.path.exists(_p_lg):
                    try: open(_p_lg, "w", encoding="utf-8").close()
                    except Exception: pass
        try:
            from bg_state import BG_STATE as _BGS
            for _k in ("log", "riwayat", "log_aktif", "gagal_list", "log_gagal"):
                if isinstance(_BGS.get(_k), list): _BGS[_k].clear()
                elif _k in _BGS: _BGS[_k] = ""
        except Exception:
            pass
        return {"ok": True, "msg": "Log berhasil dihapus!"}

    elif path == "/api/vf_riwayat":
        _ambil_dir_kerja = globals().get('_ambil_dir_kerja') or (lambda: os.getcwd())
        rd = globals()["_ambil_dir_kerja"](); cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            if rd not in sys.path: sys.path.insert(0, rd)
            import vend_finder as vf
            return {"ok": True, "riwayat": vf.muat_riwayat_vf()}
        except Exception:
            return {"ok": True, "riwayat": []}
        finally: os.chdir(cwd)

    elif path == "/api/vf_hapus_riwayat":
        _ambil_dir_kerja = globals().get('_ambil_dir_kerja') or (lambda: os.getcwd())
        rd = globals()["_ambil_dir_kerja"](); kw_del = str(data.get("item", "")).strip()
        cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            if rd not in sys.path: sys.path.insert(0, rd)
            import vend_finder as vf
            riw = [x for x in vf.muat_riwayat_vf() if x.lower() != kw_del.lower()]
            json.dump(riw, open(vf.HISTORY_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return {"ok": True, "riwayat": riw}
        except Exception as e:
            return {"ok": False, "msg": str(e)}
        finally: os.chdir(cwd)

    elif path == "/api/vend_finder_full":
        _ambil_dir_kerja = globals().get('_ambil_dir_kerja') or (lambda: os.getcwd())
        rd = globals()["_ambil_dir_kerja"](); kw = str(data.get("item", "")).strip()
        mode_cari = str(data.get("mode", "SELL")).upper()
        srv_f = str(data.get("server", "")).strip()
        max_hal = max(1, min(40, int(data.get("hal", 3) or 3)))
        if not kw: return {"ok": False, "msg": "Masukkan nama item dulu!"}
        cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            if rd not in sys.path: sys.path.insert(0, rd)
            import vend_finder as vf
            vf.simpan_riwayat_vf(kw)
            tokens = vf.load_tokens()
            if not tokens: return {"ok": False, "msg": "Token kosong!"}
            cfg_c = vf.load_cfg().get("channels", {})
            targets = [(k.partition(":")[0], v) for k, v in cfg_c.items() if isinstance(v, dict) and (not srv_f or v.get("file", "").startswith(srv_f))]
            if not targets: return {"ok": False, "msg": "Belum ada Channel ID!"}
            gmap = vf.deteksi_guild_ids(targets, tokens)
            if not gmap: return {"ok": False, "msg": "Gagal deteksi server Discord."}
            tmap, seen, kw_words, raw_items = dict(targets), set(), kw.lower().split(), []
            fn_world = getattr(vf, "ekstrak_world", None)
            for gid, tk in gmap.items():
                for batch in vf.stream_search_guild(gid, kw, __import__("safety_guard").buat_headers_aman(tokens[max(0, min(len(tokens)-1, (tk[0] if isinstance(tk,list) and tk else tk)-1))]), max_hal=max_hal):
                    for m in batch:
                        mid, cid = m.get("id"), str(m.get("channel_id", ""))
                        if mid in seen or (srv_f and cid not in tmap): continue
                        seen.add(mid)
                        kt = vf.bersihkan_teks_dc(m.get("content", "").strip())
                        kl = kt.lower()
                        if not kt or not all(k in kl for k in kw_words): continue
                        frel = cfg_c.get(cid, {}).get("file", "") or tmap.get(cid, {}).get("file", "")
                        sub = re.sub(r'^[^a-zA-Z0-9]+', '', os.path.splitext(os.path.basename(frel))[0]) if frel else f"Ch-{cid[-4:]}"
                        usr = (m.get("author") or {}).get("username", "User")
                        cocok = []
                        blok_mode = None
                        for ln in kt.splitlines():
                            ln_s = ln.strip()
                            if not ln_s: continue
                            ln_l = ln_s.lower()
                            has_sell_hdr = bool(re.search(r'\b(?:wts|sell|selling)\b', ln_l))
                            has_buy_hdr = bool(re.search(r'\b(?:wtb|buy|buying|lf)\b', ln_l))
                            if has_sell_hdr and not has_buy_hdr:
                                blok_mode = "SELL"
                            elif has_buy_hdr and not has_sell_hdr:
                                blok_mode = "BUY"
                            if all(k in ln_l for k in kw_words):
                                pt = [p.strip() for p in re.split(r'(?<!\d),(?!\d)|[;|•]+|\s+-\s+', ln_s) if all(k in p.lower() for k in kw_words)]
                                kandidat_pt = pt if pt else [ln_s]
                                for seg in kandidat_pt:
                                    seg_l = seg.lower()
                                    seg_sell = bool(re.search(r'\b(?:wts|sell|selling)\b', seg_l))
                                    seg_buy = bool(re.search(r'\b(?:wtb|buy|buying|lf)\b', seg_l))
                                    if seg_sell and not seg_buy:
                                        seg_mode = "SELL"
                                    elif seg_buy and not seg_sell:
                                        seg_mode = "BUY"
                                    else:
                                        seg_mode = blok_mode
                                    if mode_cari == "SELL" and seg_mode == "BUY":
                                        continue
                                    if mode_cari == "BUY" and seg_mode == "SELL":
                                        continue
                                    cocok.append(seg)
                        if not cocok: continue
                        seg_u = cocok[0]
                        wl_v, polos, unit_h = vf.ekstrak_harga_wl(kt, seg_u, kw_words)
                        if wl_v is None:
                            for s_alt in cocok[1:]:
                                wl_v, polos, unit_h = vf.ekstrak_harga_wl(kt, s_alt, kw_words)
                                if wl_v is not None: seg_u = s_alt; break
                        if re.search(r'\bdm\b', seg_u, re.IGNORECASE) and not re.search(r'\b(?:at|in|world|visit|vend|go)\b', seg_u, re.IGNORECASE):
                            wld = "DM"
                        elif mode_cari == "BUY":
                            wld = fn_world(seg_u, seg_u) if fn_world else "DM"
                        else:
                            wld = fn_world(kt, seg_u) if fn_world else "DM"
                        raw_items.append({"wl": wl_v if wl_v is not None else float("inf"), "polos": polos, "unit": unit_h, "hrg": vf.format_harga_wl(wl_v, polos=polos), "usr": usr, "wld": f"DM : @{usr}" if wld == "DM" else wld, "sub": sub, "ts": m.get("timestamp", ""), "full": kt, "lines": list(dict.fromkeys(cocok))})
                        if len(raw_items) >= 150: break
                    if len(raw_items) >= 150: break
            if not raw_items:
                return {"ok": True, "riwayat": vf.muat_riwayat_vf(), "hasil": f"Tidak ditemukan '{kw}' ({mode_cari}) dalam {max_hal} halaman."}
            eksplisit_dl = [x["wl"] for x in raw_items if not x.get("polos") and x["wl"] != float("inf") and x["wl"] >= 100]
            polos_vals = [x["wl"] for x in raw_items if x.get("polos") and x["wl"] != float("inf")]
            if eksplisit_dl:
                med_dl = sorted(eksplisit_dl)[len(eksplisit_dl)//2]
                for it in raw_items:
                    if it.get("polos") and it["wl"] != float("inf"):
                        kandidat_dl = it["wl"] * 100
                        if abs(kandidat_dl - med_dl) < abs(it["wl"] - med_dl):
                            it["wl"] = kandidat_dl
                            it["hrg"] = vf.format_harga_wl(kandidat_dl, polos=False)
            elif polos_vals:
                med_polos = sorted(polos_vals)[len(polos_vals)//2]
                if med_polos >= 25:
                    for it in raw_items:
                        if it.get("polos") and 15 <= it["wl"] <= 5000:
                            it["wl"] = it["wl"] * 100
                            it["hrg"] = vf.format_harga_wl(it["wl"], polos=False)
            unik_items, seen_seller = [], set()
            for it in raw_items:
                kunci_unik = (it["wld"].lower(), round(it["wl"], 2) if it["wl"] != float("inf") else -1)
                if kunci_unik not in seen_seller:
                    seen_seller.add(kunci_unik)
                    unik_items.append(it)
            raw_items = unik_items
            raw_items.sort(key=lambda x: x["wl"])
            hdr = [f"⚡ HASIL [{mode_cari}] ({max_hal}H) | {len(raw_items)} Hasil (Termurah ➔ Termahal)", f"└─ Item: {kw}"]
            pk = vf.analisis_jam_ramai(raw_items)
            if pk: hdr.extend([f"🔥 Jam Ramai: {pk[0]}", f"💡 Saran Auto-Post: {pk[1]}"])
            hdr.append("══════════════════════════════════")
            blocks = ["\n".join(hdr)]
            for idx_i, it in enumerate(raw_items[:100], 1):
                rapi_lines = []
                for s_ln in it["lines"]:
                    s_ln = re.sub(r'([a-z])([A-Z])', r'\1 | \2', s_ln)
                    if '|' in s_ln:
                        seg_cocok = [p.strip() for p in s_ln.split('|') if all(k in p.lower() for k in kw_words)]
                        if seg_cocok:
                            s_ln = seg_cocok[0]
                    if len(s_ln) > 78:
                        pos = s_ln.lower().find(kw_words[0]) if kw_words else 0
                        mulai_s = max(0, pos - 12)
                        s_ln = ("..." if mulai_s > 0 else "") + s_ln[mulai_s:mulai_s+72].strip() + "..."
                    rapi_lines.append(s_ln)
                isi = "\n   • ".join(rapi_lines)
                blocks.append(f"[{idx_i:02d}] 💰 {it['hrg']}  |  🌍 {it['wld']}\n     📂 #{it['sub']}\n   • {isi}")
            detail_list = []
            for idx_i, it in enumerate(raw_items[:100], 1):
                rapi_lines = []
                for s_ln in it["lines"]:
                    s_ln = re.sub(r'([a-z])([A-Z])', r'\1 | \2', s_ln)
                    if '|' in s_ln:
                        seg_cocok = [p.strip() for p in s_ln.split('|') if all(k in p.lower() for k in kw_words)]
                        if seg_cocok: s_ln = seg_cocok[0]
                    if len(s_ln) > 78:
                        pos = s_ln.lower().find(kw_words[0]) if kw_words else 0
                        mulai_s = max(0, pos - 12)
                        s_ln = ("..." if mulai_s > 0 else "") + s_ln[mulai_s:mulai_s+72].strip() + "..."
                    rapi_lines.append(s_ln)
                detail_list.append({"no": f"{idx_i:02d}", "hrg": it["hrg"], "wld": it["wld"], "sub": it["sub"], "usr": it.get("usr", "User"), "snippet": " • ".join(rapi_lines), "full": it.get("full", "")})
            return {"ok": True, "riwayat": vf.muat_riwayat_vf(), "header": "\n".join(hdr[:-1]), "items": detail_list, "hasil": "\n──────────────────────────────────\n".join(blocks)}
        except Exception as e:
            return {"ok": False, "msg": f"Error Vend Finder: {e}"}
        finally: os.chdir(cwd)

    elif path == "/api/simpan_sniper_cfg":
        cp = os.path.join(globals()["_ambil_dir_kerja"](), "config.json")
        cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        cfg["sniper_token"] = str(data.get("token_sniper", "0")).strip()
        cfg["sniper_autocopy"] = bool(data.get("autocopy", True))
        cfg["sniper_webhook"] = str(data.get("webhook", "")).strip()
        cfg["sniper_interval"] = max(3, int(data.get("interval", 8) or 8))
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "🔔 Pengaturan Token, Webhook & Alert Sniper tersimpan!"}

    return None

def _layani_maint_bgm_blob(handler):
    try:
        import urllib.request, ssl
        rd = os.getcwd()
        try:
            import lisensi as _lm
            if hasattr(_lm, '_get_rd'): rd = _lm._get_rd()
        except Exception: pass
        os.makedirs(rd, exist_ok=True)
        c_mp3 = os.path.join(rd, 'maint_bgm_cache.mp3')
        c_url = os.path.join(rd, 'maint_bgm_url.txt')
        t_url = 'https://raw.githubusercontent.com/Jayzer-Cyber/Petong-dc-releases/main/maint_bgm.mp3'
        try:
            import lisensi as _lm2
            st = _lm2.cek_status_lisensi_ui()
            u_s = str(st.get('maint_bgm') or st.get('maint_bgm_url') or '').strip()
            if u_s.startswith('http'): t_url = u_s
        except Exception: pass
        if '/Auto-Post-Chanel-DC/' in t_url:
            t_url = t_url.replace('/Auto-Post-Chanel-DC/', '/Petong-dc-releases/')
        s_u = open(c_url, 'r', encoding='utf-8').read().strip() if os.path.exists(c_url) else ''
        if (not os.path.exists(c_mp3)) or os.path.getsize(c_mp3) < 2000 or s_u != t_url:
            try:
                sep = '&t=' if '?' in t_url else '?t='
                req = urllib.request.Request(t_url + sep + str(int(__import__('time').time())), headers={'User-Agent': 'PetongBGM/1.0'})
                with urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=12) as resp:
                    raw = resp.read()
                if raw and len(raw) > 2000:
                    with open(c_mp3 + '.tmp', 'wb') as fm:
                        fm.write(raw); fm.flush(); os.fsync(fm.fileno())
                    os.replace(c_mp3 + '.tmp', c_mp3)
                    open(c_url, 'w', encoding='utf-8').write(t_url)
            except Exception: pass
        if os.path.exists(c_mp3) and os.path.getsize(c_mp3) > 2000:
            rb = open(c_mp3, 'rb').read()
            handler.send_response(200)
            handler.send_header('Content-Type', 'audio/mpeg')
            handler.send_header('Content-Length', str(len(rb)))
            handler.send_header('Cache-Control', 'no-store')
            handler.end_headers()
            handler.wfile.write(rb)
            return True
    except Exception: pass
    return False


# === HYBRID_AE_BOT_HOOK ===
try:
    from bot_official_adapter import cek_bot_resmi as _cek_bot_ae
    if "_cek_user_me_aman" in globals():
        _cma_orig = _cek_user_me_aman
        def _cek_user_me_aman(tok, *a, **kw):
            t = (tok or "").strip()
            if t.startswith("Bot "):
                ok, info = _cek_bot_ae(t)
                if ok:
                    return True, info
            return _cma_orig(tok, *a, **kw)
except Exception:
    pass
# === END_HYBRID_AE_BOT_HOOK ===


# === HYBRID_UID_BOT_HOOK ===
if "_get_uid_token" in globals():
    _guid_orig = _get_uid_token
    def _get_uid_token(tok, *a, **kw):
        t = (tok or "").strip()
        if t.startswith("Bot "):
            t = t[4:].strip()
        return _guid_orig(t, *a, **kw)
# === END_HYBRID_UID_BOT_HOOK ===

_BR_Q, _BR_R, _BR_L, _BR_PULL_TS, _BR_CALL_LOCK = None, None, __import__("threading").Lock(), 0.0, __import__("threading").Lock()
def bridge_http_browser(method, url, token, body=None, w=8.0):
    with _BR_CALL_LOCK:
        return _bridge_http_browser_inner(method, url, token, body, w)
def _bridge_http_browser_inner(method, url, token, body=None, w=8.0):
    import time, uuid; global _BR_Q, _BR_R, _BR_PULL_TS
    if not token or str(token).startswith("Bot "): return None
    try: from bg_state import BG_STATE as _bgs_b
    except Exception: _bgs_b = {}
    while time.time() - _BR_PULL_TS > 6.5:
        if _bgs_b.get("stop_event") and _bgs_b["stop_event"].is_set(): return None
        if not _bgs_b.get("_wake_notified") and (time.time() - float(_bgs_b.get("_wake_ts", 0)) >= 45):
            _bgs_b["_wake_notified"] = True; _bgs_b["_wake_ts"] = time.time()
            try:
                _rd_w = globals()["_ambil_dir_kerja"]()
                _cfg_w = json.load(open(os.path.join(_rd_w, "config.json"), encoding="utf-8")) if os.path.exists(os.path.join(_rd_w, "config.json")) else {}
                if _cfg_w.get("auto_wake_bridge", True) and not _bgs_b.get("_bg_silent_req"):
                    import subprocess as _sp_w
                    _sg = _cfg_w.get("alarm_suara_getar", True)
                    _is_apk = ("com.petong.dc" in os.getcwd()) or ("/data/user/" in os.path.expanduser("~"))
                    if _is_apk:
                        try:
                            from jnius import autoclass
                            _PA = autoclass("org.kivy.android.PythonActivity"); _It = autoclass("android.content.Intent")
                            _ac = _PA.mActivity; _i = _It(_ac, _ac.getClass())
                            _i.addFlags(_It.FLAG_ACTIVITY_NEW_TASK | _It.FLAG_ACTIVITY_REORDER_TO_FRONT | _It.FLAG_ACTIVITY_SINGLE_TOP)
                            _ac.startActivity(_i)
                            if _sg:
                                _RM = autoclass("android.media.RingtoneManager")
                                _uri = _RM.getDefaultUri(_RM.TYPE_ALARM) or _RM.getDefaultUri(_RM.TYPE_RINGTONE)
                                _rt = _RM.getRingtone(_ac, _uri)
                                if _rt: _rt.play(); _bgs_b["_alarm_rt"] = _rt
                        except Exception:
                            _sp_w.Popen(["am", "start", "--activity-reorder-to-front", "-n", "com.petong.dc.petongdc/org.kivy.android.PythonActivity"])
                    else:
                        _sp_w.Popen(["termux-notification", "-i", "petong_wake", "-t", "Petong Auto-Post Siap!", "-c", "Ketuk untuk membuka halaman Auto-Post.", "--action", "termux-open-url http://127.0.0.1:18999", "--priority", "max", "--alert-once"] + (["--vibrate", "600,300,600,300,800"] if _sg else []))
                        if _sg:
                            _sp_w.Popen(["termux-media-player", "play", "/data/data/com.termux/files/home/post-dc/alarm_petong.wav"])
                        time.sleep(1.8); _sp_w.Popen(["termux-open-url", "http://127.0.0.1:18999"]); _sp_w.Popen(["am", "start", "--user", "0", "-f", "0x10000000", "-a", "android.intent.action.VIEW", "-d", "http://127.0.0.1:18999"])
            except Exception: pass
        time.sleep(0.5)
    j = str(uuid.uuid4())
    with _BR_L: _BR_Q, _BR_R = {"id": j, "method": method.upper(), "url": url, "token": token, "body": body, "ts": time.time()}, None
    t0 = time.time()
    while time.time() - t0 < w:
        with _BR_L:
            if _BR_R and str(_BR_R.get("id")) == j:
                res = _BR_R; _BR_Q = _BR_R = None; return res
        time.sleep(0.15)
    return None
def handle_bridge_api(p, d):
    import time; global _BR_Q, _BR_R, _BR_PULL_TS
    p = p.split("?")[0]
    if p == "/api/bridge_pull":
        _BR_PULL_TS = time.time()
        try:
            from bg_state import BG_STATE as _bgs_p
            _hid_now = bool(d.get("hidden", False)) if isinstance(d, dict) else False
            _bgs_p["_ui_hidden"] = _hid_now
            if (not _hid_now) and (time.time() - float(_bgs_p.get("_wake_ts", 0)) > 4.5) and _bgs_p.pop("_wake_notified", None):
                _rt0 = _bgs_p.pop("_alarm_rt", None)
                if _rt0: _rt0.stop()
                __import__("subprocess").Popen(["termux-media-player", "stop"])
        except Exception: pass
        with _BR_L: return {"ok": True, "job": _BR_Q if (_BR_Q and time.time()-_BR_Q["ts"]<9.0) else None}
    if p == "/api/bridge_push":
        with _BR_L:
            if _BR_Q and str(d.get("id"))==str(_BR_Q.get("id")): _BR_R = d
        return {"ok": True}
