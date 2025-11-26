# modules/config_loader.py
import json
import os

def get_credentials():
    if not os.path.exists("config.json"):
        print("config.json tidak ditemukan! Buka GUI → Simpan akun dulu!")
        input("Tekan Enter untuk keluar...")
        return None, None

    with open("config.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        user = data.get("username", "").strip()
        pwd = data.get("password", "").strip()
        if not user or not pwd:
            print("Username/password kosong di config.json!")
            return None, None
        return user, pwd