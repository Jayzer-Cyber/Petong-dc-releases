import gc
import os
import sys
import time
import threading
import subprocess
from collections import deque
from colorama import Fore
from ui_pesan import trunc
from utils import bersihkan_layar, tampilkan_banner
from menu import garis_atas, garis_tengah, garis_bawah, cetak_baris
from bg_state import aktifkan_mode_ketik_langsung, pulihkan_mode_terminal, bersihkan_buffer_stdin, baca_tombol_nonblock
from vend_finder import load_tokens, bersihkan_teks_dc, format_harga_wl
from sniper_core import ambil_pesan_channel, evaluasi_pesan_sniper, salin_ke_clipboard, kirim_webhook_alert

SNIPER_STATE = {
    "aktif": False,
    "layar": False,
    "stop_event": threading.Event(),
    "nama_target": "-",
    "total_scan": 0,
    "label_tk": "-",
    "token_dipakai": [],
    "jml_ch": 0,
    "interval": 8,
    "items_aktif": [],
    "riwayat": deque(maxlen=5),
    "status_teks": "Memindai pesan masuk secara real-time..."
}

def _worker_sniper(watchlist_data, channel_ids):
    semua_tokens = load_tokens()
    seen_ids = deque(maxlen=350)
    last_msg_per_channel = {}
    token_idx = 0
    interval = SNIPER_STATE["interval"]
    items_aktif = SNIPER_STATE["items_aktif"]

    try:
        while not SNIPER_STATE["stop_event"].is_set():
            pilihan_tk = int(watchlist_data.get("token_idx", 0))
            if 1 <= pilihan_tk <= len(semua_tokens):
                tokens = [semua_tokens[pilihan_tk - 1]]
                SNIPER_STATE["label_tk"] = f"Token #{pilihan_tk}"
            else:
                tokens = semua_tokens
                SNIPER_STATE["label_tk"] = f"Semua ({len(tokens)} Tk)"

            if not tokens:
                SNIPER_STATE["status_teks"] = "Token kosong! Sniper dihentikan."
                break

            pesan_terbaca = 0
            kandidat_temuan = []
            for cid in channel_ids:
                if SNIPER_STATE["stop_event"].is_set():
                    break
                token_pakai = tokens[token_idx % len(tokens)]
                token_idx += 1
                after_id = last_msg_per_channel.get(cid)
                jml_hal = 2 if after_id is None else 1
                pesan_list, rate_wait = ambil_pesan_channel(cid, token_pakai, after_id=after_id, limit=20, halaman=jml_hal)
                if rate_wait in (-401, -403):
                    SNIPER_STATE["status_teks"] = "Token mati/terkunci dilewati!"
                    from bg_state import BG_STATE
                    _idx_asli = semua_tokens.index(token_pakai) + 1 if token_pakai in semua_tokens else 0
                    if _idx_asli > 0:
                        BG_STATE.setdefault("stats_token", {}).setdefault(_idx_asli, {"ok": 0, "limit": 0, "invalid": True})["invalid"] = True
                    tokens = [t for t in tokens if t != token_pakai]
                    if not tokens:
                        SNIPER_STATE["status_teks"] = "Semua token mati (401)! Sniper berhenti."
                        SNIPER_STATE["stop_event"].set()
                        break
                    continue
                if rate_wait > 0:
                    SNIPER_STATE["status_teks"] = f"Rate limit DC ({rate_wait}d), menunggu..."
                    time.sleep(min(rate_wait, 10))
                    continue
                if pesan_list and isinstance(pesan_list, list):
                    pesan_terbaru = next(iter(pesan_list), None)
                    if pesan_terbaru and isinstance(pesan_terbaru, dict) and pesan_terbaru.get("id"):
                        last_msg_per_channel[cid] = pesan_terbaru.get("id")
                    daftar_cek = pesan_list[:40] if after_id is None else pesan_list
                    for msg in reversed(daftar_cek):
                        mid = msg.get("id")
                        if not mid or mid in seen_ids:
                            continue
                        seen_ids.append(mid)
                        pesan_terbaca += 1
                        bagian_teks = [msg.get("content", "")]
                        for emb in msg.get("embeds", []):
                            if emb.get("title"):
                                bagian_teks.append(str(emb.get("title")))
                            if emb.get("description"):
                                bagian_teks.append(str(emb.get("description")))
                            for fld in emb.get("fields", []):
                                bagian_teks.append(f"{fld.get('name', '')} {fld.get('value', '')}")
                        teks_bersih = bersihkan_teks_dc("\n".join(bagian_teks))
                        _auth_nm = msg.get("author", {}).get("username", "")
                        hasil = evaluasi_pesan_sniper(teks_bersih, items_aktif, author_name=_auth_nm)
                        if hasil:
                            item_cocok, harga_wl, harga_teks, world = hasil
                            kandidat_temuan.append((harga_wl, item_cocok, harga_teks, world, teks_bersih, cid))
                del pesan_list
                time.sleep(0.12)

            gc.collect()
            SNIPER_STATE["total_scan"] += 1
            if kandidat_temuan:
                # Urutkan dari harga terendah (termurah) lebih dulu
                kandidat_temuan.sort(key=lambda x: x[0])
                for harga_wl, item_cocok, harga_teks, world, _, _ in reversed(kandidat_temuan[:5]):
                    SNIPER_STATE["riwayat"].appendleft({
                        "waktu": time.strftime("%H:%M"),
                        "item": item_cocok["keyword"],
                        "harga": harga_teks,
                        "world": world
                    })
                harga_min, item_top, hrg_top, world_top, teks_top, cid_top = kandidat_temuan[0]
                SNIPER_STATE["status_teks"] = f"TERMURAH! {item_top['keyword']} {hrg_top} @ {world_top}"
                print("\a\a\a", end="", flush=True)
                if watchlist_data.get("auto_copy") and world_top not in ("-", "DM", "List World"):
                    salin_ke_clipboard(world_top)
                if watchlist_data.get("webhook_url"):
                    kirim_webhook_alert(watchlist_data["webhook_url"], item_top["keyword"], hrg_top, world_top, teks_top, cid_top)
                SNIPER_STATE["stop_event"].set()
                break

            if not SNIPER_STATE["stop_event"].is_set():
                SNIPER_STATE["status_teks"] = f"Scan #{SNIPER_STATE['total_scan']} selesai ({pesan_terbaca} pesan dicek)"
            selesai_tunggu = time.time() + interval
            while time.time() < selesai_tunggu and not SNIPER_STATE["stop_event"].is_set():
                time.sleep(0.25)
    finally:
        SNIPER_STATE["aktif"] = False
        SNIPER_STATE["token_dipakai"] = []

def mulai_background_sniper(watchlist_data, target_list, nama_target="Target"):
    if SNIPER_STATE["aktif"]:
        return
    tokens = load_tokens()
    items_aktif = [i for i in watchlist_data["items"] if i.get("aktif", True)]
    channel_ids = [c[0] if isinstance(c, tuple) else c for c in target_list]
    if not tokens or not items_aktif or not channel_ids:
        print(f"\n{Fore.RED} [!] Pastikan token, watchlist aktif, dan channel target terisi.")
        time.sleep(2)
        return

    SNIPER_STATE["stop_event"].clear()
    SNIPER_STATE["aktif"] = True
    _tk_s = int(watchlist_data.get("token_idx", 0))
    SNIPER_STATE["token_dipakai"] = [_tk_s] if 1 <= _tk_s <= len(tokens) else list(range(1, len(tokens) + 1))
    SNIPER_STATE["nama_target"] = nama_target
    SNIPER_STATE["target_nama"] = nama_target
    SNIPER_STATE["total_scan"] = 0
    SNIPER_STATE["jml_ch"] = len(channel_ids)
    SNIPER_STATE["jumlah_ch"] = len(channel_ids)
    SNIPER_STATE["interval"] = max(5, int(watchlist_data.get("interval_detik", 8)))
    SNIPER_STATE["items_aktif"] = items_aktif
    SNIPER_STATE["status_teks"] = "Memindai pesan masuk secara real-time..."

    t = threading.Thread(target=_worker_sniper, args=(watchlist_data, channel_ids), daemon=True)
    t.start()

def hentikan_background_sniper():
    SNIPER_STATE["stop_event"].set()
    SNIPER_STATE["aktif"] = False
    SNIPER_STATE["token_dipakai"] = []

def _baca_char_radar():
    import os, select, sys
    from bg_state import aktifkan_mode_ketik_langsung
    aktifkan_mode_ketik_langsung()
    try:
        fd = sys.stdin.fileno()
        rlist, _, _ = select.select([fd], [], [], 0.1)
        if rlist:
            return os.read(fd, 32).decode("utf-8", errors="ignore")
    except Exception:
        pass
    return ""


def tampilkan_layar_radar():
    from bg_state import bersihkan_buffer_stdin, pulihkan_mode_terminal
    from ui_input import input_menyatu, reset_frame_input
    bersihkan_buffer_stdin()
    bersihkan_layar()
    buf_ketik = ""
    try:
        while True:
            aktif = SNIPER_STATE["aktif"] and not SNIPER_STATE["stop_event"].is_set()
            sys.stdout.write("\033[H")
            tampilkan_banner()
            st_lbl = f"{Fore.GREEN}AKTIF (ON)" if aktif else f"{Fore.YELLOW}SELESAI / OFF"
            st_plain = "AKTIF (ON)" if aktif else "SELESAI / OFF"
            t_nm = SNIPER_STATE.get("target_nama") or SNIPER_STATE.get("target_label") or "-"
            t_ch = SNIPER_STATE.get("jumlah_ch") or SNIPER_STATE.get("total_ch") or 0
            garis_atas("🎯 LIVE RADAR VEND SNIPER (BG)")
            cetak_baris(f"{Fore.WHITE}Status   : {st_lbl} {Fore.WHITE}| Scan: {Fore.CYAN}#{SNIPER_STATE['total_scan']}", 20 + len(st_plain) + len(str(SNIPER_STATE['total_scan'])))
            cetak_baris(f"{Fore.WHITE}Target   : {Fore.YELLOW}{str(t_nm)[:24]} {Fore.WHITE}({t_ch} Ch)")
            cetak_baris(f"{Fore.WHITE}Token    : {Fore.CYAN}{SNIPER_STATE.get('label_tk', '-')}")
            cetak_baris(f"{Fore.WHITE}Aktivitas: {Fore.CYAN}{SNIPER_STATE['status_teks'][:36]}")
            garis_tengah()
            cetak_baris(f"{Fore.YELLOW}HASIL TEMUAN (AUTO-STOP & COPY WORLD):")
            if not SNIPER_STATE["riwayat"]:
                cetak_baris(f"{Fore.WHITE}Belum ada harga cocok yang masuk...")
            else:
                for h in list(SNIPER_STATE["riwayat"])[:5]:
                    it_s = str(h['item'])[:12]
                    hr_s = str(h['harga'])[:11]
                    wl_s = str(h['world'])[:11]
                    cetak_baris(f"{Fore.GREEN}[{h['waktu']}] {Fore.WHITE}{it_s} {Fore.YELLOW}{hr_s} {Fore.CYAN}({wl_s})")
            garis_tengah()
            cetak_baris(f"{Fore.YELLOW}[M+Enter]{Fore.WHITE} Menu Utama   {Fore.RED}[X+Enter]{Fore.WHITE} Stop Radar")
            garis_bawah()
            sys.stdout.write("\033[J")
            sys.stdout.flush()

            if not aktif:
                pulihkan_mode_terminal()
                reset_frame_input()
                cmd = input_menyatu(Fore.GREEN + "➤ Pilih aksi (m / x / Enter): " + Fore.WHITE, lanjut_frame=False).strip().lower()
                if cmd == "x":
                    hentikan_background_sniper()
                bersihkan_layar()
                return

            sisa_sp = max(0, 27 - len(buf_ketik))
            print(Fore.CYAN + "╔══════════════════════════════════════════════════╗")
            print(Fore.CYAN + "║ " + Fore.GREEN + "➤ Pilih aksi (m / x): " + Fore.WHITE + buf_ketik + " " * sisa_sp + Fore.CYAN + "║")
            print(Fore.CYAN + "╚══════════════════════════════════════════════════╝")
            sys.stdout.write(f"\033[2A\033[{25 + len(buf_ketik)}G")
            sys.stdout.flush()

            for _ in range(8):
                teks_in = _baca_char_radar()
                if not teks_in:
                    continue
                for k in teks_in:
                    if k in ("\r", "\n"):
                        cmd = buf_ketik.strip().lower()
                        buf_ketik = ""
                        sys.stdout.write("\033[2B\r")
                        if cmd in ("m", "0"):
                            pulihkan_mode_terminal()
                            bersihkan_layar()
                            return
                        elif cmd == "x":
                            pulihkan_mode_terminal()
                            hentikan_background_sniper()
                            bersihkan_layar()
                            return
                    elif k in ("\x7f", "\b"):
                        buf_ketik = buf_ketik[:-1]
                        break
                    elif k == "\x1b":
                        sys.stdout.write("\033[2B\r")
                        pulihkan_mode_terminal()
                        bersihkan_layar()
                        return
                    elif k.isprintable() and len(buf_ketik) < 10:
                        buf_ketik += k
                        sisa_sp = max(0, 27 - len(buf_ketik))
                        sys.stdout.write(f"\r{Fore.CYAN}║ {Fore.GREEN}➤ Pilih aksi (m / x): {Fore.WHITE}{buf_ketik}{' ' * sisa_sp}{Fore.CYAN}║\033[{25 + len(buf_ketik)}G")
                        sys.stdout.flush()
    finally:
        pulihkan_mode_terminal()
        sys.stdout.write("\033[0m\033[?25h")
        sys.stdout.flush()
