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
    for mod_nm in ("main", "__main__"):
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


def proses_api_submenu(path, body_str):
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
            _sumber_srv = os.path.join(rd_asli, "pesan") if os.path.isdir(os.path.join(rd_asli, "pesan")) else rd_asli
            for _root_srv in ([_sumber_srv] if _sumber_srv == rd_asli else [_sumber_srv, rd_asli]):
                if not os.path.isdir(_root_srv): continue
                for it in os.listdir(_root_srv):
                    sp = os.path.join(_root_srv, it)
                    if it.startswith(("01_", "02_")) and os.path.isdir(sp):
                        _android_safe_copytree(sp, os.path.join(sbx_pd, it), dirs_exist_ok=True)
                        _android_safe_copytree(sp, os.path.join(sbx_psn, it), dirs_exist_ok=True)
            for it in os.listdir(rd_asli):
                sp = os.path.join(rd_asli, it)
                if it in ("tokens.txt", "token.txt", "config.json") and os.path.isfile(sp):
                    shutil.copyfile(sp, os.path.join(sbx_pd, it))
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
                if os.path.exists(os.path.join(sbx_pd, "config.json")):
                    _c_imp = json.load(open(os.path.join(sbx_pd, "config.json"), encoding="utf-8"))
                    _ch_imp = {}
                    for _k_i, _v_i in _c_imp.get("channels", {}).items():
                        if isinstance(_v_i, dict):
                            _fc = re.sub(r"^pesan/", "", str(_v_i.get("file", "")).replace("\\", "/"))
                            _cid_i = _k_i.partition(":")[0]
                            _v_i["file"] = _fc
                            _ch_imp[f"{_cid_i}:{_fc}"] = _v_i
                    _c_imp["channels"] = _ch_imp
                    json.dump(_c_imp, open(os.path.join(rd_asli, "config.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                for base_src in (sbx_psn, sbx_pd):
                    if os.path.exists(base_src):
                        for it in os.listdir(base_src):
                            sp = os.path.join(base_src, it)
                            if it.startswith(("01_", "02_")) and os.path.isdir(sp):
                                shutil.copytree(sp, os.path.join(rd_asli, it), dirs_exist_ok=True)
                _cp_sync = os.path.join(rd_asli, "config.json")
                _cfg_s = json.load(open(_cp_sync, encoding="utf-8")) if os.path.exists(_cp_sync) else {"channels": {}}
                _ch_s = _cfg_s.setdefault("channels", {})
                for _r_s, _, _fs_s in os.walk(rd_asli):
                    _rel_d = os.path.relpath(_r_s, rd_asli).replace("\\", "/")
                    if not _rel_d.startswith(("01_", "02_")): continue
                    for _fn_s in _fs_s:
                        if not _fn_s.endswith(".txt"): continue
                        _fp_s = os.path.join(_r_s, _fn_s)
                        _rel_f = f"{_rel_d}/{_fn_s}"
                        for _ln_s in open(_fp_s, encoding="utf-8", errors="ignore"):
                            _st_s = _ln_s.strip()
                            if _st_s.upper().startswith(("CHANNEL_ID=", "CID=")):
                                _cid_v = _st_s.split("=", 1)[1].strip()
                                if _cid_v.isdigit():
                                    for _ok in [k for k, v in _ch_s.items() if v.get("file") == _rel_f and k != f"{_cid_v}:{_rel_f}"]:
                                        del _ch_s[_ok]
                                    _ch_s.setdefault(f"{_cid_v}:{_rel_f}", {"file": _rel_f, "jeda": 0, "token_ke": 1})
                json.dump(_cfg_s, open(_cp_sync, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                _jml_sesudah = len(_ch_s)
                if not hasil_gabung or any("gagal" in h.lower() or "⚠️" in h or "❌" in h for h in hasil_gabung):
                    return {"ok": False, "msg": "\n".join(hasil_gabung) if hasil_gabung else "⚠️ Voucher gagal diproses atau tidak dapat diakses!"}
            sbx_root_hasil = os.path.join(sbx, "post-dc") if os.path.isdir(os.path.join(sbx, "post-dc")) else sbx
            for it in os.listdir(sbx_root_hasil):
                if not it.startswith(("01_", "02_")):
                    continue
                sp_it = os.path.join(sbx_root_hasil, it)
                if os.path.isdir(sp_it):
                    shutil.copytree(sp_it, os.path.join(rd_asli, it), copy_function=shutil.copyfile, dirs_exist_ok=True)
            cfg_sbx = os.path.join(sbx_root_hasil, "config.json") if os.path.exists(os.path.join(sbx_root_hasil, "config.json")) else os.path.join(sbx, "config.json")
            cfg_asli = os.path.join(rd_asli, "config.json")
            if os.path.exists(cfg_sbx):
                try:
                    d_sbx = json.load(open(cfg_sbx, "r", encoding="utf-8"))
                    d_asli = json.load(open(cfg_asli, "r", encoding="utf-8")) if os.path.exists(cfg_asli) else {}
                    if isinstance(d_sbx, dict):
                        if "channels" in d_sbx and isinstance(d_sbx["channels"], dict):
                            d_asli.setdefault("channels", {}).update(d_sbx["channels"])
                        for k_c, v_c in d_sbx.items():
                            if k_c != "channels" and k_c not in d_asli:
                                d_asli[k_c] = v_c
                        for _r_s, _dirs_s, _ in os.walk(sbx):
                            for _dn_s in _dirs_s:
                                if _dn_s.startswith(("01_", "02_")):
                                    _salin_dir_tanpa_stat(os.path.join(_r_s, _dn_s), os.path.join(rd_asli, "pesan", _dn_s))
                        for _k_c, _v_c in list(d_asli.get("channels", {}).items()):
                            if isinstance(_v_c, dict) and str(_v_c.get("file", "")).startswith("pesan/"):
                                _v_c["file"] = str(_v_c["file"])[6:]
                        json.dump(d_asli, open(cfg_asli, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                        os.makedirs(os.path.join(rd_asli, "pesan"), exist_ok=True)
                        json.dump(d_asli, open(os.path.join(rd_asli, "pesan", "config.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                except Exception:
                    shutil.copy2(cfg_sbx, cfg_asli)
            # Petakan semua CHANNEL_ID dari sbx ke file asli ber-emoji di rd_asli/pesan
            _pd_target = os.path.join(rd_asli, "pesan")
            _norm_to_real = {}
            if os.path.isdir(_pd_target):
                for _rr, _, _ff in os.walk(_pd_target):
                    for _fn in _ff:
                        if _fn.endswith(".txt"):
                            _rel_r = os.path.relpath(os.path.join(_rr, _fn), _pd_target).replace(chr(92), "/")
                            if _rel_r.startswith(("01_", "02_")) and "・" in _rel_r:
                                _nk = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _rel_r.split("/"))
                                _norm_to_real[_nk] = _rel_r
            _d_fix = json.load(open(cfg_asli, "r", encoding="utf-8")) if os.path.exists(cfg_asli) else {}
            _ch_fix = _d_fix.setdefault("channels", {})
            # Kumpulkan dari d_sbx["channels"] (config.json sandbox) & file .txt di sbx
            for _cand_cfg in (cfg_sbx, os.path.join(sbx, "config.json"), os.path.join(sbx, "post-dc", "config.json"), os.path.join(sbx, "pesan", "config.json")):
                if os.path.isfile(_cand_cfg):
                    try:
                        _j_sbx = json.load(open(_cand_cfg, "r", encoding="utf-8"))
                        for _kc, _vc in (_j_sbx.get("channels", {}) if isinstance(_j_sbx, dict) else {}).items():
                            _cid_v = str(_kc).split(":", 1)[0].strip()
                            _rel_v = str(_vc.get("file", "") if isinstance(_vc, dict) else _vc).replace(chr(92), "/").lstrip("/")
                            for _pf in ("post-dc/pesan/", "pesan/", "post-dc/"):
                                if _rel_v.startswith(_pf): _rel_v = _rel_v[len(_pf):]
                            _nk_v = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _rel_v.split("/"))
                            _real_r = _norm_to_real.get(_nk_v)
                            if _cid_v.isdigit() and _real_r:
                                _dst_t = os.path.join(_pd_target, _real_r)
                                _old_t = open(_dst_t, "r", encoding="utf-8", errors="ignore").read() if os.path.isfile(_dst_t) else ""
                                _rest_t = [b for b in _old_t.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID:"))]
                                open(_dst_t, "w", encoding="utf-8").write(f"CHANNEL_ID={_cid_v}\n" + "\n".join(_rest_t).strip() + "\n")
                                _ch_fix[f"{_cid_v}:{_real_r}"] = {"file": _real_r, "jeda": int(_vc.get("jeda", 0)) if isinstance(_vc, dict) else 0, "token_ke": int(_vc.get("token_ke", 1)) if isinstance(_vc, dict) else 1}
                    except Exception:
                        pass
            # Kumpulkan dari file .txt di sbx
            for _rs, _, _fs in os.walk(sbx):
                for _fn in _fs:
                    if _fn.endswith(".txt"):
                        _fp_s = os.path.join(_rs, _fn)
                        _raw_s = open(_fp_s, "r", encoding="utf-8", errors="ignore").read()
                        _m_cid = re.search(r"(?:CHANNEL_ID|CID)\s*=\s*(\d{15,22})", _raw_s, re.I)
                        if _m_cid:
                            _cid_val = _m_cid.group(1)
                            _rel_s = os.path.relpath(_fp_s, sbx).replace(chr(92), "/")
                            for _pf in ("post-dc/pesan/", "pesan/", "post-dc/"):
                                if _rel_s.startswith(_pf): _rel_s = _rel_s[len(_pf):]
                            _nk_s = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _rel_s.split("/"))
                            _real_rel = _norm_to_real.get(_nk_s)
                            if _real_rel:
                                _dst_txt = os.path.join(_pd_target, _real_rel)
                                _old_t = open(_dst_txt, "r", encoding="utf-8", errors="ignore").read() if os.path.isfile(_dst_txt) else ""
                                _rest_t = [b for b in _old_t.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID:"))]
                                open(_dst_txt, "w", encoding="utf-8").write(f"CHANNEL_ID={_cid_val}\n" + "\n".join(_rest_t).strip() + "\n")
                                _ch_fix[f"{_cid_val}:{_real_rel}"] = {"file": _real_rel, "jeda": 0, "token_ke": 1}
            # Hapus sisa folder tanpa emoji di _pd_target jika folder ber-emoji ada
            if os.path.isdir(_pd_target) and any("・" in x for x in os.listdir(_pd_target)):
                for _it_cl in list(os.listdir(_pd_target)):
                    _fp_cl = os.path.join(_pd_target, _it_cl)
                    if os.path.isdir(_fp_cl) and _it_cl.startswith(("01_", "02_")) and "・" not in _it_cl:
                        shutil.rmtree(_fp_cl, ignore_errors=True)
            json.dump(_d_fix, open(cfg_asli, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            if os.path.isdir(_pd_target):
                json.dump(_d_fix, open(os.path.join(_pd_target, "config.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            shutil.rmtree(sbx, ignore_errors=True)
            _d_norm = json.load(open(cfg_asli, "r", encoding="utf-8")) if os.path.exists(cfg_asli) else {}
            _ch_norm = {}
            for _kn, _vn in _d_norm.get("channels", {}).items():
                if isinstance(_vn, dict) and _vn.get("file"):
                    _fn_clean = str(_vn["file"]).replace(chr(92), "/").lstrip("/")
                    for _pref in ("post-dc/pesan/", "pesan/", "post-dc/"):
                        if _fn_clean.startswith(_pref): _fn_clean = _fn_clean[len(_pref):]
                    _cid_clean = _kn.partition(":")[0].strip()
                    _vn["file"] = _fn_clean
                    _ch_norm[f"{_cid_clean}:{_fn_clean}"] = _vn
            if _ch_norm:
                _d_norm["channels"] = _ch_norm
                json.dump(_d_norm, open(cfg_asli, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            _ch_s = _d_norm.get("channels", {})
            if os.path.isdir(_pd_target):
                try:
                    json.dump(_d_norm, open(os.path.join(_pd_target, "config.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                except Exception:
                    pass
                for _k_f, _v_f in _ch_s.items():
                    if not isinstance(_v_f, dict): continue
                    _cid_f = str(_k_f).split(":", 1)[0].strip()
                    _rel_f_txt = str(_v_f.get("file", "")).replace("\\", "/").lstrip("/")
                    for _pf2 in ("post-dc/pesan/", "pesan/", "post-dc/"):
                        if _rel_f_txt.startswith(_pf2): _rel_f_txt = _rel_f_txt[len(_pf2):]
                    if _cid_f.isdigit() and _rel_f_txt:
                        _p_txt_final = os.path.join(_pd_target, _rel_f_txt)
                        if os.path.isfile(_p_txt_final):
                            _isi_lama = open(_p_txt_final, "r", encoding="utf-8", errors="ignore").read()
                            _sisa_baris = [b for b in _isi_lama.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID="))]
                            open(_p_txt_final, "w", encoding="utf-8").write(f"CHANNEL_ID={_cid_f}\n" + "\n".join(_sisa_baris).strip() + "\n")
            # === PETAKAN HASIL VOUCHER GIST LANGSUNG KE 255 FILE DI rd_asli/pesan/ ===
            _pd_255 = os.path.join(rd_asli, "pesan")
            _norm_255 = lambda p: "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in p.split("/"))
            _peta_255 = {}
            if os.path.isdir(_pd_255):
                for _r2, _, _fs2 in os.walk(_pd_255):
                    for _fn2 in _fs2:
                        if _fn2.endswith(".txt"):
                            _rel2 = os.path.relpath(os.path.join(_r2, _fn2), _pd_255).replace("\\", "/")
                            if _rel2.startswith(("01_", "02_")):
                                _peta_255[_norm_255(_rel2)] = _rel2

            # Kumpulkan semua ChID baru hasil eksekusi Gist dari sbx
            _hasil_gist = {}
            for _sbx_root in (sbx, sbx_pd, sbx_psn):
                if not os.path.isdir(_sbx_root): continue
                for _r_g, _, _fs_g in os.walk(_sbx_root):
                    for _fn_g in _fs_g:
                        _fp_g = os.path.join(_r_g, _fn_g)
                        if _fn_g == "config.json":
                            try:
                                _dg = json.load(open(_fp_g, "r", encoding="utf-8"))
                                for _kg, _vg in (_dg.get("channels", {}) if isinstance(_dg, dict) else {}).items():
                                    _cidg = str(_kg).split(":", 1)[0].strip()
                                    _fg = str(_vg.get("file", "") if isinstance(_vg, dict) else _vg).replace("\\", "/").lstrip("/")
                                    for _pfg in ("post-dc/pesan/", "pesan/", "post-dc/"):
                                        if _fg.startswith(_pfg): _fg = _fg[len(_pfg):]
                                    if _cidg.isdigit() and _fg:
                                        _hasil_gist[_norm_255(_fg)] = _cidg
                            except Exception:
                                pass
                        elif _fn_g.endswith(".txt"):
                            _rel_g = os.path.relpath(_fp_g, _sbx_root).replace("\\", "/")
                            for _pfg in ("post-dc/pesan/", "pesan/", "post-dc/"):
                                if _rel_g.startswith(_pfg): _rel_g = _rel_g[len(_pfg):]
                            if _rel_g.startswith(("01_", "02_")):
                                try:
                                    _txt_g = open(_fp_g, "r", encoding="utf-8", errors="ignore").read()
                                    _mg = re.search(r"(?:CHANNEL_ID|CID|CHID)\s*=\s*(\d{15,22})", _txt_g, re.I)
                                    if _mg:
                                        _hasil_gist[_norm_255(_rel_g)] = _mg.group(1)
                                except Exception:
                                    pass

            # Tulis CHANNEL_ID ke file .txt target di dalam 255 file & bersihkan folder duplikat di luar 255 file
            _ch_final = {}
            for _nk_g, _cid_g in _hasil_gist.items():
                _real_255 = _peta_255.get(_nk_g)
                if not _real_255: continue
                _fp_255 = os.path.join(_pd_255, _real_255)
                _old_255 = open(_fp_255, "r", encoding="utf-8", errors="ignore").read() if os.path.isfile(_fp_255) else ""
                _sisa_255 = [b for b in _old_255.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID="))]
                open(_fp_255, "w", encoding="utf-8").write(f"CHANNEL_ID={_cid_g}\n" + ("\n".join(_sisa_255).strip() + "\n" if _sisa_255 else ""))
                _ch_final[f"{_cid_g}:{_real_255}"] = {"file": _real_255, "jeda": 0, "token_ke": 1}

            # Bersihkan folder server duplikat yang sempat tersalin di induk rd_asli & non-255 di rd_asli/pesan
            for _it_cln in os.listdir(rd_asli):
                _p_cln = os.path.join(rd_asli, _it_cln)
                if _it_cln.startswith(("01_", "02_")) and os.path.isdir(_p_cln):
                    shutil.rmtree(_p_cln, ignore_errors=True)
            if os.path.isdir(_pd_255):
                _valid_255_set = set(_peta_255.values())
                for _r_c2, _, _fs_c2 in os.walk(_pd_255, topdown=False):
                    for _fn_c2 in _fs_c2:
                        if _fn_c2.endswith(".txt"):
                            _rel_c2 = os.path.relpath(os.path.join(_r_c2, _fn_c2), _pd_255).replace("\\", "/")
                            if _rel_c2 not in _valid_255_set:
                                try: os.remove(os.path.join(_r_c2, _fn_c2))
                                except Exception: pass
                    if _r_c2 != _pd_255 and os.path.isdir(_r_c2) and not os.listdir(_r_c2):
                        try: os.rmdir(_r_c2)
                        except Exception: pass

            if _ch_final:
                _d_norm["channels"] = _ch_final
                for _cfg_save in (os.path.join(rd_asli, "config.json"), os.path.join(_pd_255, "config.json"), "/sdcard/PetongDC/petong_data/config.json"):
                    try:
                        os.makedirs(os.path.dirname(_cfg_save), exist_ok=True)
                        _base_s = json.load(open(_cfg_save, "r", encoding="utf-8")) if os.path.isfile(_cfg_save) else {}
                        if not isinstance(_base_s, dict): _base_s = {}
                        _base_s.setdefault("channels", {}).update(_ch_final)
                        json.dump(_base_s, open(_cfg_save, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                    except Exception:
                        pass
                jml_baru = len(_ch_final)

            _ch_s = _d_norm.get("channels", {})
            _tot_n = sum(1 for v in _ch_s.values() if isinstance(v, dict) and ("01_" in v.get("file", "")))
            _tot_i = sum(1 for v in _ch_s.values() if isinstance(v, dict) and ("02_" in v.get("file", "")))
            _tambah_cnt = max(0, len(_ch_s) - _jml_sebelum)
            _info_jml = f"📊 Berhasil Impor: +{_tambah_cnt} ChID Baru\n✅ Total Terisi: {len(_ch_s)} (Nemo: {_tot_n} | iHemo: {_tot_i})"
            return {"ok": True, "msg": _info_jml + "\n\n" + ("\n\n".join(hasil_gabung) or "Voucher CHID berhasil diterapkan!")}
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
    data = json.loads(body_str) if body_str else {}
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
            teks_out = re.sub(r'\x1b\[[0-9;]*m', '', out_buf.getvalue()).strip()
            ringkas = "\n".join([x.strip() for x in teks_out.splitlines() if x.strip()][-4:])
            return {"ok": True, "msg": ringkas or "Voucher CHID berhasil diterapkan!"}
        except Exception as e:
            return {"ok": False, "msg": f"Gagal memproses voucher: {e}"}

            return {"ok": True, "msg": f"🎟️ {hasil}"}
        except Exception as e:
            return {"ok": False, "msg": f"Info CHID: {e}"}
    elif path == "/api/info_tokens":
        import ssl, urllib.request, urllib.error
        ctx = ssl._create_unverified_context()
        rd = globals()["_ambil_dir_kerja"](); tp = os.path.join(rd, "tokens.txt")
        tkns = [x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tp) else []
        hasil = []
        for i, t in enumerate(tkns, 1):
            mask = f"{t[:8]}...{t[-4:]}" if len(t) > 14 else t
            try:
                req = urllib.request.Request("https://" + "/".join(["discord.com", "api", "v9", "users", "@me"]), headers=__import__("safety_guard").buat_headers_aman(t))
                with urllib.request.urlopen(req, context=ctx, timeout=12) as r:
                    u = json.loads(r.read().decode())
                    uname = u.get("username", "User")
                    hasil.append({"no": f"{i:02d}", "mask": mask, "aktif": True, "ket": f"AKTIF (@{uname})"})
            except urllib.error.HTTPError as e:
                hasil.append({"no": f"{i:02d}", "mask": mask, "aktif": False, "ket": f"INVALID (HTTP {e.code})"})
            except Exception as ex:
                hasil.append({"no": f"{i:02d}", "mask": mask, "aktif": False, "ket": f"ERROR ({type(ex).__name__})"})
        cp = os.path.join(rd, "config.json")
        cfg_t = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
        tk_autopost = set()
        for v_c in cfg_t.get("channels", {}).values():
            if isinstance(v_c, dict):
                rt = v_c.get("token_ke", [])
                for x in (rt if isinstance(rt, list) else [rt]):
                    if str(x).strip().isdigit() and int(x) > 0:
                        tk_autopost.add(int(x))
        try:
            from bg_state import BG_STATE
            for x in BG_STATE.get("token_dipakai_autopost", []):
                if str(x).strip().isdigit() and int(x) > 0:
                    tk_autopost.add(int(x))
        except Exception:
            pass
        sn_raw = str(cfg_t.get("sniper_token", "-")).strip()
        tk_sniper = int(sn_raw) if sn_raw.isdigit() and int(sn_raw) > 0 else 0
        for it in hasil:
            no_i = int(it["no"])
            it["dipakai_autopost"] = no_i in tk_autopost
            it["dipakai_sniper"] = (no_i == tk_sniper)
        return {"ok": True, "items": hasil, "tk_autopost": sorted(list(tk_autopost)), "tk_sniper": tk_sniper}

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
        import ssl, urllib.request, urllib.error
        ctx = ssl._create_unverified_context()
        rd = globals()["_ambil_dir_kerja"](); tp = os.path.join(rd, "tokens.txt")
        tkns = [str(data.get("token")).strip()] if data.get("token") else ([x.strip() for x in open(tp, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tp) else [])
        if not tkns: return {"ok": False, "msg": "Belum ada token."}
        valid, mati = [], []
        for i, t in enumerate(tkns, 1):
            try:
                req = urllib.request.Request("https://" + "/".join(["discord.com", "api", "v9", "users", "@me"]), headers=__import__("safety_guard").buat_headers_aman(t))
                with urllib.request.urlopen(req, context=ctx, timeout=12) as r:
                    valid.append((t, json.loads(r.read().decode()).get("username", "User")))
            except urllib.error.HTTPError as e:
                if e.code == 401: mati.append(i)
                else: valid.append((t, f"HTTP {e.code}"))
            except Exception: valid.append((t, "Error"))
        if not data.get("token") and os.path.exists(tp):
            open(tp, "w", encoding="utf-8").write(chr(10).join(x[0] for x in valid) + (chr(10) if valid else ""))
        return {"ok": True, "msg": f"🩺 Valid: {len(valid)} | 🗑️ Dihapus (401): {len(mati)}"}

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
        for k in ("smart_clean", "auto_variasi_pesan", "auto_jitter", "human_break_aktif", "hapus_pesan_lama", "auto_fix_format"):
            if k in data: cfg[k] = bool(data[k])
        json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
        return {"ok": True, "msg": "💾 Guard tersimpan!"}
    elif path == "/api/salin_antar_server":
        rd = globals()["_ambil_dir_kerja"](); cwd = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try:
            import sys
            if rd not in sys.path: sys.path.insert(0, rd)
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
            if rd not in sys.path: sys.path.insert(0, rd)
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
        import urllib.request, tempfile, zipfile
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
            return _proses_ekstra_api("/api/backup_restore", json.dumps({"path": zp}))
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
            cfg[key] = not bool(cfg.get(key, True if key in ("auto_jitter", "auto_variasi_pesan", "smart_clean", "human_break_aktif") else False))
            json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
            return {"ok": True, "val": cfg[key], "msg": f"Pengaturan diubah menjadi {'ON' if cfg[key] else 'OFF'}!"}
        return {"ok": False, "msg": "Key tidak valid"}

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
                for batch in vf.stream_search_guild(gid, kw, vf.get_headers(tokens, tk), max_hal=max_hal):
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

# === AUTO-RECOVERY DATA CHID LAMA KE FOLDER PESAN ===
def _pulihkan_data_chid_lama():
    try:
        _rd = globals().get("_ambil_dir_kerja")() if callable(globals().get("_ambil_dir_kerja")) else os.path.dirname(os.path.abspath(__file__))
        if os.path.basename(_rd) == "ota_updates":
            _rd = os.path.dirname(_rd)
        _pd = os.path.join(_rd, "pesan")
        if not os.path.isdir(_pd):
            return

        # 1. Petakan semua file .txt target di petong_data/pesan/
        _peta_target = {}
        for _r, _, _fs in os.walk(_pd):
            for _fn in _fs:
                if _fn.endswith(".txt"):
                    _rel = os.path.relpath(os.path.join(_r, _fn), _pd).replace("\\", "/")
                    if _rel.startswith(("01_", "02_")):
                        _nk = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _rel.split("/"))
                        _peta_target[_nk] = _rel

        if not _peta_target:
            return

        # 2. Kumpulkan pasangan (normalized_path -> (cid, jeda, token_ke, isi_pesan)) dari semua sumber lama
        _kumpulan = {}
        for _cfg_p in (os.path.join(_rd, "config.json"), os.path.join(_pd, "config.json")):
            if os.path.isfile(_cfg_p):
                try:
                    _d = json.load(open(_cfg_p, "r", encoding="utf-8"))
                    for _k, _v in (_d.get("channels", {}) if isinstance(_d, dict) else {}).items():
                        _cid = str(_k).split(":", 1)[0].strip()
                        _frel = str(_v.get("file", "") if isinstance(_v, dict) else _v).replace("\\", "/").lstrip("/")
                        for _pf in ("post-dc/pesan/", "pesan/", "post-dc/"):
                            if _frel.startswith(_pf): _frel = _frel[len(_pf):]
                        if _cid.isdigit() and _frel:
                            _nk = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _frel.split("/"))
                            _kumpulan[_nk] = (
                                _cid,
                                int(_v.get("jeda", 0)) if isinstance(_v, dict) else 0,
                                int(_v.get("token_ke", 1)) if isinstance(_v, dict) else 1,
                                ""
                            )
                except Exception:
                    pass

        for _scan_root in (_rd, _pd):
            if not os.path.isdir(_scan_root): continue
            for _r, _ds, _fs in os.walk(_scan_root):
                _ds[:] = [d for d in _ds if d not in ("ota_updates", "backup") and not d.startswith("vcr_sandbox")]
                for _fn in _fs:
                    if not _fn.endswith(".txt"): continue
                    _fp = os.path.join(_r, _fn)
                    _rel = os.path.relpath(_fp, _scan_root).replace("\\", "/")
                    if _rel.startswith("pesan/"): _rel = _rel[6:]
                    if not _rel.startswith(("01_", "02_")): continue
                    try:
                        _raw = open(_fp, "r", encoding="utf-8", errors="ignore").read()
                        _m = re.search(r"(?:CHANNEL_ID|CID|CHID)\s*=\s*(\d{15,22})", _raw, re.I)
                        _sisa = "\n".join([b for b in _raw.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID="))]).strip()
                        if _m:
                            _nk = "/".join(re.sub(r"[^a-z0-9]", "", s.lower()) for s in _rel.split("/"))
                            _prev = _kumpulan.get(_nk, (_m.group(1), 0, 1, ""))
                            _kumpulan[_nk] = (_m.group(1), _prev[1], _prev[2], _sisa or _prev[3])
                    except Exception:
                        pass

        if not _kumpulan:
            return

        # 3. Terapkan ke file .txt di petong_data/pesan/ & perbarui config.json
        _ch_baru = {}
        for _nk, (_cid, _jd, _tk, _isi_lama) in _kumpulan.items():
            _real_rel = _peta_target.get(_nk)
            if not _real_rel: continue
            _dst_txt = os.path.join(_pd, _real_rel)
            _cur_txt = open(_dst_txt, "r", encoding="utf-8", errors="ignore").read() if os.path.isfile(_dst_txt) else ""
            _cur_sisa = "\n".join([b for b in _cur_txt.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID="))]).strip()
            _final_isi = _cur_sisa or _isi_lama
            open(_dst_txt, "w", encoding="utf-8").write(f"CHANNEL_ID={_cid}\n" + (_final_isi + "\n" if _final_isi else ""))
            _ch_baru[f"{_cid}:{_real_rel}"] = {"file": _real_rel, "jeda": _jd, "token_ke": _tk}

        if _ch_baru:
            for _cfg_out in (os.path.join(_rd, "config.json"), os.path.join(_pd, "config.json")):
                _base = json.load(open(_cfg_out, "r", encoding="utf-8")) if os.path.isfile(_cfg_out) else {}
                if not isinstance(_base, dict): _base = {}
                _base.setdefault("channels", {}).update(_ch_baru)
                json.dump(_base, open(_cfg_out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    except Exception:
        pass

_pulihkan_data_chid_lama()
