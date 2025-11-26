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


LOGIN_URL = "https://sipp.bpjsketenagakerjaan.go.id/"
USERNAME = "ptmummagemilang@gmail.com"
PASSWORD = "Rianti01"

import glob
import json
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



def proses_swal_berhasil(sb, selector_form="form", output_file="data_hasil.json"):
    """Klik tombol 'Lanjutkan' swal jika ada, lalu scrap form dan simpan ke data_hasil.json"""
    try:
        sb.wait_for_element_visible("//button[contains(., 'Lanjutkan')]", timeout=10)
        sb.click("//button[contains(., 'Lanjutkan')]")
        print(" Tombol 'Lanjutkan' berhasil diklik. Mulai scraping data...")

        sb.wait_for_ready_state_complete()
        sb.sleep(1.5)

        # === SCRAP FORM ===
        data = {}
        try:
            sb.wait_for_element_visible(selector_form, timeout=5)
            elements = (
                sb.find_elements(f"{selector_form} input")
                + sb.find_elements(f"{selector_form} select")
                + sb.find_elements(f"{selector_form} textarea")
            )

            for el in elements:
                nama = el.get_attribute("name") or el.get_attribute("id")
                if not nama:
                    continue

                try:
                    nilai = sb.get_value(f"#{nama}")
                except Exception:
                    nilai = el.get_attribute("value") or ""

                data[nama] = (nilai or "").strip()

        except Exception as e:
            print(f"⚠️ Gagal ambil data form (metode SeleniumBase): {e}")
            try:
                html = sb.get_attribute(selector_form, "outerHTML")
                soup = BeautifulSoup(html, "html.parser")
                for tag in soup.find_all(["input", "select", "textarea"]):
                    nama = tag.get("name") or tag.get("id")
                    if not nama:
                        continue
                    nilai = tag.get("value", "")
                    data[nama] = nilai.strip()
            except Exception as e:
                print(f" Gagal parsing HTML manual: {e}")

        # === FILTER CEK EMAIL ===
        email_value = data.get("email", "").strip()
        if email_value:
            print(f" Dilewati: field email terisi ({email_value}), scrap tidak dijalankan.")
            return None  # hentikan proses scrap

        print("📭 Field email kosong — lanjutkan proses penyimpanan data hasil scrap.")

        # === SIMPAN KE FILE JSON ===
        import json, os
        existing = []
        if os.path.exists(output_file):
            with open(output_file, "r", encoding="utf-8") as f:
                try:
                    existing = json.load(f)
                except json.JSONDecodeError:
                    existing = []

        existing.append(data)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)

        print(f" Data berhasil disimpan ke {output_file}")

    except Exception as e:
        print(f" Terjadi kesalahan saat proses swal: {e}")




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
