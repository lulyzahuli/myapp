# clean_final_terbaru_dan_filter_nama.py
# HANYA PROSES FILE JSON TERBARU + FILTER NAMA KOSONG!

import json
import os
import glob
from datetime import datetime
import re

# Load referensi kab/kota
with open("kabup_kota.json", "r", encoding="utf-8") as f:
    ref_data = json.load(f)

lookup = {item["nama_bersih"].strip().upper(): item["nama_lengkap"] for item in ref_data}
print(f"Lookup siap: {len(lookup)} kab/kota\n")

def tebak_tempat_lahir(sensor):
    if not sensor or "*" not in sensor:
        return sensor or "", "bukan_sensor"

    s = sensor.strip().upper()
    match = re.match(r"^([A-Z]{1,2})\*+([A-Z])$", s)
    if not match:
        return s, "pola_salah"

    awal = match.group(1)
    akhir = match.group(2)
    panjang_total = len(awal) + (len(s) - len(awal) - 1) + 1

    cocok = []
    for nama_bersih, nama_lengkap in lookup.items():
        if (len(nama_bersih) == panjang_total and
            nama_bersih.startswith(awal) and
            nama_bersih.endswith(akhir)):
            cocok.append(nama_lengkap)

    if len(cocok) == 1:
        return cocok[0], "sukses"
    elif len(cocok) > 1:
        return f"[AMBIGU] {' | '.join(cocok)}", "ambigu"
    else:
        return s, "tidak_ditemukan"

# ===================================================================
# CARI FILE JSON TERBARU DI FOLDER data_hasil
# ===================================================================
input_folder = "data_hasil"
output_folder = "cleaning_output"
os.makedirs(output_folder, exist_ok=True)

# Cari semua file .json di data_hasil
all_files = glob.glob(os.path.join(input_folder, "*.json"))

if not all_files:
    print("Tidak ada file JSON di folder data_hasil!")
    exit()

# Ambil file terbaru berdasarkan waktu modifikasi
latest_file = max(all_files, key=os.path.getmtime)
print(f"File terbaru ditemukan:")
print(f"   → {os.path.basename(latest_file)}")
print(f"   Waktu: {datetime.fromtimestamp(os.path.getmtime(latest_file)).strftime('%Y-%m-%d %H:%M:%S')}\n")

# Proses hanya file terbaru
print("Memproses file terbaru...")
with open(latest_file, "r", encoding="utf-8") as f:
    data = json.load(f)

cleaned = []
ditolak = 0

for item in data:
    nama = (item.get("nama") or item.get("NamaPemilih") or item.get("Nama Pemilih") or "").strip()

    # FILTER: kalau nama kosong → skip!
    if not nama:
        ditolak += 1
        continue

    sensor = item.get("tempat_lahir", "")
    tebakan, status = tebak_tempat_lahir(sensor)

    tgl_lahir = (item.get("tanggal_lahir") or item.get("Tanggal Lahir") or item.get("tgl_lahir") or "")
    kab_asli = (item.get("kabupaten_kota") or item.get("Kabupaten_Kota") or item.get("kabupaten") or "")

    cleaned.append({
        "kpj": item.get("kpj", ""),
        "no_identitas": item.get("no_identitas"),
        "Nama Pemilih": nama,
        "jenis_kelamin": item.get("jenis_kelamin"),
        "Tempat_Lahir": tebakan,
        "Tanggal_Lahir": tgl_lahir,
        "Status_Tebak": status,
        "Provinsi": item.get("provinsi", ""),
        "Alamat_Potensial_TPS": item.get("Alamat Potensial TPS", ""),
        "Kabupaten_Kota": kab_asli,
        "Kecamatan": item.get("kecamatan", ""),
        "Desa": item.get("desa") or item.get("kelurahan", "")
    })

# Simpan hasil
out_name = f"CLEANED_VALID_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.path.basename(latest_file)}"
out_path = os.path.join(output_folder, out_name)

with open(out_path, "w", encoding="utf-8") as f:
    json.dump(cleaned, f, ensure_ascii=False, indent=2)

print("═" * 80)
print("CLEANING SELESAI BRO!")
print(f"File diproses     : {os.path.basename(latest_file)}")
print(f"Data valid        : {len(cleaned)} record")
print(f"Data ditolak      : {ditolak} (nama kosong)")
print(f"Output disimpan   : {out_name}")
print("Folder            : cleaning_output")
print("Bot kamu tinggal ambil file terbaru dari sini → langsung isi form!")
print("═" * 80)