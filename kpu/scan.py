import os
import json
import re
from PIL import Image
import pytesseract
import io


# ---------------------------------------------------------
# 1. Ambil file JSON terbaru dalam folder
# ---------------------------------------------------------
def get_latest_json(folder_path):
    json_files = [
        os.path.join(folder_path, f)
        for f in os.listdir(folder_path)
        if f.endswith(".json")
    ]

    if not json_files:
        raise FileNotFoundError("Tidak ada file JSON di dalam folder.")

    return max(json_files, key=os.path.getmtime)



# ---------------------------------------------------------
# 2. Utility: bersihkan noise OCR (*, +, #, simbol error)
# ---------------------------------------------------------
def clean_text(text):
    return re.sub(r"[^0-9A-Za-z\s\.\-\/]", "", text).strip()



# ---------------------------------------------------------
# 3. Parsing otomatis hasil OCR jadi key:value
#    Format dipasangkan dua baris:
#    Line1 = Label
#    Line2 = Value
# ---------------------------------------------------------
def parse_ocr_to_json(raw_text):
    lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
    parsed = {}
    i = 0

    while i < len(lines) - 1:
        label = clean_text(lines[i])
        value = clean_text(lines[i + 1])

        # cek valid
        if len(label) >= 3 and len(value) >= 1:
            parsed[label] = value
            i += 2
        else:
            i += 1

    return parsed



# ---------------------------------------------------------
# 4. OCR dengan retry (coba 3 kali, pilih hasil terbaik)
# ---------------------------------------------------------
def ocr_with_retry(image, retries=3):
    best_text = ""
    for _ in range(retries):
        text = pytesseract.image_to_string(image)
        text = text.strip()

        if len(text) > len(best_text):  # pilih hasil terpanjang
            best_text = text

    return best_text



# ---------------------------------------------------------
# 5. FUNGSI UTAMA: screenshot, OCR, parsing, merge JSON
# ---------------------------------------------------------
def process_extract_merge(sb, folder_path, no_identitas):
    """Ekstrak teks dari elemen lalu parse key:value lalu update JSON otomatis."""

    # --- ambil file json terbaru ---
    json_path = get_latest_json(folder_path)

    # --- selector elemen teks dalam gambar ---
    selector = (
        "#root > main > div.container > div > div > div > div > div > "
        "div:nth-child(1) > div > div > div > div > div > div > div.watermarked"
    )

    # --- dapatkan elemen dan screenshot ---
    element = sb.get_element(selector)
    png_bytes = element.screenshot_as_png

    # --- buat folder capture ---
    os.makedirs("capture", exist_ok=True)
    img_path = f"capture/{no_identitas}.png"

    # simpan screenshot
    with open(img_path, "wb") as f:
        f.write(png_bytes)

    # load gambar
    image = Image.open(io.BytesIO(png_bytes))

    # --- OCR dengan retry ---
    extracted_text = ocr_with_retry(image)

    # --- PARSE menjadi key:value ---
    parsed_fields = parse_ocr_to_json(extracted_text)

    # tambah field dasar
    parsed_fields["no_identitas"] = no_identitas
    parsed_fields["raw_text"] = extracted_text
    parsed_fields["screenshot"] = img_path

    # --- baca JSON lama ---
    with open(json_path, "r") as f:
        data = json.load(f)

    # --- update record berdasarkan no_identitas ---
    for item in data:
        if item.get("no_identitas") == no_identitas:
            item.update(parsed_fields)
            break

    # --- simpan JSON hasil merge ---
    with open(json_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"✔ OCR untuk {no_identitas} berhasil. Data diperbarui di {json_path}")
    return parsed_fields
