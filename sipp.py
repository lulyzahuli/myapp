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
    go_to_back_page,
    klik_tombol_sudah
)

LOGIN_URL = "https://example.com/"
USERNAME = "adimakmur.gmail.com"
PASSWORD = "Makmur1"


import sys

# === Cari file hasil generate terakhir ===
import os
import glob
import json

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
with SB(headless=False) as sb:


    print(" Membuka halaman login...")
    sb.open(LOGIN_URL)

    sb.type('input[name="username"]', USERNAME)
    sb.type('input[name="password"]', PASSWORD)
    print(" Silakan isi captcha secara manual di browser.")
    input(" Setelah captcha diisi, tekan ENTER untuk melanjutkan login...")



    sb.wait_for_element_present("a[href='/logout']", timeout=20)
    print(" Login berhasil!")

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
        sb.click("//button[contains(., 'Lanjutkan')]")
        sb.sleep(1.5)

        # Periksa hasil popup swal
        if sb.is_element_visible("//button[contains(., 'Lanjutkan')]"):
            proses_swal_berhasil(sb)
            go_to_back_page(sb)

        elif sb.is_element_visible("//button[contains(., 'OK')]"):
            proses_swal_gagal(sb)

        else:
            print("Tidak ada respon swal terdeteksi. Melanjutkan ke record berikutnya...")
            continue

        # jeda sedikit antar input biar stabil
        sb.sleep(1.2)
        
# CEK KPU


