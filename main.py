import sys, types
try:
    import colorama as _real_colorama
except Exception:
    _real_colorama = None
if _real_colorama is None and "colorama" not in sys.modules:
    _c = types.ModuleType("colorama"); _c.__spec__ = __import__("importlib.machinery").machinery.ModuleSpec("colorama", None)
    class _DummyColor:
        def __getattr__(self, name): return ""
    _c.Fore = _DummyColor()
    _c.Back = _DummyColor()
    _c.Style = _DummyColor()
    _c.init = lambda *a, **k: None
    sys.modules["colorama"] = _c
import builtins
if not hasattr(builtins, "Fore"):
    builtins.Fore = (_real_colorama.Fore if _real_colorama else sys.modules["colorama"].Fore)

import re
import os, sys, traceback, faulthandler
try:
    faulthandler.enable(open((os.makedirs("/sdcard/Download/PetongDC_Logs", exist_ok=True) or "/sdcard/Download/PetongDC_Logs/petong_native_crash.txt"), "w"))
except Exception:
    pass
try:
    import os, sys, json, glob, threading, socketserver
    from http.server import BaseHTTPRequestHandler
    import lisensi, ui_web
    from api_ekstra import proses_api_submenu, proses_api_ekstra_v2

    import shutil
    import re as _re_kat
    def _clean_kat(s):
        s = _re_kat.sub(r"°[^\x00-\x7F]+テヲ", "• ", str(s))
        return _re_kat.sub(r"[^\x20-\x7E•『』【】⚡🔥💎⭐🎯📌❌✅]+", "", s).strip()

    def _safe_copy_tree(src, dst):
        os.makedirs(dst, exist_ok=True)
        for item in os.listdir(src):
            s_item = os.path.join(src, item)
            clean_name = _clean_kat(item) or item.encode("ascii", "ignore").decode("ascii").strip()
            if not clean_name:
                continue
            d_item = os.path.join(dst, clean_name)
            try:
                if os.path.isdir(s_item):
                    _safe_copy_tree(s_item, d_item)
                elif not os.path.exists(d_item):
                    shutil.copyfile(s_item, d_item)
            except Exception:
                pass

    def _sinkron_vault(d_dir):
        try:
            v_dir = "/sdcard/Download/.petong_vault"
            os.makedirs(v_dir, exist_ok=True)
            # Sinkronkan token.txt & tokens.txt lokal terlebih dahulu
            t_jamak = os.path.join(d_dir, "tokens.txt")
            t_tunggal = os.path.join(d_dir, "token.txt")
            if os.path.exists(t_tunggal) and os.path.getsize(t_tunggal) > 5 and (not os.path.exists(t_jamak) or os.path.getsize(t_jamak) == 0):
                shutil.copy2(t_tunggal, t_jamak)
            elif os.path.exists(t_jamak) and os.path.getsize(t_jamak) > 5 and (not os.path.exists(t_tunggal) or os.path.getsize(t_tunggal) == 0):
                shutil.copy2(t_jamak, t_tunggal)

            v_tok, v_cfg = os.path.join(v_dir, "tokens.txt"), os.path.join(v_dir, "config.json")
            d_tok, d_cfg = os.path.join(d_dir, "tokens.txt"), os.path.join(d_dir, "config.json")
            if os.path.exists(d_tok) and os.path.getsize(d_tok) == 0 and os.path.exists(v_tok) and os.path.getsize(v_tok) > 5:
                shutil.copy2(v_tok, d_tok)
                shutil.copy2(v_tok, t_tunggal)
                if os.path.exists(v_cfg) and os.path.getsize(v_cfg) > 10:
                    shutil.copy2(v_cfg, d_cfg)
            elif os.path.exists(d_tok) and os.path.getsize(d_tok) > 5:
                if not os.path.exists(v_tok) or os.path.getmtime(d_tok) > os.path.getmtime(v_tok):
                    shutil.copy2(d_tok, v_tok)
                if os.path.exists(d_cfg) and (not os.path.exists(v_cfg) or os.path.getmtime(d_cfg) > os.path.getmtime(v_cfg)):
                    shutil.copy2(d_cfg, v_cfg)
        except Exception:
            pass

    def _get_rd():
        t_dir = os.path.join(os.path.expanduser("~"), "post-dc")
        if os.path.exists(t_dir) and os.path.exists(os.path.join(t_dir, "config.json")):
            return t_dir
        base_app = os.path.dirname(os.path.abspath(__file__))
        writable_root = os.path.dirname(base_app) if os.path.basename(base_app) == "app" else base_app
        if not os.access(writable_root, os.W_OK):
            writable_root = "/sdcard/PetongDC"
        d_dir = os.path.join(writable_root, "petong_data")
        os.makedirs(d_dir, exist_ok=True)
        pesan_dir = os.path.join(d_dir, "pesan")
        os.makedirs(pesan_dir, exist_ok=True)

        # 1. Migrasi otomatis data dari lokasi APK versi lama (base_app / writable_root)
        for _old_dir in (base_app, writable_root, "/sdcard/PetongDC"):
            if os.path.abspath(_old_dir) == os.path.abspath(d_dir) or not os.path.isdir(_old_dir):
                continue
            for _fn_tok in ("tokens.txt", "token.txt"):
                _old_t = os.path.join(_old_dir, _fn_tok)
                _new_t = os.path.join(d_dir, "tokens.txt")
                if os.path.isfile(_old_t) and os.path.getsize(_old_t) > 5 and (not os.path.exists(_new_t) or os.path.getsize(_new_t) == 0):
                    shutil.copy2(_old_t, _new_t)
            _old_cfg = os.path.join(_old_dir, "config.json")
            _new_cfg = os.path.join(d_dir, "config.json")
            if os.path.isfile(_old_cfg) and os.path.getsize(_old_cfg) > 50 and (not os.path.exists(_new_cfg) or os.path.getsize(_new_cfg) <= 220):
                shutil.copy2(_old_cfg, _new_cfg)
            _old_pesan = os.path.join(_old_dir, "pesan")
            if os.path.isdir(_old_pesan):
                _safe_copy_tree(_old_pesan, pesan_dir)

        # 2. Salin template server & kategori ke dalam folder pesan/ agar terbaca penuh (255 channel)
        for _srv_dir in ("01_The_Lost_Nemo", "02_iHemo"):
            _src_s = os.path.join(base_app, _srv_dir)
            _dst_s = os.path.join(pesan_dir, _srv_dir)
            if os.path.exists(_src_s):
                _safe_copy_tree(_src_s, _dst_s)
        zip_pesan = os.path.join(base_app, "pesan_template.txt")
        if os.path.isfile(zip_pesan):
            try:
                import zipfile as _zf
                with _zf.ZipFile(zip_pesan, "r") as _z:
                    for _member in _z.namelist():
                        if _member.endswith("/") or not _member.endswith(".txt"):
                            continue
                        _target_f = os.path.join(pesan_dir, *_member.split("/"))
                        if not os.path.exists(_target_f):
                            os.makedirs(os.path.dirname(_target_f), exist_ok=True)
                            with open(_target_f, "wb") as _out_f:
                                _out_f.write(_z.read(_member))
            except Exception:
                pass

        for fn in ("tokens.txt", "token.txt"):
            fp = os.path.join(d_dir, fn)
            if not os.path.exists(fp):
                open(fp, "w", encoding="utf-8").close()
        cfg_p = os.path.join(d_dir, "config.json")
        if not os.path.exists(cfg_p):
            with open(cfg_p, "w", encoding="utf-8") as fc:
                json.dump({"waktu_jeda": 15, "hapus_pesan_lama": False, "server_aktif_nemo": True, "server_aktif_ihemo": True, "auto_fix_format": True, "autofix_simpan_file": True, "channels": {}}, fc, indent=2)
        _sinkron_vault(d_dir)
        return d_dir

        # === SISTEM OTA HOT-RELOAD PETONG DC ===
    import importlib, ssl, urllib.request
    _SSL_CTX_OTA = ssl._create_unverified_context()
    OTA_REPO_RAW = "https://raw.githubusercontent.com/Jayzer-Cyber/Petong-dc-releases/main"
    OTA_VER_BAWAAN = "7.2.22"

    def _get_ota_dir():
        d = os.path.join(_get_rd(), "ota_updates")
        os.makedirs(d, exist_ok=True)
        _uw_c = os.path.join(d, "ui_web.py")
        if os.path.exists(_uw_c):
            try:
                _s_c = open(_uw_c, encoding="utf-8", errors="ignore").read()
                compile(_s_c, _uw_c, "exec")
                if "_ota_repair_storage" not in _s_c or "ambil_html_ui" not in _s_c:
                    os.remove(_uw_c)
            except Exception:
                try: os.remove(_uw_c)
                except Exception: pass
        if d not in sys.path:
            sys.path.insert(0, d)
        return d

    _get_ota_dir()
    try:
        import importlib.util as _ilu_s
        _od_s = _get_ota_dir()
        for _mn_s in ("lisensi", "safety_guard", "api_ekstra", "engine_autopost", "ui_web"):
            _fp_s = os.path.join(_od_s, _mn_s + ".py")
            if os.path.exists(_fp_s) and os.path.getsize(_fp_s) > 1000:
                _sp_s = _ilu_s.spec_from_file_location(_mn_s, _fp_s)
                _md_s = _ilu_s.module_from_spec(_sp_s)
                _sp_s.loader.exec_module(_md_s)
                sys.modules[_mn_s] = _md_s
                globals()[_mn_s] = _md_s
    except Exception:
        pass

    def _get_ota_local_ver():
        best = OTA_VER_BAWAAN
        for vp in [os.path.join(_get_ota_dir(), 'ota_local.json'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ota_local.json')]:
            try:
                v = str(json.load(open(vp, encoding='utf-8')).get('version', '')).strip()
                if v and _ver_tuple(v) > _ver_tuple(best): best = v
            except Exception: pass
        return best

    def _ver_tuple(v):
        try:
            return tuple(int(x) for x in str(v).strip().lstrip("v").split("."))
        except Exception:
            return (0, 0, 0)

    def _cek_ota_update():
        try:
            req = urllib.request.Request(f"{OTA_REPO_RAW}/ota_version.json?t={int(__import__('time').time())}", headers={"User-Agent": "PetongOTA/1.0"})
            with urllib.request.urlopen(req, context=_SSL_CTX_OTA, timeout=8) as r:
                rem = json.loads(r.read().decode("utf-8"))
            rem_ver = str(rem.get("version", "")).strip()
            loc_ver = _get_ota_local_ver()
            has_upd = bool(rem_ver and _ver_tuple(rem_ver) > _ver_tuple(loc_ver))
            return {
                "ok": True,
                "update": has_upd,
                "local_version": loc_ver,
                "remote_version": rem_ver,
                "changelog": rem.get("changelog", "Pembaruan sistem & peningkatan performa."),
                "files": rem.get("files", ["ui_web.py"])
            }
        except Exception as e:
            return {"ok": False, "update": False, "msg": str(e)}

    def _install_ota_update():
        global ambil_html_ui
        info = _cek_ota_update()
        if not info.get("ok"):
            return {"ok": False, "msg": "Gagal terhubung ke server update: " + info.get("msg", "")}
        ota_dir = _get_ota_dir()
        files = info.get("files") or ["ui_web.py"]
        updated = []
        for fn in files:
            fn = os.path.basename(str(fn).strip())
            if not fn.endswith(".py"):
                continue
            url_f = f"{OTA_REPO_RAW}/{fn}?t={int(__import__('time').time())}"
            tmp_p = os.path.join(ota_dir, fn + ".tmp")
            dst_p = os.path.join(ota_dir, fn)
            try:
                req = urllib.request.Request(url_f, headers={"User-Agent": "PetongOTA/1.0"})
                with urllib.request.urlopen(req, context=_SSL_CTX_OTA, timeout=15) as resp:
                    raw_py = resp.read()
                src_txt = raw_py.decode("utf-8")
                compile(src_txt, fn, "exec")
                with open(tmp_p, "wb") as ft:
                    ft.write(raw_py)
                os.replace(tmp_p, dst_p)
                updated.append(fn)
            except Exception as e:
                if os.path.exists(tmp_p):
                    try: os.remove(tmp_p)
                    except Exception: pass
                return {"ok": False, "msg": f"Gagal memperbarui {fn}: {e}"}
        ver_b = str(info.get('remote_version', OTA_VER_BAWAAN)).strip()
        for vp in [os.path.join(ota_dir, 'ota_local.json'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ota_local.json')]:
            try: json.dump({'version': ver_b}, open(vp, 'w', encoding='utf-8'))
            except Exception: pass
        try: _CACHE_LIS.update({'ts': 0.0, 'data': None})
        except Exception: pass
        for mod_name in [x[:-3] for x in updated]:
            if mod_name in sys.modules:
                try:
                    importlib.reload(sys.modules[mod_name])
                except Exception:
                    pass
        uw_ota = os.path.join(ota_dir, "ui_web.py")
        if os.path.exists(uw_ota):
            import importlib.util as _ilu
            _sp = _ilu.spec_from_file_location("ui_web", uw_ota)
            _m = _ilu.module_from_spec(_sp)
            _sp.loader.exec_module(_m)
            sys.modules["ui_web"] = _m
            globals()["ui_web"] = _m
            ambil_html_ui = getattr(_m, "ambil_html_ui")
        return {"ok": True, "version": info.get("remote_version"), "updated": updated}

    PORT_LOKAL = 18999
    ambil_html_ui = getattr(ui_web, "ambil_html_ui")

    _CACHE_LIS = {"ts": 0.0, "data": None}

    def _ambil_status_web():
        import time as _t_lis
        rd = _get_rd()
        now_l = _t_lis.time()
        if _CACHE_LIS["data"] and (now_l - _CACHE_LIS["ts"] < 300):
            st = dict(_CACHE_LIS["data"])
        else:
            _cwd_l = os.getcwd()
            if os.path.exists(rd): os.chdir(rd)
            try:
                st = lisensi.cek_status_lisensi_ui()
            except Exception as e_lis:
                st = {"lis_status": "UNLICENSED", "lis_msg": f"Gagal verifikasi lisensi: {e_lis}", "dev_id": lisensi.dapatkan_device_id(), "admin": "@petong"}
            finally:
                os.chdir(_cwd_l)
            if isinstance(st, dict) and st.get("lis_status") in ("OK", "MAINT", "UNLICENSED", "EXPIRED"):
                _CACHE_LIS["data"] = dict(st)
                _CACHE_LIS["ts"] = now_l
            elif not isinstance(st, dict):
                st = {"lis_status": "UNLICENSED", "lis_msg": "Masukkan kode lisensi / voucher.", "dev_id": lisensi.dapatkan_device_id(), "admin": "@petong"}
        st.setdefault("lis_status", "OK")
        st.setdefault("lis_msg", "Mode Promo Aktif")
        st.setdefault("dev_id", lisensi.dapatkan_device_id())
        st.setdefault("admin", "@petong")
        cfg_p = os.path.join(rd, "config.json")
        cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        tkn_p = os.path.join(rd, "tokens.txt") if os.path.exists(os.path.join(rd, "tokens.txt")) else os.path.join(rd, "token.txt")
        tkns = [x.strip() for x in open(tkn_p, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tkn_p) else []
        def _ada_isi_pesan(rel_f):
            if not rel_f: return False
            rel_norm = rel_f.replace("/", os.sep)
            fp_m = os.path.join(rd, "pesan", rel_norm)
            if not os.path.isfile(fp_m):
                fp_m = os.path.join(rd, rel_norm)
            if not os.path.isfile(fp_m): return False
            try:
                for _ln in open(fp_m, encoding="utf-8", errors="ignore"):
                    _st = _ln.strip()
                    if _st and not _st.upper().startswith(("CHANNEL_ID=", "CID=", "JEDA=", "TOKEN=")):
                        return True
            except Exception: pass
            return False
        ch_siap = sum(1 for k, v in cfg.get("channels", {}).items() if isinstance(v, dict) and str(k).split(":")[0].isdigit() and _ada_isi_pesan(v.get("file", "")))
        try:
            import time as _tm
            from bg_state import BG_STATE
            ch_live = BG_STATE.get("channel_configs", {})
            cfg["autopost_aktif"] = bool(BG_STATE.get("aktif", False))
            if ch_live:
                now_t = _tm.time()
                st_tk = BG_STATE.get("stats_token", {})
                tk_info = " | ".join([f"T#{k:02d}:{'MATI' if v.get('invalid') else str(v.get('ok',0))+'OK'}" for k, v in sorted(st_tk.items())])
                baris = [f"⚡ ANTREAN AUTO-POST ({len(ch_live)} CH)"]
                if tk_info:
                    baris.append(f"🔑 {tk_info}")
                baris.append("──────────────────────────────────")
                urut_ch = sorted(ch_live.items(), key=lambda x: max(x[1].get("waktu_kirim_berikutnya", 0), x[1].get("waktu_limit_dc", 0)))
                aktif_line = ""
                terkirim_cnt = 0
                for idx_c, (_cid, _inf) in enumerate(urut_ch, 1):
                    nm = _inf.get("nama_file", "").replace(".txt", "")[:15]
                    tk_n = int(_inf.get("nomor_token", 1))
                    st_c = _inf.get("status", "siap")
                    sisa = max(0, int(max(_inf.get("waktu_kirim_berikutnya", 0), _inf.get("waktu_limit_dc", 0)) - now_t))
                    if sisa > 0 and st_c != "gagal":
                        terkirim_cnt += 1
                    if st_c == "proses":
                        ket = "▶ KIRIM..."
                        aktif_line = f"🎯 ({idx_c}/{len(urut_ch)}) {nm} [T#{tk_n:02d}]\n▶ Sedang mengirim pesan..."
                    elif sisa > 0:
                        st_ik = "✅" if st_c in ("sukses", "terkirim", "ok") else ("⚠️" if st_c in ("limit", "slowmode") else ("❌" if st_c == "gagal" else "✅"))
                        ket = f"⏳ {sisa//3600:02d}:{(sisa%3600)//60:02d}:{sisa%60:02d} {st_ik}"
                    elif st_c == "gagal":
                        ket = "✖ Gagal"
                    else:
                        ket = "✔ Siap"
                    baris.append(f"[T#{tk_n:02d}] {nm:<15} | {ket}")
                if not aktif_line:
                    siap_list = [x[1] for x in urut_ch if x[1].get("status") != "gagal" and max(x[1].get("waktu_kirim_berikutnya", 0), x[1].get("waktu_limit_dc", 0)) <= now_t]
                    if siap_list:
                        nxt = siap_list[0]
                        nm_nxt = nxt.get("nama_file", "").replace(".txt", "")[:18]
                        aktif_line = f"🎯 ({terkirim_cnt}/{len(urut_ch)}) Berikutnya: {nm_nxt}\n⏳ Menunggu jeda antar-channel..."
                    else:
                        aktif_line = f"⏳ ({terkirim_cnt}/{len(urut_ch)}) Semua channel menunggu jeda..."
                baris.append("──────────────────────────────────")
                baris.append(aktif_line)
                logs = "\n".join(baris)
            else:
                logs = f"[READY] Sistem Petong DC v{_get_ota_local_ver()} siap digunakan."
        except Exception:
            logs = f"[READY] Sistem Petong DC v{_get_ota_local_ver()} siap digunakan."
        gagal_list, log_data = [], None
        try:
            import time as _tm2
            from bg_state import BG_STATE as _BGS
            ch_l = _BGS.get("channel_configs", {})
            if ch_l:
                now_2 = _tm2.time()
                urut_2 = sorted(ch_l.items(), key=lambda x: max(x[1].get("waktu_kirim_berikutnya", 0), x[1].get("waktu_limit_dc", 0)))
                items_l, aktif_msg, done_cnt = [], "", 0
                for idx_2, (_c2, _i2) in enumerate(urut_2, 1):
                    nm2 = _i2.get("nama_file", "").replace(".txt", "")
                    tk2 = int(_i2.get("nomor_token", 1))
                    st2 = _i2.get("status", "siap"); lst2 = _i2.get("last_st", "")
                    err2 = _i2.get("pesan_error") or _i2.get("error") or _i2.get("ket_gagal") or ""
                    w_file2 = float(_i2.get("waktu_kirim_berikutnya", 0))
                    w_dc2 = float(_i2.get("waktu_limit_dc", 0))
                    sisa2 = max(0, int(max(w_file2, w_dc2) - now_2))
                    j_tipe2 = "dc" if (w_dc2 > now_2 and w_dc2 >= w_file2) else "file"
                    if sisa2 > 0 and st2 != "gagal": done_cnt += 1
                    if st2 == "gagal" or err2:
                        gagal_list.append(f"❌ [T#{tk2:02d}] {nm2} ({_c2}) — {err2 or 'Gagal kirim / tidak ada akses'}")
                    if st2 == "proses":
                        aktif_msg = f"🎯 ({idx_2}/{len(urut_2)}) {nm2} [T#{tk2:02d}] • Sedang mengirim..."
                    srv2 = "01_" if ("01_" in str(_c2) or "01_" in str(_i2.get("file", "")) or "nemo" in str(_i2.get("server", "")).lower()) else ("02_" if ("02_" in str(_c2) or "02_" in str(_i2.get("file", "")) or "ihemo" in str(_i2.get("server", "")).lower()) else "")
                    items_l.append({"no": f"{idx_2:02d}", "tk": f"T#{tk2:02d}", "srv": srv2, "nama": nm2, "st": ("mati" if _i2.get("token_mati") else st2), "last_st": lst2, "sisa": sisa2, "j_tipe": j_tipe2, "is_next": (idx_2 == 1), "err": _i2.get("alasan_mati", err2)})
                if not aktif_msg:
                    siap_2 = [c for _, c in ch_l.items() if not c.get("token_mati") and max(c.get("waktu_kirim_berikutnya", 0), c.get("waktu_limit_dc", 0)) <= now_2]
                    siap_2.sort(key=lambda c: (0 if c.get("last_st") in ("limit", "gagal") else 1, c.get("last_ok_ts", 0)))
                    aktif_msg = f"🎯 ({done_cnt}/{len(urut_2)}) Berikutnya: {siap_2[0].get('nama_file','').replace('.txt','')}" if siap_2 else ("⛔ Semua token aktif mati / ter-skip!" if all(x[1].get("token_mati") for x in urut_2) else f"⏳ ({done_cnt}/{len(urut_2)}) Semua channel menunggu jeda...")
                st_tk2 = _BGS.get("stats_token", {})
                tk_badges = [{"tk": f"T#{k:02d}", "ok": v.get("ok", 0), "lmt": v.get("limit", 0), "mati": bool(v.get("invalid"))} for k, v in sorted(st_tk2.items())]
                jeda_sisa = max(0, int(_BGS.get("jeda_selesai", 0) - now_2))
                jeda_lbl = _BGS.get("jeda_label", "Menunggu jeda antar-channel") if jeda_sisa > 0 else ""
                k_prog = int(_BGS.get("kirim_prog", 0))
                k_ket = str(_BGS.get("kirim_ket", ""))
                k_ok = bool(_BGS.get("kirim_ok", True))
                log_data = {"total": len(urut_2), "done": done_cnt, "aktif_msg": aktif_msg, "jeda_sisa": jeda_sisa, "jeda_label": (_BGS.get("pesan_status") or jeda_lbl), "last_info": _BGS.get("last_info", ""), "kirim_prog": k_prog, "kirim_ket": k_ket, "kirim_ok": k_ok, "last_info": _BGS.get("last_info", ""), "tokens": tk_badges, "items": items_l}
            for fn_g in ("log_gagal.txt", "gagal.log", "error.log", "autopost.log"):
                fp_g = os.path.join(rd, fn_g)
                if os.path.exists(fp_g):
                    for ln_g in open(fp_g, encoding="utf-8", errors="ignore").read().splitlines()[-60:]:
                        if any(w in ln_g.lower() for w in ("gagal", "error", "401", "403", "404", "missing access")):
                            if ln_g.strip() not in gagal_list: gagal_list.append(ln_g.strip())
        except Exception:
            pass
        gagal_str = chr(10).join(gagal_list[-25:]) if gagal_list else "Tidak ada catatan gagal saat ini."
        st.update({"ok": True, "jml_token": len(tkns), "jml_ch": ch_siap, "aktif": bool(_BGS.get("aktif", False)), "logs": logs, "log_data": log_data, "gagal": gagal_str, "cfg": cfg, "tokens_raw": chr(10).join(tkns)})
        return st

    def _ambil_status_web_lama():
        rd = _get_rd()
        cwd_asli = os.getcwd()
        if os.path.exists(rd): os.chdir(rd)
        try: st = lisensi.cek_status_lisensi_ui()
        except Exception as e: st = {"lis_status": "ERR", "lis_msg": str(e), "dev_id": lisensi.dapatkan_device_id(), "admin": "@petong"}
        finally: os.chdir(cwd_asli)
        _p_cache_lis = os.path.join(rd, "lisensi_promo_cache.json")
        if isinstance(st, dict) and st.get("lis_status") == "OK":
            try:
                import time as _tc_lis
                json.dump({"ts": _tc_lis.time(), "data": st}, open(_p_cache_lis, "w", encoding="utf-8"))
            except Exception: pass
        elif os.path.exists(_p_cache_lis):
            try:
                import time as _tc_lis
                _c_lis = json.load(open(_p_cache_lis, encoding="utf-8"))
                if (_tc_lis.time() - float(_c_lis.get("ts", 0))) < 21600 and isinstance(_c_lis.get("data"), dict): st = _c_lis["data"]
            except Exception: pass
        if not isinstance(st, dict): st = {}
        st.setdefault("lis_status", "OK")
        if not st.get("lis_msg") or st.get("lis_msg") == "Aktif":
            sisa_txt = st.get("sisa") or st.get("sisa_hari") or st.get("masa_aktif") or ""
            if not sisa_txt:
                for fn in ("lisensi_aktif.json", "data_user_lisensi.json"):
                    fp = os.path.join(rd, fn)
                    if os.path.exists(fp):
                        try:
                            dj = json.load(open(fp, encoding="utf-8"))
                            exp = dj.get("expired") or dj.get("exp") or dj.get("berakhir") or dj.get("tanggal_expired")
                            if exp:
                                import datetime
                                if isinstance(exp, (int, float)):
                                    sisa_h = max(0, int((exp - datetime.datetime.now().timestamp()) // 86400))
                                    sisa_txt = f"{sisa_h} Hari"
                                else:
                                    dt_exp = datetime.datetime.fromisoformat(str(exp).replace("Z","").split("+")[0][:19])
                                    sisa_h = max(0, (dt_exp - datetime.datetime.now()).days)
                                    sisa_txt = f"{sisa_h} Hari ({str(exp)[:10]})"
                                break
                        except Exception: pass
            st["lis_msg"] = sisa_txt if sisa_txt else "Aktif"
        st.setdefault("dev_id", lisensi.dapatkan_device_id()); st.setdefault("admin", "@petong")
        cfg_p = os.path.join(rd, "config.json")
        cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        tkn_p = (os.path.join(rd, "token.txt") if os.path.exists(os.path.join(rd, "token.txt")) else (os.path.join(rd, "token.txt") if os.path.exists(os.path.join(rd, "token.txt")) else os.path.join(rd, "tokens.txt")))
        tkns = [x.strip() for x in open(tkn_p, encoding="utf-8").read().splitlines() if x.strip()] if os.path.exists(tkn_p) else []
        map_cfg = {v_c["file"].replace(chr(92), "/"): k_c.partition(":")[0] for k_c, v_c in cfg.get("channels", {}).items() if isinstance(v_c, dict) and v_c.get("file")}
        ch_siap = 0
        for fp in glob.glob(os.path.join(rd, "**", "*.txt"), recursive=True):
            rel = os.path.relpath(fp, rd).replace(chr(92), "/")
            if rel.startswith(("01_", "02_", "pesan/01_", "pesan/02_")):
                raw = open(fp, encoding="utf-8", errors="ignore").read().strip()
                if map_cfg.get(rel) or any(ln.strip().upper().startswith(("CHANNEL_ID=", "CID=")) and ln.split("=",1)[1].strip() for ln in raw.splitlines()):
                    ch_siap += 1
        log_p = os.path.join(rd, "autopost.log")
        logs = open(log_p, encoding="utf-8", errors="ignore").read()[-3000:] if os.path.exists(log_p) else "[READY] Sistem Petong DC siap digunakan."
        gagal_list, log_data = [], None
        try:
            import time as _tm2
            from bg_state import BG_STATE as _BGS
            ch_l = _BGS.get("channel_configs", {})
            if ch_l:
                now_2 = _tm2.time()
                urut_2 = sorted(ch_l.items(), key=lambda x: max(x[1].get("waktu_kirim_berikutnya", 0), x[1].get("waktu_limit_dc", 0)))
                items_l, aktif_msg, done_cnt = [], "", 0
                for idx_2, (_c2, _i2) in enumerate(urut_2, 1):
                    nm2 = _i2.get("nama_file", "").replace(".txt", "")
                    tk2 = int(_i2.get("nomor_token", 1))
                    st2 = _i2.get("status", "siap"); lst2 = _i2.get("last_st", "")
                    err2 = _i2.get("pesan_error") or _i2.get("error") or _i2.get("ket_gagal") or ""
                    sisa2 = max(0, int(max(_i2.get("waktu_kirim_berikutnya", 0), _i2.get("waktu_limit_dc", 0)) - now_2))
                    if sisa2 > 0 and st2 != "gagal": done_cnt += 1
                    if st2 == "gagal" or err2:
                        gagal_list.append(f"❌ [T#{tk2:02d}] {nm2} ({_c2}) — {err2 or 'Gagal kirim / tidak ada akses'}")
                    if st2 == "proses":
                        aktif_msg = f"🎯 ({idx_2}/{len(urut_2)}) {nm2} [T#{tk2:02d}] • Sedang mengirim..."
                    items_l.append({"tk": f"T#{tk2:02d}", "nama": nm2, "st": st2, "last_st": lst2, "sisa": sisa2, "err": err2})
                if not aktif_msg:
                    siap_2 = [c for _, c in ch_l.items() if not c.get("token_mati") and max(c.get("waktu_kirim_berikutnya", 0), c.get("waktu_limit_dc", 0)) <= now_2]
                    siap_2.sort(key=lambda c: (0 if c.get("last_st") in ("limit", "gagal") else 1, c.get("last_ok_ts", 0)))
                    aktif_msg = f"🎯 ({done_cnt}/{len(urut_2)}) Berikutnya: {siap_2[0].get('nama_file','').replace('.txt','')}" if siap_2 else ("⛔ Semua token aktif mati / ter-skip!" if all(x[1].get("token_mati") for x in urut_2) else f"⏳ ({done_cnt}/{len(urut_2)}) Semua channel menunggu jeda...")
                st_tk2 = _BGS.get("stats_token", {})
                tk_badges = [{"tk": f"T#{k:02d}", "ok": v.get("ok", 0), "lmt": v.get("limit", 0), "mati": bool(v.get("invalid"))} for k, v in sorted(st_tk2.items())]
                log_data = {"total": len(urut_2), "done": done_cnt, "aktif_msg": aktif_msg, "last_info": _BGS.get("last_info", ""), "tokens": tk_badges, "items": items_l}
            for fn_g in ("log_gagal.txt", "gagal.log", "error.log", "autopost.log"):
                fp_g = os.path.join(rd, fn_g)
                if os.path.exists(fp_g):
                    for ln_g in open(fp_g, encoding="utf-8", errors="ignore").read().splitlines()[-60:]:
                        if any(w in ln_g.lower() for w in ("gagal", "error", "401", "403", "404", "missing access")):
                            if ln_g.strip() not in gagal_list: gagal_list.append(ln_g.strip())
        except Exception:
            pass
        gagal_str = chr(10).join(gagal_list[-25:]) if gagal_list else "Tidak ada catatan gagal saat ini."
        st.update({"ok": True, "jml_token": len(tkns), "jml_ch": ch_siap, "aktif": bool(cfg.get("autopost_aktif", False)), "logs": logs, "log_data": log_data, "gagal": gagal_str, "cfg": cfg, "tokens_raw": chr(10).join(tkns)})
        return st

    def _proses_api(path, body_str):
        rd = _get_rd()
        if path == "/api/list_pesan":
            scan_dir = os.path.join(rd, "pesan") if os.path.isdir(os.path.join(rd, "pesan")) else rd
            files = [
                os.path.relpath(fp, scan_dir).replace(chr(92), "/")
                for fp in sorted(glob.glob(os.path.join(scan_dir, "**", "*.txt"), recursive=True))
                if os.path.relpath(fp, scan_dir).replace(chr(92), "/").startswith(("01_", "02_"))
                and "/backup/" not in "/" + os.path.relpath(fp, scan_dir).replace(chr(92), "/")
                and ".vcr_sandbox" not in os.path.relpath(fp, scan_dir)
            ]
            return {"ok": True, "files": files}
        if path == "/api/baca_pesan":
            d = json.loads(body_str) if body_str else {}
            rel = (d.get("file") or d.get("path") or "").strip()
            fp = os.path.join(rd, "pesan", rel) if os.path.isfile(os.path.join(rd, "pesan", rel)) else os.path.join(rd, rel)
            if not rel or not os.path.exists(fp): return {"ok": False, "msg": "File tidak ditemukan"}
            raw = open(fp, encoding="utf-8", errors="ignore").read()
            cid, jeda, tkn, msg = "", "0", "1", []
            for ln in raw.splitlines():
                s = ln.strip()
                if s.upper().startswith(("CHANNEL_ID=", "CID=")): cid = s.split("=", 1)[1].strip()
                elif s.upper().startswith("JEDA="): jeda = s.split("=", 1)[1].strip()
                elif s.upper().startswith("TOKEN="): tkn = s.split("=", 1)[1].strip()
                else: msg.append(ln)
            cfg_p = os.path.join(rd, "config.json")
            if os.path.exists(cfg_p):
                try:
                    cfg_d = json.load(open(cfg_p, encoding="utf-8"))
                    for k_c, v_c in cfg_d.get("channels", {}).items():
                        if isinstance(v_c, dict) and v_c.get("file", "").replace(chr(92), "/") == rel:
                            if not cid: cid = k_c.partition(":")[0]
                            if jeda == "0" and v_c.get("jeda"): jeda = str(v_c.get("jeda"))
                            tk_v = v_c.get("token_ke")
                            if tkn == "1" and tk_v: tkn = ",".join(map(str, tk_v)) if isinstance(tk_v, list) else str(tk_v)
                            break
                except Exception: pass
            return {"ok": True, "cid": cid, "jeda": jeda, "token_ke": tkn, "isi": chr(10).join(msg).strip()}
        if path.startswith("/api/status") and not path.startswith("/api/status_"): return _ambil_status_web()
        if path == "/api/toggle_srv_permanen":
            rd = _get_rd()
            p_st = os.path.join(rd, "saklar_status.json")
            st_s = json.load(open(p_st, encoding="utf-8")) if os.path.exists(p_st) else {"nemo_aktif": True, "ihemo_aktif": True, "sniper_aktif": False}
            cp = os.path.join(rd, "config.json")
            cfg = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
            b_low = (body_str or "").lower()
            if "nemo" in b_low or "01_" in b_low:
                st_s["nemo_aktif"] = not bool(st_s.get("nemo_aktif", True))
                cfg["server_aktif_nemo"] = st_s["nemo_aktif"]
                json.dump(st_s, open(p_st, "w", encoding="utf-8"), indent=2)
                json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
                return {"ok": True, "aktif": st_s["nemo_aktif"], "nemo_aktif": st_s["nemo_aktif"], "ihemo_aktif": st_s.get("ihemo_aktif", True), "msg": f"Saklar Nemo: {'ON' if st_s['nemo_aktif'] else 'OFF'}"}
            elif "ihemo" in b_low or "02_" in b_low:
                st_s["ihemo_aktif"] = not bool(st_s.get("ihemo_aktif", True))
                cfg["server_aktif_ihemo"] = st_s["ihemo_aktif"]
                json.dump(st_s, open(p_st, "w", encoding="utf-8"), indent=2)
                json.dump(cfg, open(cp, "w", encoding="utf-8"), indent=2)
                return {"ok": True, "aktif": st_s["ihemo_aktif"], "nemo_aktif": st_s.get("nemo_aktif", True), "ihemo_aktif": st_s["ihemo_aktif"], "msg": f"Saklar iHemo: {'ON' if st_s['ihemo_aktif'] else 'OFF'}"}
            return {"ok": False, "msg": f"Server tidak dikenali: {body_str}"}
        if path == "/api/pilih_zip_android":
            try:
                from android import activity as _kivy_act
                from jnius import autoclass
                import tempfile
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Intent = autoclass("android.content.Intent")
                act = PythonActivity.mActivity
                ev_pick = threading.Event()
                res_pick = {"path": "", "nama": "", "size_kb": 0, "err": ""}

                def _on_pick_zip_res(req_c, res_c, intent_d):
                    if req_c != 9192:
                        return
                    try:
                        _kivy_act.unbind(on_activity_result=_on_pick_zip_res)
                    except Exception:
                        pass
                    try:
                        if res_c == -1 and intent_d is not None and intent_d.getData() is not None:
                            uri = intent_d.getData()
                            cr = act.getContentResolver()
                            inp_s = cr.openInputStream(uri)
                            tmp_z = os.path.join(tempfile.gettempdir(), "saf_restore_pending.zip")
                            buf = bytearray(8192)
                            total_b = 0
                            with open(tmp_z, "wb") as fw:
                                while True:
                                    n_b = inp_s.read(buf)
                                    if n_b <= 0:
                                        break
                                    fw.write(bytes(buf[:n_b]))
                                    total_b += n_b
                            inp_s.close()
                            nama_f = "backup.zip"
                            try:
                                cur = cr.query(uri, None, None, None, None)
                                if cur is not None:
                                    if cur.moveToFirst():
                                        idx = cur.getColumnIndex("_display_name")
                                        if idx >= 0:
                                            nama_f = str(cur.getString(idx))
                                    cur.close()
                            except Exception:
                                nama_f = str(uri.getLastPathSegment() or "backup.zip").split("/")[-1]
                            res_pick["path"] = tmp_z
                            res_pick["nama"] = nama_f
                            res_pick["size_kb"] = max(1, round(total_b / 1024))
                        else:
                            res_pick["err"] = "Batal memilih file."
                    except Exception as ex_s:
                        res_pick["err"] = str(ex_s)
                    ev_pick.set()

                _kivy_act.unbind(on_activity_result=_on_pick_zip_res)
                _kivy_act.bind(on_activity_result=_on_pick_zip_res)
                from android.runnable import run_on_ui_thread as _ui_run
                @_ui_run
                def _launch_picker_ui():
                    try:
                        it = Intent(Intent.ACTION_OPEN_DOCUMENT)
                        it.addCategory(Intent.CATEGORY_OPENABLE)
                        it.setType("*/*")
                        act.startActivityForResult(it, 9192)
                    except Exception:
                        try:
                            it2 = Intent(Intent.ACTION_GET_CONTENT)
                            it2.addCategory(Intent.CATEGORY_OPENABLE)
                            it2.setType("*/*")
                            act.startActivityForResult(Intent.createChooser(it2, "Pilih File Backup .ZIP"), 9192)
                        except Exception as ex_ui:
                            res_pick["err"] = f"UI Intent Error: {ex_ui}"
                            ev_pick.set()
                _launch_picker_ui()
                if not ev_pick.wait(timeout=120):
                    try:
                        _kivy_act.unbind(on_activity_result=_on_pick_zip_res)
                    except Exception:
                        pass
                    return {"ok": False, "msg": "Waktu pemilihan file habis."}
                if not res_pick["path"]:
                    return {"ok": False, "msg": res_pick["err"] or "Tidak ada file dipilih."}
                return {"ok": True, "path": res_pick["path"], "nama": res_pick["nama"], "size_kb": res_pick["size_kb"]}
            except Exception as e_saf:
                return {"ok": False, "no_android": True, "msg": str(e_saf)}
        if path in ("/api/aktivasi", "/api/aktivasi_lisensi", "/api/perpanjang_lisensi"):
            d = json.loads(body_str) if body_str else {}
            tkn = (d.get("token") or d.get("kode") or d.get("voucher") or "").strip()
            cwd_asli = os.getcwd()
            if os.path.exists(rd): os.chdir(rd)
            try: ok, msg = lisensi.aktivasi_token_ui(tkn)
            finally: os.chdir(cwd_asli)
            if ok: _CACHE_LIS["ts"] = 0.0; _CACHE_LIS["data"] = None
            return {"ok": bool(ok), "msg": str(msg)}
        res_sub = proses_api_submenu(path, body_str)
        if res_sub is not None: return res_sub
        res_eks = proses_api_ekstra_v2(path, body_str)
        if res_eks is not None: return res_eks
        return {"ok": False, "msg": f"Endpoint tidak dikenal: {path}"}

    class _HandlerAPK(BaseHTTPRequestHandler):
        def log_message(self, format, *args): pass
        def _kirim_json(self, data):
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers()
            try: self.wfile.write(json.dumps(data).encode("utf-8"))
            except (BrokenPipeError, ConnectionResetError): pass
        def do_GET(self):
            import glob
            if self.path.startswith("/api/donasi_qris"):
                import urllib.request, ssl, glob
                rd = _get_rd()
                cache_meta = os.path.join(rd, "donasi_qris_url.txt")
                qr_url = ""
                try:
                    qr_url = str(_ambil_status_web().get("donasi_qr_url") or "").strip()
                except Exception:
                    pass
                if qr_url and qr_url.startswith("http"):
                    saved_url = open(cache_meta, encoding="utf-8").read().strip() if os.path.exists(cache_meta) else ""
                    existing = glob.glob(os.path.join(rd, "donasi_qris_cache.*"))
                    need_dl = (saved_url != qr_url) or (not existing) or (os.path.getsize(existing[0]) < 500)
                    if need_dl:
                        for fp_old in existing + [cache_meta]:
                            if os.path.exists(fp_old):
                                try: os.remove(fp_old)
                                except Exception: pass
                        ext = os.path.splitext(qr_url.split("?")[0].lower())[1]
                        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
                            ext = ".png"
                        target_fp = os.path.join(rd, "donasi_qris_cache" + ext)
                        try:
                            ctx = ssl._create_unverified_context()
                            req = urllib.request.Request(qr_url, headers={"User-Agent": "Mozilla/5.0"})
                            with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
                                data_dl = resp.read()
                            if data_dl and len(data_dl) > 500:
                                with open(target_fp + ".tmp", "wb") as fa: fa.write(data_dl)
                                os.replace(target_fp + ".tmp", target_fp)
                                with open(cache_meta, "w", encoding="utf-8") as fm: fm.write(qr_url)
                        except Exception:
                            pass
                else:
                    for fp_old in glob.glob(os.path.join(rd, "donasi_qris_cache.*")) + [cache_meta]:
                        if os.path.exists(fp_old):
                            try: os.remove(fp_old)
                            except Exception: pass
                existing = glob.glob(os.path.join(rd, "donasi_qris_cache.*"))
                if existing and os.path.getsize(existing[0]) > 500:
                    fp = existing[0]
                    ext = os.path.splitext(fp)[1].lower()
                    ctype = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(ext, "image/png")
                    data_q = open(fp, "rb").read()
                    self.send_response(200)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(data_q)))
                    self.send_header("Cache-Control", "public, max-age=86400")
                    self.end_headers()
                    self.wfile.write(data_q)
                    return
                self.send_response(404); self.end_headers(); return
            if self.path.startswith("/api/maint_bgm"):
                import urllib.request, ssl
                rd = _get_rd()
                os.makedirs(rd, exist_ok=True)
                c_mp3 = os.path.join(rd, "maint_bgm_cache.mp3")
                c_url = os.path.join(rd, "maint_bgm_url.txt")
                t_url = "https://raw.githubusercontent.com/Jayzer-Cyber/Petong-dc-releases/main/maint_bgm.mp3"
                try:
                    st_m = _ambil_status_web()
                    u_s = str(st_m.get("maint_bgm") or st_m.get("maint_bgm_url") or "").strip()
                    if u_s.startswith("http"):
                        t_url = u_s
                except Exception:
                    pass
                if "/Auto-Post-Chanel-DC/" in t_url:
                    t_url = t_url.replace("/Auto-Post-Chanel-DC/", "/Petong-dc-releases/")
                s_u = open(c_url, "r", encoding="utf-8").read().strip() if os.path.exists(c_url) else ""
                if (not os.path.exists(c_mp3)) or os.path.getsize(c_mp3) < 2000 or s_u != t_url:
                    try:
                        sep = "&t=" if "?" in t_url else "?t="
                        req = urllib.request.Request(t_url + sep + str(int(__import__("time").time())), headers={"User-Agent": "Mozilla/5.0"})
                        ctx = ssl._create_unverified_context()
                        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
                            raw_dl = resp.read()
                        if raw_dl and len(raw_dl) > 2000:
                            with open(c_mp3 + ".tmp", "wb") as fm:
                                fm.write(raw_dl); fm.flush(); os.fsync(fm.fileno())
                            os.replace(c_mp3 + ".tmp", c_mp3)
                            with open(c_url, "w", encoding="utf-8") as fu:
                                fu.write(t_url)
                    except Exception:
                        pass
                if os.path.exists(c_mp3) and os.path.getsize(c_mp3) > 2000:
                    data_m = open(c_mp3, "rb").read()
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/mpeg")
                    self.send_header("Content-Length", str(len(data_m)))
                    self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
                    self.end_headers()
                    self.wfile.write(data_m)
                    return
                self.send_response(404); self.end_headers(); return
            if self.path.startswith("/api/tema_bgm"):
                import urllib.request, ssl, glob
                rd = _get_rd()
                app_dir = os.path.dirname(os.path.abspath(__file__))
                cache_meta = os.path.join(rd, "tema_bgm_url.txt")
                bgm_url = ""
                try:
                    st_web = _ambil_status_web()
                    bgm_url = str(st_web.get("tema_bgm_url") or "").strip()
                except Exception:
                    pass
                if bgm_url and bgm_url.startswith("http"):
                    saved_url = open(cache_meta, encoding="utf-8").read().strip() if os.path.exists(cache_meta) else ""
                    existing_bgm = glob.glob(os.path.join(rd, "tema_bgm_cache.*"))
                    if saved_url != bgm_url or not existing_bgm or os.path.getsize(existing_bgm[0]) < 1000:
                        for fp_old in existing_bgm + [cache_meta]:
                            if os.path.exists(fp_old):
                                try: os.remove(fp_old)
                                except Exception: pass
                        try:
                            ext_u = os.path.splitext(bgm_url.split("?")[0])[1].lower()
                            if ext_u not in (".mp3", ".m4a", ".wav", ".ogg"):
                                ext_u = ".mp3"
                            target_cache = os.path.join(rd, f"tema_bgm_cache{ext_u}")
                            ctx = ssl._create_unverified_context()
                            req = urllib.request.Request(bgm_url, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
                            with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
                                data_dl = resp.read()
                            if data_dl and len(data_dl) > 1000:
                                with open(target_cache + ".tmp", "wb") as fa: fa.write(data_dl)
                                os.replace(target_cache + ".tmp", target_cache)
                                with open(cache_meta, "w", encoding="utf-8") as fm: fm.write(bgm_url)
                        except Exception:
                            pass
                else:
                    for fp_old in glob.glob(os.path.join(rd, "tema_bgm_cache.*")) + [cache_meta]:
                        if os.path.exists(fp_old):
                            try: os.remove(fp_old)
                            except Exception: pass
                kandidat = glob.glob(os.path.join(rd, "tema_bgm_cache.*")) + [os.path.join(rd, "bgm_tema.mp3"), os.path.join(app_dir, "bgm_tema.mp3")]
                for fp in kandidat:
                    if os.path.exists(fp) and os.path.getsize(fp) > 1000:
                        ext_f = os.path.splitext(fp)[1].lower()
                        ctype = {".m4a": "audio/mp4", ".wav": "audio/wav", ".ogg": "audio/ogg"}.get(ext_f, "audio/mpeg")
                        data_mp3 = open(fp, "rb").read()
                        self.send_response(200)
                        self.send_header("Content-Type", ctype)
                        self.send_header("Content-Length", str(len(data_mp3)))
                        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
                        self.end_headers()
                        self.wfile.write(data_mp3)
                        return
                self.send_response(404); self.end_headers(); return
            if self.path.startswith("/api/status") and not self.path.startswith("/api/status_"):
                self._kirim_json(_ambil_status_web()); return
            if self.path == "/api/status_semua_pesan":
                rd = _get_rd() if os.path.exists(_get_rd()) else "."
                cfg_p = os.path.join(rd, "config.json")
                cfg_d = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
                map_cfg = {v_c["file"].replace(chr(92), "/"): k_c.partition(":")[0] for k_c, v_c in cfg_d.get("channels", {}).items() if isinstance(v_c, dict) and v_c.get("file")}
                scan_dir = os.path.join(rd, "pesan") if os.path.isdir(os.path.join(rd, "pesan")) else rd
                res, h, k, mr = {}, 0, 0, 0
                for fp in glob.glob(os.path.join(scan_dir, "**", "*.txt"), recursive=True):
                    rel = os.path.relpath(fp, scan_dir).replace(chr(92), "/")
                    if not (rel.startswith("01_") or rel.startswith("02_")) or "/backup/" in f"/{rel}" or ".vcr_sandbox" in rel or "/pesan/" in f"/{rel}": continue
                    raw = open(fp, encoding="utf-8", errors="ignore").read()
                    cid, msg = map_cfg.get(rel, ""), []
                    for ln in raw.splitlines():
                        s = ln.strip()
                        if s.upper().startswith(("CHANNEL_ID=", "CID=")): cid = s.split("=", 1)[1].strip()
                        elif not s.upper().startswith(("JEDA=", "TOKEN=")): msg.append(ln)
                    m_txt = chr(10).join(msg).strip()
                    st = "hijau" if (cid and m_txt) else ("kuning" if cid else "merah")
                    if st == "hijau": h += 1
                    elif st == "kuning": k += 1
                    else: mr += 1
                    res[rel] = {"status": st, "cid": cid, "pesan": m_txt}
                self._kirim_json({"ok": True, "files": res, "hijau": h, "kuning": k, "merah": mr}); return
            if self.path == "/api/status_saklar":
                p_st = os.path.join(_get_rd(), "saklar_status.json")
                st = json.load(open(p_st, encoding="utf-8")) if os.path.exists(p_st) else {"nemo_aktif": True, "ihemo_aktif": True, "sniper_aktif": False}
                self._kirim_json({"ok": True, "nemo_aktif": bool(st.get("nemo_aktif", True)), "ihemo_aktif": bool(st.get("ihemo_aktif", True)), "sniper_aktif": bool(st.get("sniper_aktif", False))}); return
            if self.path.startswith("/api/tema_video"):
                import urllib.request, ssl
                rd = _get_rd()
                cache_mp4 = os.path.join(rd, "tema_video_cache.mp4")
                cache_meta = os.path.join(rd, "tema_video_url.txt")
                vid_url = ""
                try:
                    vid_url = str(_ambil_status_web().get("tema_video_url") or "").strip()
                except Exception:
                    pass
                if not vid_url or not vid_url.startswith("http") or "youtu" in vid_url.lower():
                    for fp_c in (cache_mp4, cache_meta):
                        if os.path.exists(fp_c):
                            try: os.remove(fp_c)
                            except Exception: pass
                    self.send_response(404); self.end_headers(); return
                saved_url = open(cache_meta, encoding="utf-8").read().strip() if os.path.exists(cache_meta) else ""
                if saved_url != vid_url or not os.path.exists(cache_mp4) or os.path.getsize(cache_mp4) < 1024:
                    for fp_c in (cache_mp4, cache_meta):
                        if os.path.exists(fp_c):
                            try: os.remove(fp_c)
                            except Exception: pass
                    try:
                        ctx = ssl._create_unverified_context()
                        req = urllib.request.Request(vid_url, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
                            data_v = resp.read()
                        if data_v and len(data_v) > 1024:
                            with open(cache_mp4 + ".tmp", "wb") as fv: fv.write(data_v)
                            os.replace(cache_mp4 + ".tmp", cache_mp4)
                            with open(cache_meta, "w", encoding="utf-8") as fm: fm.write(vid_url)
                    except Exception:
                        pass
                if os.path.exists(cache_mp4) and os.path.getsize(cache_mp4) > 1024:
                    data_out = open(cache_mp4, "rb").read()
                    total_len = len(data_out)
                    _ext_m = os.path.splitext(vid_url.split("?")[0].lower())[1]
                    _mime_m = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".webm": "video/webm"}.get(_ext_m, "video/mp4")
                    rng = self.headers.get("Range")
                    if rng and rng.startswith("bytes="):
                        try:
                            parts = rng.replace("bytes=", "").split("-")
                            start = int(parts[0]) if parts[0] else 0
                            end = int(parts[1]) if len(parts) > 1 and parts[1] else total_len - 1
                            end = min(end, total_len - 1)
                            chunk = data_out[start:end + 1]
                            self.send_response(206)
                            self.send_header("Content-Type", _mime_m)
                            self.send_header("Accept-Ranges", "bytes")
                            self.send_header("Content-Range", f"bytes {start}-{end}/{total_len}")
                            self.send_header("Content-Length", str(len(chunk)))
                            self.send_header("Cache-Control", "public, max-age=300")
                            self.end_headers()
                            try: self.wfile.write(chunk)
                            except (BrokenPipeError, ConnectionResetError): pass
                            return
                        except Exception:
                            pass
                    self.send_response(200)
                    self.send_header("Content-Type", _mime_m)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", str(total_len))
                    self.send_header("Cache-Control", "public, max-age=300")
                    self.end_headers()
                    try: self.wfile.write(data_out)
                    except (BrokenPipeError, ConnectionResetError): pass
                    return
                self.send_response(404); self.end_headers(); return
            if self.path.startswith("/api/ota_cek"):
                self._kirim_json(_cek_ota_update()); return
            if self.path == "/api/download_panduan":
                for p in (os.path.join(_get_rd(), "PANDUAN_PENGGUNA_PETONG_DC.txt"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "PANDUAN_PENGGUNA_PETONG_DC.txt")):
                    if os.path.exists(p):
                        data = open(p, "rb").read()
                        self.send_response(200)
                        self.send_header("Content-Type", "text/plain; charset=utf-8")
                        self.send_header("Content-Disposition", "attachment; filename=\"PANDUAN_PENGGUNA_PETONG_DC.txt\"")
                        self.end_headers()
                        self.wfile.write(data)
                        return
                self.send_response(404); self.end_headers(); self.wfile.write(b"File panduan tidak ditemukan"); return
            html = ambil_html_ui() if callable(ambil_html_ui) else str(ambil_html_ui)
            html = re.sub(r"PETONG DC v[0-9]+\.[0-9]+\.[0-9]+", f"PETONG DC v{_get_ota_local_ver()}", html)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(html.encode("utf-8"))
        def do_POST(self):
            panjang = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(panjang).decode("utf-8", errors="ignore") if panjang > 0 else ""
            if self.path == "/api/ota_install":
                self._kirim_json(_install_ota_update()); return
            if self.path == "/api/keluar":
                self._kirim_json({"ok": True})
                threading.Timer(0.3, lambda: os._exit(0)).start()
                return
            try: hasil = _proses_api(self.path, body)
            except Exception as e: hasil = {"ok": False, "msg": f"Server Error: {e}"}
            self._kirim_json(hasil)

    class _ServerReuse(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True
    def _mulai_server_lokal():
        srv = _ServerReuse(("127.0.0.1", PORT_LOKAL), _HandlerAPK)
        print(f"🌐 Uji Aplikasi Penuh di Chrome: http://127.0.0.1:{PORT_LOKAL} (CTRL+C tutup)", flush=True)
        if os.environ.get("PETONG_AUTO_OPEN_URL") == "1":
            try:
                import subprocess as _sp
                _sp.Popen(["termux-open-url", f"http://127.0.0.1:{PORT_LOKAL}"], stdout=_sp.DEVNULL, stderr=_sp.DEVNULL)
            except Exception:
                pass
        srv.serve_forever()

    if __name__ == "__main__":
        import traceback
        is_android = ("TERMUX_VERSION" not in os.environ) and (("ANDROID_ARGUMENT" in os.environ) or ("ANDROID_BOOTLOGO" in os.environ) or ("P4A_BOOTSTRAP" in os.environ) or os.path.exists("/system/bin/app_process"))
        if is_android:
            try:
                import time
                from kivy.app import App
                from kivy.clock import Clock
                from kivy.core.window import Window
                from kivy.uix.widget import Widget
                from jnius import autoclass, PythonJavaClass, java_method
                from android.runnable import run_on_ui_thread

                threading.Thread(target=_mulai_server_lokal, daemon=True).start()

                class _DialogClick(PythonJavaClass):
                    __javainterfaces__ = ["android/content/DialogInterface$OnClickListener"]
                    __javacontext__ = "app"
                    def __init__(self, cb):
                        super().__init__()
                        self.cb = cb
                    @java_method("(Landroid/content/DialogInterface;I)V")
                    def onClick(self, dialog, which):
                        self.cb()

                class PetongApp(App):
                    def build(self):
                        self.wv = None
                        self.last_back = 0.0
                        self._dlg_refs = []
                        Window.bind(on_keyboard=self._handle_back)
                        Clock.schedule_once(lambda dt: self._init_android(), 0.4)
                        return Widget()

                    def _init_android(self):
                        try:
                            mActivity = autoclass("org.kivy.android.PythonActivity").mActivity
                            srv = autoclass("com.petong.dc.ServicePetongservice")
                            srv.start(mActivity, "")
                        except Exception:
                            pass
                        self.buka_webview()

                    def _handle_back(self, window, key, *args):
                        if key == 27:
                            now = time.time()
                            if now - self.last_back <= 0.6:
                                self.last_back = 0.0
                                self._tampil_dialog_keluar()
                            else:
                                self.last_back = now
                                self._js_back()
                            return True
                        return False

                    @run_on_ui_thread
                    def _js_back(self):
                        if self.wv is not None:
                            js = "if(window.petongHandleBack){window.petongHandleBack();}else if(window.history.length>1){window.history.back();}"
                            self.wv.evaluateJavascript(js, None)

                    @run_on_ui_thread
                    def _tampil_dialog_keluar(self):
                        PythonActivity = autoclass("org.kivy.android.PythonActivity")
                        AlertDialogBuilder = autoclass("android.app.AlertDialog$Builder")
                        activity = PythonActivity.mActivity
                        builder = AlertDialogBuilder(activity)
                        builder.setTitle("Konfirmasi Keluar")
                        builder.setMessage("Apakah Anda yakin ingin keluar dari Petong DC?")
                        builder.setCancelable(True)
                        on_yes = _DialogClick(lambda: App.get_running_app().stop())
                        on_no = _DialogClick(lambda: None)
                        self._dlg_refs = [on_yes, on_no]
                        builder.setPositiveButton("Keluar", on_yes)
                        builder.setNegativeButton("Batal", on_no)
                        builder.show()

                    @run_on_ui_thread
                    def buka_webview(self):
                        try:
                            PythonActivity = autoclass("org.kivy.android.PythonActivity")
                            WebView = autoclass("android.webkit.WebView")
                            WebViewClient = autoclass("android.webkit.WebViewClient")
                            WebChromeClient = autoclass("android.webkit.WebChromeClient")
                            LayoutParams = autoclass("android.view.ViewGroup$LayoutParams")
                            activity = PythonActivity.mActivity
                            wv = WebView(activity)
                            ws = wv.getSettings()
                            ws.setJavaScriptEnabled(True)
                            ws.setDomStorageEnabled(True)
                            ws.setAllowFileAccess(True)
                            try:
                                ws.setMixedContentMode(0)
                            except Exception:
                                pass
                            wv.setWebViewClient(WebViewClient())
                            try:
                                from android import activity as _kivy_act
                                PetongWebChromeClient = autoclass("com.petong.dc.PetongWebChromeClient")
                                Uri = autoclass("android.net.Uri")
                                def _on_wv_upload_res(req_c, res_c, data_it):
                                    if req_c != 9195:
                                        return
                                    cb = PetongWebChromeClient.mUploadMessage
                                    PetongWebChromeClient.mUploadMessage = None
                                    if cb is None:
                                        return
                                    try:
                                        if res_c == -1 and data_it is not None and data_it.getData() is not None:
                                            cb.onReceiveValue([data_it.getData()])
                                            return
                                    except Exception:
                                        pass
                                    try:
                                        cb.onReceiveValue(None)
                                    except Exception:
                                        pass
                                _kivy_act.unbind(on_activity_result=_on_wv_upload_res)
                                _kivy_act.bind(on_activity_result=_on_wv_upload_res)
                                self._wv_chrome = PetongWebChromeClient()
                                wv.setWebChromeClient(self._wv_chrome)
                            except Exception:
                                wv.setWebChromeClient(WebChromeClient())
                            try:
                                class _WvKeyListener(PythonJavaClass):
                                    __javainterfaces__ = ["android/view/View$OnKeyListener"]
                                    __javacontext__ = "app"
                                    def __init__(self, app_ref):
                                        super().__init__()
                                        self.app_ref = app_ref
                                    @java_method("(Landroid/view/View;ILandroid/view/KeyEvent;)Z")
                                    def onKey(self, v, keyCode, event):
                                        if keyCode == 4:
                                            if event.getAction() == 1:
                                                self.app_ref._handle_back(None, 27)
                                            return True
                                        return False
                                wv.setFocusableInTouchMode(True)
                                wv.requestFocus()
                                self._wv_key_listener = _WvKeyListener(self)
                                wv.setOnKeyListener(self._wv_key_listener)
                            except Exception:
                                pass
                            wv.loadUrl(f"http://127.0.0.1:{PORT_LOKAL}")
                            activity.addContentView(wv, LayoutParams(-1, -1))
                            self.wv = wv
                        except Exception as e:
                            try:
                                open((os.makedirs("/sdcard/Download/PetongDC_Logs", exist_ok=True) or "/sdcard/Download/PetongDC_Logs/petong_crash.txt"), "w").write(traceback.format_exc())
                            except Exception:
                                pass

                PetongApp().run()
            except Exception:
                try:
                    open((os.makedirs("/sdcard/Download/PetongDC_Logs", exist_ok=True) or "/sdcard/Download/PetongDC_Logs/petong_crash.txt"), "w").write(traceback.format_exc())
                except Exception:
                    pass
        else:
            _mulai_server_lokal()
except Exception:
    err_msg = traceback.format_exc()
    for p_err in ((os.makedirs("/sdcard/Download/PetongDC_Logs", exist_ok=True) or "/sdcard/Download/PetongDC_Logs/petong_crash.txt"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "petong_crash.txt")):
        try:
            open(p_err, "w", encoding="utf-8").write(err_msg)
        except Exception:
            pass
    try:
        from kivy.app import App
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from kivy.core.clipboard import Clipboard
        from kivy.core.window import Window

        class CrashScreenApp(App):
            def build(self):
                Window.clearcolor = (0.08, 0.02, 0.02, 1)
                root = BoxLayout(orientation="vertical", padding=20, spacing=12)
                lbl_title = Label(
                    text="[b]TERJADI ERROR PADA PETONG DC[/b]",
                    markup=True,
                    size_hint_y=None,
                    height=70,
                    color=(1, 0.35, 0.35, 1),
                    font_size="18sp"
                )
                sv = ScrollView(size_hint=(1, 1))
                lbl_err = Label(
                    text=err_msg,
                    size_hint_y=None,
                    halign="left",
                    valign="top",
                    color=(1, 0.9, 0.9, 1),
                    font_size="12sp"
                )
                lbl_err.bind(width=lambda *x: lbl_err.setter("text_size")(lbl_err, (lbl_err.width - 20, None)))
                lbl_err.bind(texture_size=lambda *x: lbl_err.setter("height")(lbl_err, lbl_err.texture_size[1] + 20))
                sv.add_widget(lbl_err)

                btn_bar = BoxLayout(size_hint_y=None, height=90, spacing=12)
                btn_copy = Button(text="SALIN ERROR", background_color=(0.85, 0.2, 0.2, 1), bold=True)
                btn_copy.bind(on_release=lambda *x: (Clipboard.copy(err_msg), setattr(btn_copy, "text", "TERDISALIN!")))
                btn_exit = Button(text="TUTUP", background_color=(0.3, 0.3, 0.3, 1), bold=True)
                btn_exit.bind(on_release=lambda *x: self.stop())
                btn_bar.add_widget(btn_copy)
                btn_bar.add_widget(btn_exit)

                root.add_widget(lbl_title)
                root.add_widget(sv)
                root.add_widget(btn_bar)
                return root

        CrashScreenApp().run()
    except Exception:
        pass

try:
    from engine_autopost import *
except Exception:
    pass
