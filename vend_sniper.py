import time
from colorama import Fore
from utils import bersihkan_layar, tampilkan_banner
from menu import garis_atas, garis_tengah, garis_bawah, cetak_baris
from ui_input import input_menyatu, reset_frame_input
from vend_finder import pilih_target, format_harga_wl, load_tokens
from sniper_core import MAX_WATCHLIST_USER, muat_watchlist, simpan_watchlist
from sniper_radar import SNIPER_STATE, mulai_background_sniper, hentikan_background_sniper, tampilkan_layar_radar

try:
    from lisensi import cek_akses_lisensi
except ImportError:
    cek_akses_lisensi = None

def _ambil_token_terdaftar_autopost():
    import json, os
    hasil = set()
    try:
        from bg_state import BG_STATE
        if BG_STATE.get("aktif"):
            hasil.update(int(x) for x in BG_STATE.get("token_dipakai_autopost", []) if int(x) > 0)
        if os.path.exists("config.json"):
            cfg = json.load(open("config.json", encoding="utf-8"))
            for inf in cfg.get("channels", {}).values():
                rt = inf.get("token_ke", [])
                if isinstance(rt, list):
                    hasil.update(int(x) for x in rt if int(x) > 0)
                elif str(rt).isdigit() and int(rt) > 0:
                    hasil.add(int(rt))
    except Exception:
        pass
    return sorted(hasil)

def menu_vend_sniper():
    if cek_akses_lisensi:
        cek_akses_lisensi()
    while True:
        bersihkan_layar()
        tampilkan_banner()
        reset_frame_input()
        wl_data = muat_watchlist()
        items = wl_data["items"]
        tks = load_tokens()
        tk_sel = int(wl_data.get("token_idx", 0))
        tk_ap_hdr = set(_ambil_token_terdaftar_autopost())
        tk_bebas_hdr = [i for i in range(1, len(tks) + 1) if i not in tk_ap_hdr]
        if tk_sel == -1:
            lbl_tk = f"{Fore.YELLOW}Dilepas"
        elif 1 <= tk_sel <= len(tks):
            lbl_tk = f"{Fore.RED}Token #{tk_sel} (Bentrok)" if tk_sel in tk_ap_hdr else f"Token #{tk_sel}"
        elif not tk_bebas_hdr:
            lbl_tk = f"{Fore.RED}Terpakai Auto-Post"
        else:
            lbl_tk = f"Token Bebas ({len(tk_bebas_hdr)}/{len(tks)} Token)"
        st_bg = f"{Fore.GREEN}ON (BERJALAN)" if SNIPER_STATE["aktif"] else f"{Fore.RED}OFF"
        st_ac = f"{Fore.GREEN}AKTIF" if wl_data.get("auto_copy") else f"{Fore.RED}OFF"
        st_wh = f"{Fore.GREEN}TERPASANG" if wl_data.get("webhook_url") else f"{Fore.YELLOW}KOSONG"

        garis_atas("🎯 VEND SNIPER & PRICE ALERT")
        cetak_baris(f"{Fore.WHITE}Status BG : {st_bg}")
        cetak_baris(f"{Fore.WHITE}Watchlist : {Fore.CYAN}{len(items)}/{MAX_WATCHLIST_USER}{Fore.WHITE} item | Token: {Fore.CYAN}{lbl_tk}")
        cetak_baris(f"{Fore.WHITE}Auto-Copy : {st_ac}{Fore.WHITE} | Webhook: {st_wh}")
        cetak_baris(f"{Fore.WHITE}Interval  : {Fore.CYAN}{wl_data.get('interval_detik', 8)} detik{Fore.WHITE} (Auto-Stop saat ketemu)")
        garis_tengah()
        if SNIPER_STATE["aktif"]:
            cetak_baris(f"{Fore.GREEN}[1]{Fore.WHITE} 🖥️  Kembali ke Layar Live Radar")
            cetak_baris(f"{Fore.LIGHTRED_EX}[X]{Fore.WHITE} 🛑 Hentikan Background Sniper")
        else:
            cetak_baris(f"{Fore.GREEN}[1]{Fore.WHITE} 🚀 Mulai Live Radar Sniper (BG)")
        cetak_baris(f"{Fore.YELLOW}[2]{Fore.WHITE} ➕ Tambah Item Incaran (Watchlist)")
        cetak_baris(f"{Fore.YELLOW}[3]{Fore.WHITE} ⚙️  Hapus / Toggle Item Watchlist")
        cetak_baris(f"{Fore.YELLOW}[4]{Fore.WHITE} 🔔 Atur Token, Webhook & Alert")
        cetak_baris(f"{Fore.RED}[0]{Fore.WHITE} ❌ Kembali ke Menu Utama")
        garis_bawah()

        p = input_menyatu(Fore.GREEN + "➤ Pilih menu [0-4]: ", lanjut_frame=False).strip().lower()
        if p == "0":
            break
        elif p == "x" and SNIPER_STATE["aktif"]:
            hentikan_background_sniper()
            print(Fore.YELLOW + " 🛑 Background Sniper dihentikan.")
            time.sleep(1.0)
        elif p == "1":
            if SNIPER_STATE["aktif"]:
                tampilkan_layar_radar()
                continue
            if not items:
                print(Fore.RED + " [!] Tambahkan minimal 1 item ke watchlist dulu.")
                time.sleep(1.5)
                continue
            from bg_state import BG_STATE
            tk_ap = _ambil_token_terdaftar_autopost()
            tk_pil_s = int(wl_data.get("token_idx", 0))
            if tk_pil_s == -1:
                print()
                garis_atas("⚠️  TOKEN BELUM DITETAPKAN")
                cetak_baris(f"{Fore.YELLOW}✘ Token Sniper sedang dilepas / kosong.")
                cetak_baris(f"{Fore.WHITE}ℹ Pilih token dulu di Menu [4] Atur Token.")
                garis_bawah()
                time.sleep(2.0)
                continue
            tk_bebas_s = [i for i in range(1, len(tks) + 1) if i not in tk_ap]
            if tk_pil_s == 0 and not tk_bebas_s:
                print()
                garis_atas("⚠️  TIDAK ADA TOKEN BEBAS")
                cetak_baris(f"{Fore.RED}✘ Semua token sudah dipakai oleh Auto-Post!")
                cetak_baris(f"{Fore.WHITE}ℹ Tambahkan token baru di Menu Token Utama.")
                garis_bawah()
                time.sleep(2.2)
                continue
            if tk_pil_s > 0 and tk_pil_s in tk_ap:
                print()
                garis_atas("⚠️  BENTROK TOKEN DENGAN AUTO-POST")
                cetak_baris(f"{Fore.RED}✘ Token #{tk_pil_s} sedang dipakai Auto-Post!")
                cetak_baris(f"{Fore.WHITE}ℹ Pilih token lain di Menu [4] Atur Token.")
                garis_bawah()
                time.sleep(2.0)
                continue
            nama_t, target_ch = pilih_target("SNIPER")
            if target_ch:
                mulai_background_sniper(wl_data, target_ch, nama_t)
                tampilkan_layar_radar()
        elif p == "2":
            if len(items) >= MAX_WATCHLIST_USER:
                print(Fore.RED + f" [!] Maksimal {MAX_WATCHLIST_USER} item.")
                time.sleep(1.5)
                continue
            bersihkan_layar(); tampilkan_banner(); reset_frame_input()
            garis_atas("➕ TAMBAH ITEM INCARAN")
            cetak_baris(f"{Fore.WHITE}Kosongkan nama item jika batal.")
            garis_bawah()
            kw = input_menyatu(Fore.GREEN + "➤ Nama Item: ", lanjut_frame=False).strip()
            if not kw:
                continue
            mwl_str = input_menyatu(Fore.GREEN + "➤ Harga Maks (WL): ", lanjut_frame=True).strip()
            try:
                mwl = float(mwl_str)
            except ValueError:
                print(Fore.RED + " [!] Harga harus angka.")
                time.sleep(1.5)
                continue
            exc_raw = input_menyatu(Fore.GREEN + "➤ Pengecualian (koma): ", lanjut_frame=True).strip()
            exc = [x.strip() for x in exc_raw.split(",") if x.strip()]
            items.append({"keyword": kw, "max_wl": mwl, "exclude": exc, "aktif": True})
            wl_data["items"] = items
            simpan_watchlist(wl_data)
            print(Fore.GREEN + f" ✔ '{kw}' (<= {format_harga_wl(mwl)}) ditambahkan!")
            time.sleep(1.2)
        elif p == "3":
            if not items:
                print(Fore.RED + " [!] Watchlist kosong.")
                time.sleep(1.2)
                continue
            bersihkan_layar(); tampilkan_banner(); reset_frame_input()
            garis_atas("⚙️  KELOLA DAFTAR WATCHLIST")
            for i, it in enumerate(items, 1):
                st = f"{Fore.GREEN}ON " if it.get("aktif", True) else f"{Fore.RED}OFF"
                cetak_baris(f"{Fore.CYAN}[{i}]{Fore.WHITE} [{st}{Fore.WHITE}] {it['keyword']} <= {Fore.GREEN}{format_harga_wl(it['max_wl'])}")
            garis_tengah()
            cetak_baris(f"{Fore.WHITE}Ketik nomor hapus, atau {Fore.YELLOW}t1{Fore.WHITE} ON/OFF")
            garis_bawah()
            aksi = input_menyatu(Fore.GREEN + "➤ Pilih nomor / 't1' (0 batal): ", lanjut_frame=False).strip().lower()
            if aksi.startswith("t") and aksi[1:].isdigit() and 1 <= int(aksi[1:]) <= len(items):
                items[int(aksi[1:]) - 1]["aktif"] = not items[int(aksi[1:]) - 1].get("aktif", True)
                simpan_watchlist(wl_data)
            elif aksi.isdigit() and 1 <= int(aksi) <= len(items):
                items.pop(int(aksi) - 1)
                simpan_watchlist(wl_data)
            time.sleep(1.0)
        elif p == "4":
            bersihkan_layar(); tampilkan_banner(); reset_frame_input()
            garis_atas("🔔 PENGATURAN TOKEN, WEBHOOK & ALERT")
            cetak_baris(f"{Fore.CYAN}[0]{Fore.WHITE} Semua Token (Rotasi Otomatis)")
            cetak_baris(f"{Fore.YELLOW}[-]{Fore.WHITE} Lepaskan / Kosongkan Token dari Sniper")
            from bg_state import BG_STATE
            tk_ap = _ambil_token_terdaftar_autopost()
            for idx_t, tk_val in enumerate(tks, 1):
                potong = tk_val[:6] + "..." + tk_val[-4:] if len(tk_val) > 15 else "***"
                st_pakai = f" {Fore.RED}[AUTO-POST]" if idx_t in tk_ap else ""
                cetak_baris(f"{Fore.CYAN}[{idx_t}]{Fore.WHITE} Token #{idx_t} ({Fore.YELLOW}{potong}{Fore.WHITE}){st_pakai}")
            garis_tengah()
            cetak_baris(f"{Fore.WHITE}Enter langsung jika kolom tidak diubah.")
            garis_bawah()
            tk_in = input_menyatu(Fore.GREEN + f"➤ Pilih Token [0-{len(tks)} / - lepas]: ", lanjut_frame=False).strip()
            if tk_in == "-":
                wl_data["token_idx"] = -1
                simpan_watchlist(wl_data)
                print()
                garis_atas("✅ TOKEN SNIPER DILEPAS")
                cetak_baris(f"{Fore.YELLOW}✔ Token berhasil dilepas dari Vend Sniper.")
                cetak_baris(f"{Fore.WHITE}ℹ Token kini bebas dipakai kembali di Auto-Post.")
                garis_bawah()
                time.sleep(1.8)
                continue
            if tk_in.isdigit() and 0 <= int(tk_in) <= len(tks):
                pil_n = int(tk_in)
                bentrok = tk_ap if pil_n == 0 else ([pil_n] if pil_n in tk_ap else [])
                if bentrok:
                    lbl_b = ", ".join(f"#{x}" for x in bentrok)
                    print(Fore.RED + f" ✘ Token {lbl_b} sedang dipakai Auto-Post! Pilih token lain.")
                    time.sleep(1.8)
                    continue
                wl_data["token_idx"] = pil_n
            ac = input_menyatu(Fore.GREEN + "➤ Auto-Copy World? (y/n): ", lanjut_frame=True).strip().lower()
            if ac in ("y", "n"):
                wl_data["auto_copy"] = (ac == "y")
            wh = input_menyatu(Fore.GREEN + "➤ URL Webhook ('-' hapus): ", lanjut_frame=True).strip()
            if wh == "-":
                wl_data["webhook_url"] = ""
            elif wh.startswith("http"):
                wl_data["webhook_url"] = wh
            iv = input_menyatu(Fore.GREEN + "➤ Interval detik (min 5): ", lanjut_frame=True).strip()
            if iv.isdigit():
                wl_data["interval_detik"] = max(5, int(iv))
            simpan_watchlist(wl_data)
            print(Fore.GREEN + " ✔ Pengaturan disimpan!")
            time.sleep(1.2)
