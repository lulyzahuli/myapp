# -*- coding: utf-8 -*-
from seleniumbase import SB
import json
import os
from bs4 import BeautifulSoup
from pom.aksi import (
    scroll_halaman,
    klik_mutasi_data,
    klik_tombol_edit,
    klik_tombol_ok,
    klik_tombol_ya,
    tambah_tk,
    pilih_tambah_individu,
    isi_input_kpj,
    klik_tombol_lanjut,
    klik_tombol_sudah
)

# ================== BAGIAN BARU: AMBIL DARI config.json ==================
# Ini yang bikin USERNAME & PASSWORD kamu "tertangkap" dari GUI!
CONFIG_FILE = "config.json"

if os.path.exists(CONFIG_FILE):
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
            USERNAME = config.get("username", "").strip().upper()  # pastikan uppercase
            PASSWORD = config.get("password", "").strip()

        if not USERNAME or not PASSWORD:
            print("Username atau password kosong di config.json!")
            print("Buka GUI → isi akun → klik SIMPAN → coba lagi!")
            input("Tekan Enter untuk keluar...")
            exit()

        print(f"Login otomatis menggunakan: {USERNAME}")
    except Exception as e:
        print(f"Error baca config.json: {e}")
        print("Tetap pakai default (kalau ada)...")
else:
    print("config.json tidak ditemukan!")
    print("Tetap pakai default USERNAME & PASSWORD (hardcode)")
    # Kalau gak ada config.json → pakai yang hardcode (biar aman)
    USERNAME = "CLAIMJHT4@GMAIL.COM"
    PASSWORD = "Supri123"
# =========================================================================

LOGIN_URL = "https://sipp.bpjsketenagakerjaan.go.id/"

# === SEMUA CODE KAMU TETAP SAMA DI BAWAH INI! GAK USAH DIUBAH! ===
import glob
import json
import sys

from pom.aksi import init_session_file, proses_swal_berhasil
init_session_file()

OUTPUT_DIR = "output"

json_files = sorted(
    glob.glob(os.path.join(OUTPUT_DIR, "*.json")),
    key=os.path.getmtime,
    reverse=True
)

if not json_files:
    print(" Tidak ada file JSON ditemukan di folder 'output/'.")
    exit(1)

DATA_FILE = json_files[0]
print(f" Menggunakan file JSON terbaru: {DATA_FILE}")

with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# =============== MAIN EXECUTION (TETAP SAMA!) ===============
with SB(headless=False, xvfb=True) as sb:
    print(" Membuka halaman login...")
    sb.open(LOGIN_URL)

    # VARIABEL USERNAME & PASSWORD SUDAH DI-ISI OTOMATIS DARI ATAS!
    sb.type('input[name="username"]', USERNAME)
    sb.type('input[name="password"]', PASSWORD)
    print(" Silakan isi captcha secara manual di browser.")
    input(" Setelah captcha diisi, tekan ENTER untuk melanjutkan login...")

    sb.wait_for_element_present("a[href='/logout']", timeout=20)
    print(" Login berhasil!")

    # --- SEMUA CODE PANJANG KAMU TETAP JALAN NORMAL ---
    scroll_halaman(sb)
    klik_mutasi_data(sb)
    sb.sleep(1.5)
    # ... dst dst dst (semua tetap sama!)
    # loop KPJ, swal, dll → gak diubah sama sekali!