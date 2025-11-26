# gencmd2.py → ELON MUSK MODE: KELUAR OTOMATIS, NO ENTER, NO PAUSE!
import os
import time
import json
import pandas as pd
from datetime import datetime
from trans_angka.cak import transform_number
import sys

OUTPUT_DIR = "output"
LAST_FILE = "last_number.txt"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_last_number(num: str):
    with open(LAST_FILE, "w") as f:
        f.write(num)

def run(angka_awal):
    print(f"=== GENERATOR ANGKA OTOMATIS ===")
    print(f"Angka awal: {angka_awal}")

    if len(angka_awal) < 3:
        print("Error: Minimal 3 digit!")
        sys.exit(1)

    start_time = time.time()
    results = []
    current_num = angka_awal
    loop_count = 0

    while True:
        loop_count += 1
        current_num = transform_number(current_num)
        results.append({"Loop": loop_count, "Angka": current_num})

        if loop_count % 100 == 0:
            print(f"Loop {loop_count}: {current_num}")

        if current_num == angka_awal or loop_count >= 100000:
            break

    # Timestamp + simpan
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = f"hasil_generate_{angka_awal}_{ts}_{loop_count}_loop"
    df = pd.DataFrame(results)
    df.to_excel(f"{OUTPUT_DIR}/{base}.xlsx", index=False)
    with open(f"{OUTPUT_DIR}/{base}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    elapsed = time.time() - start_time
    print(f"\nSELESAI! Loop: {loop_count:,} | Durasi: {elapsed:.2f}s")
    print(f"File: {base}.xlsx & {base}.json")

    save_last_number(current_num)

# === DARI GUI = LANGSUNG KELUAR OTOMATIS! ===
if not sys.stdin.isatty():  # dari GUI
    angka = sys.stdin.read().strip()
    if angka and angka.isdigit():
        run(angka)
    else:
        sys.exit(1)
else:
    # Kalau jalan manual dari terminal (jarang dipake)
    angka = input("Angka awal: ").strip()
    run(angka)
    print("Selesai! Terminal akan tertutup dalam 3 detik...")
    time.sleep(3)