import os
import json
import requests

# Folder tempat file JSON hasil scraping
ROOT_FOLDER = "data_hasil"
API_BASE = "https://emsifa.github.io/api-wilayah-indonesia/api"

def ambil_kabupaten_dari_nik(nik):
    """Ambil nama kabupaten berdasarkan 4 digit awal NIK."""
    if not nik.isdigit() or len(nik) < 4:
        return None

    prov_code = nik[:2]
    kab_code = nik[:4]

    # Ambil semua kabupaten dari provinsi terkait
    url = f"{API_BASE}/regencies/{prov_code}.json"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            print(f"⚠️ Gagal ambil data wilayah {prov_code}: {res.status_code}")
            return None

        regencies = res.json()
        for reg in regencies:
            if reg["id"].startswith(kab_code):
                return reg["name"]
    except Exception as e:
        print(f"⚠️ Error ambil kabupaten: {e}")
    return None


def proses_file(filepath):
    """Proses satu file JSON dan tambahkan area berdasarkan NIK."""
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)

    updated = False

    for item in data:
        if "area" in item and item["area"]:
            continue

        nik = str(item.get("no_identitas", "")).strip()
        if not (nik.isdigit() and len(nik) >= 4):
            continue

        kabupaten = ambil_kabupaten_dari_nik(nik)
        if kabupaten:
            item["area"] = kabupaten
            updated = True
            print(f"✅ {nik} → {kabupaten}")
        else:
            print(f"❌ Tidak ditemukan area untuk {nik}")

    if updated:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 File diperbarui: {filepath}")
    else:
        print(f"ℹ️ Tidak ada perubahan: {filepath}")


def main():
    print(f"🔍 Mulai menambahkan 'area' berdasarkan NIK di folder: {ROOT_FOLDER}")
    if not os.path.exists(ROOT_FOLDER):
        print("❌ Folder data_hasil tidak ditemukan.")
        return

    for filename in os.listdir(ROOT_FOLDER):
        if filename.endswith(".json"):
            filepath = os.path.join(ROOT_FOLDER, filename)
            proses_file(filepath)

    print("✅ Selesai memproses semua file.")


if __name__ == "__main__":
    main()
