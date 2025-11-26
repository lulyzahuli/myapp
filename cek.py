import os
import glob
import json
from datetime import datetime
from seleniumbase import SB
from bs4 import BeautifulSoup

OUTPUT_DIR = "data_hasil"


# =============================
# 1. Ambil file JSON terbaru
# =============================
def extract_timestamp(filename):
    base = os.path.basename(filename)

    for part in base.split("_"):
        if len(part) == 14 and part.isdigit():
            return datetime.strptime(part, "%Y%m%d%H%M%S")

        if len(part) == 8 and part.isdigit():
            idx = base.find(part)
            sisa = base[idx+9:idx+15]
            if len(sisa) == 6 and sisa.isdigit():
                return datetime.strptime(part + sisa, "%Y%m%d%H%M%S")

    return None


def get_latest_json_by_filename(folder):
    json_files = glob.glob(os.path.join(folder, "data_hasil_*.json"))
    if not json_files:
        raise Exception("Tidak ada file JSON ditemukan di folder data_hasil.")

    json_files_sorted = sorted(
        json_files,
        key=lambda f: extract_timestamp(f) or datetime.min,
        reverse=True
    )

    latest = json_files_sorted[0]
    print("File JSON terbaru dipilih:", latest)
    return latest


# =============================
# 2. PARSING TEXT BEBAS / scraping fleksibel
# =============================


def parse_text_from_page(sb):
    """
    Ambil seluruh teks halaman via page_source, lalu ekstrak semua text.
    Lalu parsing berdasarkan keyword penting.
    """

    html = sb.get_page_source()
    soup = BeautifulSoup(html, "html.parser")

    # gabungkan semua teks ke dalam satu string
    full_text = soup.get_text(separator="\n", strip=True)
    lines = [x.strip() for x in full_text.split("\n") if x.strip()]

    result = {
        "Alamat Potensial TPS": None,
        "Nama Pemilih": None,
        "kabupaten": None,
        "kecamatan": None,
        "desa": None,
    }

    for i, line in enumerate(lines):


        if "Nama Pemilih" in line and i + 1 < len(lines):
            result["Nama Pemilih"] = lines[i + 1]

        if "Alamat Potensial TPS" in line and i + 1 < len(lines):
            result["Alamat Potensial TPS"] = lines[i + 1]


        if "Kabupaten" in line and i + 1 < len(lines):
            result["kabupaten"] = lines[i + 1]

        if "Kecamatan" in line and i + 1 < len(lines):
            result["kecamatan"] = lines[i + 1]

        if ("Desa" in line or "Kelurahan" in line) and i + 1 < len(lines):
            result["desa"] = lines[i + 1]

    return result


# =============================
# 3. MAIN PROCESS
# =============================
def main():

    latest_file = get_latest_json_by_filename(OUTPUT_DIR)

    with open(latest_file, "r") as f:
        records = json.load(f)

    URL = "https://cekdptonline.kpu.go.id/"
    INPUT_SELECTOR = "#__BVID__20"
    BUTTON_PENCARIAN = "//button[.//span[contains(text(),'Pencarian')]]"

    with SB(headless=False) as sb:

        for idx, rec in enumerate(records):

            no_identitas = rec.get("no_identitas")
            if not no_identitas:
                print("⚠ Record tanpa NIK → skip")
                continue

            print(f"\n=== [{idx+1}] Proses NIK: {no_identitas} ===")

            # refresh kembali ke halaman awal input
            sb.open(URL)
            sb.wait_for_ready_state_complete()
            sb.sleep(1)

            # input NIK
            sb.wait_for_element_visible(INPUT_SELECTOR, timeout=10)
            sb.clear(INPUT_SELECTOR)
            sb.type(INPUT_SELECTOR, str(no_identitas))

            sb.click(BUTTON_PENCARIAN)
            sb.sleep(2)

            # parsing text bebas dari seluruh halaman
            hasil = parse_text_from_page(sb)
            # gabungkan langsung ke record tanpa wrapper hasil_web
            rec.update(hasil)


            # simpan tiap record
            with open(latest_file, "w") as f:
                json.dump(records, f, indent=2)

            print("✔ Hasil parsing disimpan:", hasil)

        print("\n=== SELESAI SEMUA RECORD ===")
        print("Hasil final disimpan di:", latest_file)


if __name__ == "__main__":
    main()
