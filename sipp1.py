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




import glob
import json
import sys

# === Cari file hasil generate terakhir ===


from pom.aksi import init_session_file, proses_swal_berhasil
init_session_file()  # buat file hasil baru per sesi


OUTPUT_DIR = "output"

# Ambil semua file JSON di folder output/
json_files = sorted(
    glob.glob(os.path.join(OUTPUT_DIR, "*.json")),
    key=os.path.getmtime,
    reverse=True
)

if not json_files:
    print(" Tidak ada file JSON ditemukan di folder 'output/'.")
    exit(1)

# Pilih file paling baru
DATA_FILE = json_files[0]
print(f" Menggunakan file JSON terbaru: {DATA_FILE}")

# Baca isi file JSON
with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)


# =============== MAIN EXECUTION ===============
# sipp1.py → GAK ADA input() LAGI! TUNGGU TOMBOL DI GUI SAJA!
from seleniumbase import SB
import time
import os
import json

with open("config.json") as f:
    cfg = json.load(f)

with SB(headless=False, xvfb=True) as sb:
    sb.open("https://sipp.bpjsketenagakerjaan.go.id/")
    sb.type('input[name="username"]', cfg["username"])
    sb.type('input[name="password"]', cfg["password"])
    sb.click('button[type="submit"]')

    print("Captcha muncul → isi manual di browser!")
    print("Setelah selesai → klik tombol merah 'LANJUT SETELAH CAPTCHA' di aplikasi utama")

    # TUNGGU TOMBOL DI GUI DIKLIK → file captcha_done.txt dibuat
    while not os.path.exists("captcha_done.txt"):
        time.sleep(0.5)

    os.remove("captcha_done.txt")
    print("Lanjut proses KPJ...")

    # PROSES KPJ KAMU DI SINI
    # sb.click(...)
    # sb.type(...)
    # dst...


    # --- langkah awal sebelum loop ---
    scroll_halaman(sb)
    klik_mutasi_data(sb)
    sb.sleep(1.5)
    scroll_halaman(sb)
    sb.sleep(1.5)
    klik_tombol_edit(sb)
    sb.sleep(1.5)
    klik_tombol_ok(sb)
    sb.sleep(2)
    klik_tombol_ya(sb)
    sb.sleep(2)
    tambah_tk(sb)
    sb.sleep(2)
    pilih_tambah_individu(sb)

    # --- MULAI LOOP ---


    print("===  Mulai proses looping KPJ ===")

    for record in data:
        kpj = record.get("Angka")

        print(f"\n Memproses Loop {record.get('Loop')} | KPJ: {kpj}")

        # Isi input form KPJ pakai fungsi yang sudah kamu buat
        isi_input_kpj(sb, kpj)

        # Klik lanjut / proses form
        #sb.click("//button[contains(., 'Lanjutkan')]")
        sb.sleep(1.5)

        # Periksa hasil popup swal
        if sb.is_element_visible("//button[contains(., 'Lanjutkan')]"):
            proses_swal_berhasil(sb)
            sb.go_back()
            sb.wait_for_ready_state_complete()

        elif sb.is_element_visible("//button[contains(., 'OK')]"):
            #proses_swal_gagal(sb)
            sb.wait_for_element_visible("//button[contains(., 'OK')]", timeout=10)
            sb.click("//button[contains(., 'OK')]")
            print(" Pesan gagal ditutup (klik OK).")

        else:
            print("Tidak ada respon swal terdeteksi. Melanjutkan ke record berikutnya...")
            continue
        # jeda sedikit antar input biar stabil
        sb.sleep(1.2)
