# jalanin_semua.py
from seleniumbase import Driver
import subprocess
import sys
import os

# Ganti dengan nama file asli kamu (tanpa .py)
daftar_script = [
    "gen_cmd",
    "sipp1",
    "cek",
    "clean",
    "test_lapak",
    # atau langsung tulis nama lengkapnya:
    # "auto_upload.py",
    # "auto_cek_stok.py",
    # dst...
]

def jalankan_semua():
    for script in daftar_script:
        file_path = f"{script}.py"
        if not os.path.exists(file_path):
            print(f"File tidak ditemukan: {file_path}")
            continue
            
        print(f"\nMenjalankan → {file_path}")
        result = subprocess.call([
            "python", file_path,
            # "--headed",        # tambahkan kalau scriptmu butuh argumen
            # "--headless",
        ])
        
        if result != 0:
            print(f"{file_path} GAGAL atau error!")
            jawab = input("Lanjut ke script berikutnya? (y/n): ")
            if jawab.lower() != "y":
                sys.exit(1)
        else:
            print(f"{file_path} SELESAI")

    print("\nSEMUA OTOMASI SELESAI!")

if __name__ == "__main__":
    jalankan_semua()