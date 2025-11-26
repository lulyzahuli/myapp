import os
import time
import json
import pandas as pd
from cak import transform_number  # pastikan fungsi kamu tetap sama

OUTPUT_DIR = "output"
LAST_FILE = "last_number.txt"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_last_number():
    """Muat angka terakhir dari file."""
    if os.path.exists(LAST_FILE):
        with open(LAST_FILE, "r") as f:
            return f.read().strip()
    return ""


def save_last_number(num: str):
    """Simpan angka terakhir ke file."""
    with open(LAST_FILE, "w") as f:
        f.write(num)


def run():
    print("=== 🔢 Generator Angka Otomatis CLI ===")

    last_num = load_last_number()
    if last_num:
        print(f"\n📦 Angka terakhir tersimpan: {last_num}")
        choice = input("Lanjut dari angka terakhir? (y/n): ").strip().lower()
        if choice == "y":
            input_num = last_num
        else:
            input_num = input("Masukkan angka awal baru (min 3 digit): ").strip()
    else:
        input_num = input("Masukkan angka awal (min 3 digit): ").strip()

    if len(input_num) < 3:
        print("❌ Angka minimal 3 digit!")
        return

    print(f"\n🚀 Memulai transformasi dari angka awal: {input_num}\n")

    start_time = time.time()
    results = []
    current_num = input_num
    loop_count = 0

    while True:
        loop_count += 1
        try:
            current_num = transform_number(current_num)
        except Exception as e:
            print(f"❌ Error transformasi: {e}")
            break

        results.append({"Loop": loop_count, "Angka": current_num})

        # tampilkan progress setiap 100 loop
        if loop_count % 100 == 0:
            print(f"Loop {loop_count}: {current_num}")

        # deteksi siklus (angka akhir kembali ke awal)
        if current_num == input_num:
            print(f"\n⚠️  Siklus terdeteksi! Angka kembali ke awal di loop ke-{loop_count}")
            break

        # batas aman maksimal loop
        if loop_count >= 100000:
            print("\n🛑 Dihentikan otomatis (maksimal 100.000 loop tercapai).")
            break

    # === Simpan hasil ===
    elapsed = time.time() - start_time
    angka_awal = input_num
    angka_akhir = current_num
    print("\n=== ✅ Hasil Akhir ===")
    print(f"🔢 Angka awal : {angka_awal}")
    print(f"🔢 Angka akhir: {angka_akhir}")
    print(f"🔁 Total loop : {loop_count}")
    print(f"⏱️ Durasi     : {elapsed:.2f} detik")

    # Simpan ke file Excel & JSON
    base_name = f"hasil_generate_{loop_count}_loop"
    excel_path = os.path.join(OUTPUT_DIR, f"{base_name}.xlsx")
    json_path = os.path.join(OUTPUT_DIR, f"{base_name}.json")

    df = pd.DataFrame(results)
    df.to_excel(excel_path, index=False)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\n📁 Hasil disimpan ke:")
    print(f"   📘 {excel_path}")
    print(f"   📗 {json_path}")

    # Simpan angka terakhir untuk sesi berikutnya
    save_last_number(angka_akhir)
    print(f"\n💾 Angka terakhir disimpan: {angka_akhir}")
    print(f"🧾 Transformasi berakhir di loop ke-{loop_count} dengan angka terakhir {angka_akhir}")


if __name__ == "__main__":
    run()  # Jalankan generator angka dulu

    import subprocess, sys, os

    # Tentukan path ke file SeleniumBase kamu
    otomasi_file = os.path.join(os.path.dirname(__file__), "sipp.py")

    print("\n=== 🚀 Menjalankan proses otomatisasi web ===")
    result = subprocess.run(
        [sys.executable, otomasi_file],
        text=True,
        capture_output=True
    )

    print("=== 📤 Output dari web ===")
    print(result.stdout)
    print(result.stderr)
