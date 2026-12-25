import os, json, re, time, requests
from colorama import Fore, init

init(autoreset=True)

BASE_PROYEK = os.path.expanduser("~/post-dc")
TOKEN_PATH = os.path.join(BASE_PROYEK, "token.txt")
PESAN_DIR = os.path.join(BASE_PROYEK, "pesan")
CONFIG_PATH = os.path.join(BASE_PROYEK, "config.json")

def garis_atas(judul):
    print(Fore.CYAN + "╔══════════════════════════════════════════════════╗")
    print(Fore.CYAN + "║ " + Fore.YELLOW + judul + "\033[52G" + Fore.CYAN + "║")
    print(Fore.CYAN + "╠══════════════════════════════════════════════════╣")

def garis_tengah():
    print(Fore.CYAN + "╟──────────────────────────────────────────────────╢")

def garis_bawah():
    print(Fore.CYAN + "╚══════════════════════════════════════════════════╝")

def cetak_baris(teks):
    print(Fore.CYAN + "║ " + teks + "\033[52G" + Fore.CYAN + "║")

def parse_jeda(raw):
    raw = raw.strip().lower()
    if not raw:
        return None
    if raw.isdigit():
        return int(raw)
    cocok = re.findall(r'(\d+)\s*([jmd])', raw)
    if not cocok or "".join(a + b for a, b in cocok) != re.sub(r'\s+', '', raw):
        return None
    total = 0
    for angka, satuan in cocok:
        n = int(angka)
        if satuan == "j": total += n * 3600
        elif satuan == "m": total += n * 60
        elif satuan == "d": total += n
    return total

def format_durasi(detik):
    j, sisa = divmod(detik, 3600)
    m, d = divmod(sisa, 60)
    bagian = []
    if j: bagian.append(f"{j}j")
    if m: bagian.append(f"{m}m")
    if d or not bagian: bagian.append(f"{d}d")
    return " ".join(bagian)

_SUP_TRANS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")

def bersih_kata(teks):
    teks = str(teks).translate(_SUP_TRANS).replace(".txt", "")
    teks = teks.split("・")[-1].lower().strip()
    teks = re.sub(r"^\d+[\_\-\.\s]+", "", teks)
    return re.sub(r"[^a-z0-9]", "", teks)

def bersih_kat(teks):
    teks = str(teks).translate(_SUP_TRANS).split("・")[-1].lower().strip()
    teks = re.sub(r"^\d+[\_\-\.\s]+", "", teks)
    teks = teks.replace("section", "")
    return re.sub(r"[^a-z0-9]", "", teks)

def cari_channel_terbaik(kunci, chs_dc, id_terpakai, kat_kunci="", kat_map=None):
    kat_map = kat_map or {}
    kandidat = []
    for c in chs_dc:
        if c["id"] in id_terpakai:
            continue
        nk = bersih_kata(c.get("name", ""))
        nkat = bersih_kat(kat_map.get(c.get("parent_id"), ""))
        kandidat.append((c, nk, nkat))
    if kat_kunci:
        for c, nk, nkat in kandidat:
            if kunci == nk and kat_kunci == nkat:
                return c
    for c, nk, nkat in kandidat:
        if kunci == nk:
            return c
    k_nobuy = kunci[7:] if kunci.startswith("buysell") else kunci
    for c, nk, nkat in kandidat:
        nk_nobuy = nk[7:] if nk.startswith("buysell") else nk
        if k_nobuy and k_nobuy == nk_nobuy and (not kat_kunci or kat_kunci == nkat):
            return c
    for c, nk, nkat in kandidat:
        nk_nobuy = nk[7:] if nk.startswith("buysell") else nk
        if k_nobuy and k_nobuy == nk_nobuy:
            return c
    for c, nk, nkat in kandidat:
        if len(kunci) >= 5 and kunci.rstrip("s") == nk.rstrip("s") and (not kat_kunci or kat_kunci == nkat):
            return c
    for c, nk, nkat in kandidat:
        if len(kunci) >= 5 and kunci.rstrip("s") == nk.rstrip("s"):
            return c
    return None

os.system("clear")
garis_atas("🔎 AUTO-GRAB CHANNEL ID DISCORD (SYNC TOOL)")

if not os.path.exists(TOKEN_PATH):
    cetak_baris(Fore.RED + "❌ File token.txt tidak ditemukan!")
    garis_bawah()
    exit()

with open(TOKEN_PATH, "r", encoding="utf-8") as f:
    tokens = [l.strip() for l in f if l.strip()]

if not tokens:
    cetak_baris(Fore.YELLOW + "⚠ token.txt masih kosong di HP Anda.")
    garis_bawah()
    t_baru = input(Fore.CYAN + "\n ➤ Tempel Token Discord Anda di sini: " + Fore.WHITE).strip()
    if not t_baru:
        print(Fore.RED + " ❌ Token kosong, proses dibatalkan.")
        exit()
    os.makedirs(BASE_PROYEK, exist_ok=True)
    with open(TOKEN_PATH, "w", encoding="utf-8") as ft:
        ft.write(t_baru + "\n")
    tokens = [t_baru]
    print(Fore.GREEN + " ✔ Token berhasil disimpan ke ~/post-dc/token.txt!")

cetak_baris(f"{Fore.WHITE}Total Token Tersedia : {Fore.GREEN}{len(tokens)} Akun")
cetak_baris(f"{Fore.WHITE}Target Sinkronisasi  : {Fore.CYAN}config.json (Anti-Timpa)")
garis_bawah()

pilih = input(Fore.GREEN + f"\n ➤ Pilih Nomor Token [1-{len(tokens)}] (Default 1): " + Fore.WHITE).strip()
idx_token = int(pilih) - 1 if pilih.isdigit() and 1 <= int(pilih) <= len(tokens) else 0

print()
garis_atas("⏱️  PENGATURAN WAKTU JEDA (COOLDOWN)")
cetak_baris(f"{Fore.CYAN}[1]{Fore.WHITE} Abaikan {Fore.LIGHTBLACK_EX}(Tidak ubah waktu jeda)")
cetak_baris(f"{Fore.CYAN}[2]{Fore.WHITE} Default {Fore.GREEN}(Otomatis 2j 5m / 7500d)")
cetak_baris(f"{Fore.CYAN}[3]{Fore.WHITE} Manual  {Fore.YELLOW}(Input sendiri, Min 2 Jam)")
garis_bawah()

mode_jeda = input(Fore.GREEN + "\n ➤ Pilih opsi jeda [1-3] (Default 2): " + Fore.WHITE).strip()
if mode_jeda not in ("1", "2", "3"):
    mode_jeda = "2"

jeda_terpilih = None
label_jeda = "Diabaikan"

if mode_jeda == "2":
    jeda_terpilih = 7500
    label_jeda = "2j 5m (7500d)"
elif mode_jeda == "3":
    while True:
        inp_j = input(Fore.CYAN + " ➤ Masukkan jeda (contoh 2j5m, 3j, 7500 | Min 2j): " + Fore.WHITE).strip()
        val_j = parse_jeda(inp_j)
        if val_j is None:
            print(Fore.RED + " ❌ Format tidak valid! Gunakan contoh: 2j5m, 2j, atau 7500.")
        elif val_j < 7200:
            print(Fore.RED + f" ❌ Ditolak ({format_durasi(val_j)})! Minimal waktu jeda adalah 2 jam (7200d).")
        else:
            jeda_terpilih = val_j
            label_jeda = f"{format_durasi(val_j)} ({val_j}d)"
            break

print(Fore.CYAN + f"\n ⏳ Menghubungkan ke Discord menggunakan Token #{idx_token + 1:02d}...")

try:
    import sys as _sys_c, os as _os_c
    for _p_c in (_os_c.getcwd(), _os_c.path.expanduser("~/post-dc")):
        if _p_c not in _sys_c.path and _os_c.path.isdir(_p_c):
            _sys_c.path.insert(0, _p_c)
    headers = __import__("safety_guard").buat_headers_aman(tokens[idx_token])
except Exception:
    import base64 as _b64_c, json as _js_c
    _ua_c = "Mozilla/5.0 (Linux; Android 13; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36"
    _pr_c = {"os":"Android","browser":"Chrome","device":"","system_locale":"id-ID","browser_user_agent":_ua_c,"browser_version":"131.0.0.0","os_version":"13","referrer":"","referring_domain":"","referrer_current":"","referring_domain_current":"","release_channel":"stable","client_build_number":472910,"client_event_source":None,"has_client_mods":False}
    headers = {"Authorization": tokens[idx_token], "User-Agent": _ua_c, "Accept": "*/*", "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8", "Origin": "https://discord.com", "Referer": "https://discord.com", "Sec-Ch-Ua": '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"', "Sec-Ch-Ua-Mobile": "?1", "Sec-Ch-Ua-Platform": '"Android"', "Sec-Fetch-Dest": "empty", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Site": "same-origin", "X-Discord-Locale": "id", "X-Discord-Timezone": "Asia/Jakarta", "X-Super-Properties": _b64_c.b64encode(_js_c.dumps(_pr_c, separators=(",",":")).encode()).decode()}

api_base = "https://discord.com" + "/api/v9"
try:
    _sg = __import__("safety_guard")
    _hdr_c = _sg.buat_headers_aman(tokens[idx_token], referer="https://discord.com/channels/@me") if hasattr(_sg, "buat_headers_aman") else None
    try:
        r_guilds = _sg.request_aman("GET", f"{api_base}/users/@me/guilds", tokens[idx_token], headers=_hdr_c, timeout=15)
    except TypeError:
        r_guilds = _sg.request_aman("GET", f"{api_base}/users/@me/guilds", tokens[idx_token], timeout=15)
except Exception as e:
    print(Fore.RED + f" ❌ Gagal koneksi internet: {e}")
    exit()

if r_guilds is None:
    print(Fore.YELLOW + " ⚠️ Browser Fetch Bridge belum aktif! Pastikan Web UI (127.0.0.1:18999) / APK sedang terbuka & token tidak cooldown.")
    exit()

if r_guilds.status_code != 200 or not r_guilds.text.strip().startswith("["):
    print(Fore.RED + f" ❌ Gagal akses Discord API (HTTP {r_guilds.status_code}). Coba matikan/nyalakan VPN atau tunggu sebentar.")
    exit()

guild_info = next((g for g in r_guilds.json() if "lost nemo" in g.get("name", "").lower()), None)
if not guild_info:
    print(Fore.RED + f" ❌ Server 'The Lost Nemo!' tidak ditemukan pada Token #{idx_token + 1:02d}.")
    exit()

guild_id = guild_info["id"]
try:
    r_ch = __import__("safety_guard").request_aman("GET", f"{api_base}/guilds/{guild_id}/channels", tokens[idx_token], timeout=15)
except Exception as e:
    print(Fore.RED + f" ❌ Koneksi terputus saat mengambil channel: {e}")
    exit()
if r_ch is None:
    print(Fore.YELLOW + " ⚠️ Koneksi Bridge terputus saat mengambil daftar channel. Coba ulangi.")
    exit()
if r_ch.status_code != 200 or not r_ch.text.strip().startswith("["):
    print(Fore.RED + f" ❌ Gagal mengambil daftar channel (HTTP {r_ch.status_code}).")
    exit()

_all_dc = r_ch.json()
kat_map_dc = {c["id"]: c.get("name", "") for c in _all_dc if c.get("type") == 4}
chs_dc = [c for c in _all_dc if c.get("type") in (0, 5)]

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    cfg = json.load(f)

channels_cfg = cfg.setdefault("channels", {})
file_sudah_ada = {inf.get("file") for inf in channels_cfg.values()}
id_terpakai = set(channels_cfg.keys())

if jeda_terpilih is not None:
    for inf in channels_cfg.values():
        inf["jeda"] = jeda_terpilih

os.system("clear")
garis_atas(f"📡 SERVER: {guild_info['name'][:36]}")
cetak_baris(f"{Fore.WHITE}Akun Aktif : {Fore.GREEN}Token #{idx_token + 1:02d}  {Fore.WHITE}|  Channel Server: {Fore.CYAN}{len(chs_dc)}")
garis_tengah()

ditambah = 0
sudah_sinkron = 0
masih_kosong = []

_g_low = guild_info.get("name", "").lower()
_srv_kw = "nemo" if "nemo" in _g_low else ("ihemo" if "ihemo" in _g_low else "")

for root, _, files in sorted(os.walk(PESAN_DIR)):
    rel_dir = os.path.relpath(root, PESAN_DIR).replace("\\", "/")
    if rel_dir == "." or rel_dir.startswith("00_") or "custom" in rel_dir.lower():
        continue
    if _srv_kw and _srv_kw not in rel_dir.lower():
        continue
    kat_kunci = bersih_kat(os.path.basename(rel_dir))
    for fn in sorted(files):
        if not fn.endswith(".txt"):
            continue
        rel_file = f"{rel_dir}/{fn}"
        if rel_file in file_sudah_ada:
            sudah_sinkron += 1
            continue
        kunci = bersih_kata(fn)
        cocok_ch = cari_channel_terbaik(kunci, chs_dc, id_terpakai, kat_kunci, kat_map_dc)
        if cocok_ch:
            entry = {"file": rel_file, "token_ke": idx_token + 1}
            if jeda_terpilih is not None:
                entry["jeda"] = jeda_terpilih
            else:
                entry["jeda"] = 7200
            channels_cfg[cocok_ch["id"]] = entry
            id_terpakai.add(cocok_ch["id"])
            file_sudah_ada.add(rel_file)
            ditambah += 1
            nama_pendek = fn.replace(".txt", "")[:24]
            cetak_baris(f"{Fore.GREEN}✔ {Fore.WHITE}{nama_pendek}\033[31G{Fore.CYAN}{cocok_ch['id']}")
        else:
            masih_kosong.append((rel_file, kunci))

with open(CONFIG_PATH, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)

if ditambah == 0:
    cetak_baris(f"{Fore.GREEN}✔ Semua Channel ID sudah lengkap & sinkron!")

garis_tengah()
cetak_baris(f"{Fore.GREEN}Baru Ditambahkan : {Fore.WHITE}{ditambah} Channel")
cetak_baris(f"{Fore.CYAN}Sudah Terpasang  : {Fore.WHITE}{sudah_sinkron} Channel")
cetak_baris(f"{Fore.CYAN}Waktu Jeda       : {Fore.WHITE}{label_jeda}")
cetak_baris(f"{Fore.YELLOW}Folder Custom    : {Fore.WHITE}Dilewati (Khusus User)")
if masih_kosong:
    cetak_baris(f"{Fore.RED}Tidak Ditemukan  : {Fore.WHITE}{len(masih_kosong)} Channel")
garis_tengah()
cetak_baris(f"{Fore.YELLOW}💡 Tips: {Fore.WHITE}Hapus alat ini: {Fore.CYAN}rm -rf ~/chid")
garis_bawah()

if masih_kosong:
    print(Fore.YELLOW + "\n ⚠ Daftar channel yang belum cocok:")
    for rf, k in masih_kosong:
        kandidat = [f"{c['name']} ({c['id']})" for c in chs_dc if k[:4] in bersih_kata(c.get("name", ""))]
        print(Fore.WHITE + f"   • {os.path.basename(rf)} -> Mirip: {kandidat}")
print()
