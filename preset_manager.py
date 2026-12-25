import json, os, re, shutil, time

def _rd_aktif():
    for d in [os.path.join(os.getcwd(), "petong_data"), os.getcwd(), os.path.expanduser("~/post-dc")]:
        if os.path.isdir(os.path.join(d, "pesan")) or os.path.exists(os.path.join(d, "config.json")):
            return d
    return os.getcwd()

def _bersih_nama(nama):
    s = re.sub(r"[^A-Za-z0-9_ -]", "", str(nama or "")).strip().replace(" ", "_")
    return s[:32] or f"Preset_{int(time.time())}"

def _atomik_json(path, data):
    tmp = f"{path}.tmp.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def _pisah_cid_teks(raw):
    lines = str(raw or "").splitlines()
    cid_line = ""
    body_lines = []
    for i, l in enumerate(lines):
        if i == 0 and l.strip().startswith("CHANNEL_ID="):
            cid_line = l.strip()
        else:
            body_lines.append(l)
    return cid_line, "\n".join(body_lines).strip()

def _gabung_cid_teks(cid_line, teks):
    t = str(teks or "").strip()
    if cid_line:
        return f"{cid_line}\n{t}\n" if t else f"{cid_line}\n"
    return t

def _hitung_siap(rd, cfg):
    chs = cfg.get("channels", {}) if isinstance(cfg.get("channels"), dict) else {}
    cnt = 0
    for k, v in chs.items():
        if not isinstance(v, dict) or ":" not in k:
            continue
        fp = os.path.join(rd, "pesan", v.get("file", ""))
        if os.path.isfile(fp):
            try:
                if _pisah_cid_teks(open(fp, encoding="utf-8").read())[1]:
                    cnt += 1
            except Exception:
                pass
    return cnt

def proses_preset(payload):
    rd = _rd_aktif()
    p_dir = os.path.join(rd, "presets")
    os.makedirs(p_dir, exist_ok=True)
    aksi = str(payload.get("aksi") or "list")
    cfg_p = os.path.join(rd, "config.json")
    psn_p = os.path.join(rd, "pesan")
    if aksi == "channels":
        cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        chs = cfg.get("channels", {}) if isinstance(cfg.get("channels"), dict) else {}
        file_to_key = {v.get("file", ""): k for k, v in chs.items() if isinstance(v, dict) and ":" in k}
        items = []
        seen_rel = set()
        if os.path.isdir(psn_p):
            for root, _, files in sorted(os.walk(psn_p)):
                for fn in sorted(files):
                    if not fn.endswith(".txt"):
                        continue
                    fp = os.path.join(root, fn)
                    rel = os.path.relpath(fp, psn_p).replace("\\", "/")
                    seen_rel.add(rel)
                    k = file_to_key.get(rel, f"0:{rel}")
                    _, isi = _pisah_cid_teks(open(fp, encoding="utf-8", errors="ignore").read())
                    srv = "Nemo" if rel.startswith("01_") else ("iHemo" if rel.startswith("02_") else "Lain")
                    j_val = chs.get(k, {}).get("jeda", 0)
                    items.append({"key": k, "srv": srv, "nama": fn[:-4], "siap": bool(isi), "teks": isi, "jeda": j_val})
        for k, v in chs.items():
            if isinstance(v, dict) and ":" in k and v.get("file", "") not in seen_rel:
                rel = v.get("file", "")
                srv = "Nemo" if rel.startswith("01_") else ("iHemo" if rel.startswith("02_") else "Lain")
                items.append({"key": k, "srv": srv, "nama": os.path.basename(rel).replace(".txt", ""), "siap": False, "teks": "", "jeda": v.get("jeda", 0)})
        return {"ok": True, "items": items}
    if aksi == "list":
        items = []
        for nm in sorted(os.listdir(p_dir)):
            mp = os.path.join(p_dir, nm, "meta.json")
            if os.path.isfile(mp):
                try:
                    items.append(json.load(open(mp, encoding="utf-8")))
                except Exception:
                    pass
        return {"ok": True, "items": items}
    nama_raw = str(payload.get("nama") or "").strip()
    if not nama_raw:
        return {"ok": False, "msg": "Nama preset tidak boleh kosong!"}
    slug = _bersih_nama(nama_raw)
    slot = os.path.join(p_dir, slug)
    if aksi == "save":
        if os.path.exists(slot):
            shutil.rmtree(slot, ignore_errors=True)
        os.makedirs(slot, exist_ok=True)
        cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        _atomik_json(os.path.join(slot, "config_part.json"), cfg)
        if os.path.isdir(psn_p):
            shutil.copytree(psn_p, os.path.join(slot, "pesan"))
        pilihan = payload.get("keys")
        overrides = payload.get("overrides") if isinstance(payload.get("overrides"), dict) else {}
        teks_custom = str(payload.get("teks") or "")
        jeda_custom = int(payload.get("jeda") or 0)
        if isinstance(pilihan, list) and len(pilihan) > 0:
            pilih_set = set(pilihan)
            chs = cfg.get("channels", {})
            teks_default = teks_custom if teks_custom.strip() else ""
            if not teks_default:
                for k in pilihan:
                    rel = chs.get(k, {}).get("file", k.split(":", 1)[1] if ":" in k else "")
                    fp = os.path.join(slot, "pesan", rel)
                    if os.path.isfile(fp) and open(fp, encoding="utf-8").read().strip():
                        teks_default = open(fp, encoding="utf-8").read()
                        break
            all_rels = {v.get("file", "") for v in chs.values() if isinstance(v, dict)} | {x.split(":", 1)[1] for x in pilih_set if ":" in x}
            pilih_rels = {chs.get(x, {}).get("file", x.split(":", 1)[1] if ":" in x else "") for x in pilih_set}
            for rel in all_rels:
                fp = os.path.join(slot, "pesan", rel)
                if not rel:
                    continue
                os.makedirs(os.path.dirname(fp), exist_ok=True)
                if rel not in pilih_rels:
                    _c0, _ = _pisah_cid_teks(open(fp, encoding="utf-8").read() if os.path.isfile(fp) else "")
                    open(fp, "w", encoding="utf-8").write(_gabung_cid_teks(_c0, ""))
                elif teks_custom.strip():
                    open(fp, "w", encoding="utf-8").write(teks_custom)
                elif teks_default and (not os.path.isfile(fp) or not open(fp, encoding="utf-8").read().strip()):
                    open(fp, "w", encoding="utf-8").write(teks_default)
            for k_ov, ov in overrides.items():
                rel_ov = chs.get(k_ov, {}).get("file", k_ov.split(":", 1)[1] if ":" in k_ov else "")
                if rel_ov and rel_ov in pilih_rels and isinstance(ov, dict):
                    fp_ov = os.path.join(slot, "pesan", rel_ov)
                    os.makedirs(os.path.dirname(fp_ov), exist_ok=True)
                    if "teks" in ov:
                        _c_ov, _ = _pisah_cid_teks(open(fp_ov, encoding="utf-8").read() if os.path.isfile(fp_ov) else "")
                        open(fp_ov, "w", encoding="utf-8").write(_gabung_cid_teks(_c_ov, ov["teks"]))
                    if "jeda" in ov and k_ov in chs and isinstance(chs[k_ov], dict):
                        chs[k_ov]["jeda"] = int(ov["jeda"] or 0)
            if jeda_custom > 0:
                for k, v in chs.items():
                    if isinstance(v, dict) and v.get("file", "") in pilih_rels:
                        v["jeda"] = jeda_custom
            _atomik_json(os.path.join(slot, "config_part.json"), cfg)
        aktif_cnt = _hitung_siap(slot, cfg)
        meta = {"slug": slug, "nama": nama_raw[:32], "waktu": time.strftime("%d/%m %H:%M"), "aktif": aktif_cnt}
        _atomik_json(os.path.join(slot, "meta.json"), meta)
        return {"ok": True, "msg": f"Preset '{nama_raw}' tersimpan ({aktif_cnt} channel siap kirim)!"}
    if aksi == "load":
        if not os.path.isdir(slot):
            return {"ok": False, "msg": "Preset tidak ditemukan!"}
        cur = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        src = json.load(open(os.path.join(slot, "config_part.json"), encoding="utf-8"))
        cur_chs = cur.get("channels", {}) if isinstance(cur.get("channels"), dict) else {}
        src_chs = src.get("channels", {}) if isinstance(src.get("channels"), dict) else {}
        for k, v in src_chs.items():
            if isinstance(v, dict) and isinstance(cur_chs.get(k), dict):
                for tk in ("waktu_limit_dc", "waktu_berikutnya", "waktu_kirim_berikutnya", "last_sent_at"):
                    if tk in cur_chs[k]:
                        v[tk] = cur_chs[k][tk]
        _atomik_json(cfg_p, src)
        if os.path.isdir(os.path.join(slot, "pesan")):
            if os.path.isdir(psn_p):
                shutil.rmtree(psn_p, ignore_errors=True)
            shutil.copytree(os.path.join(slot, "pesan"), psn_p)
        return {"ok": True, "msg": f"Preset '{nama_raw}' diterapkan ({_hitung_siap(rd, src)} channel siap)!"}
    if aksi == "delete":
        if os.path.isdir(slot):
            shutil.rmtree(slot, ignore_errors=True)
        return {"ok": True, "msg": f"Preset '{nama_raw}' dihapus."}
    return {"ok": False, "msg": "Aksi preset tidak dikenal."}
