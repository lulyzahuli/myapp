# modules/sipp1_core.py → SEMUA LOGika sipp1.py DIPINDAH KE SINI!
from seleniumbase import Driver
from .config_loader import get_credentials
import time

def run_sipp1():
    username, password = get_credentials()
    if not username:
        return False

    print(f"Login menggunakan: {username}")
    driver = Driver(uc=True, headless=False, incognito=False)

    try:
        driver.open("https://sipp.bpjsketenagakerjaan.go.id/login")

        driver.type("input[name='username']", username)
        driver.type("input[name='password']", password)
        driver.click("button[type='submit']")

        print("Silakan isi CAPTCHA secara manual...")
        print("Setelah selesai → kembali ke GUI → klik tombol 'LANJUT SETELAH CAPTCHA'")

        # TUNGGU USER KLIK TOMBOL DI GUI
        input("Tekan Enter di sini setelah captcha selesai & tombol di GUI sudah diklik...")

        # LANJUT KE LAPAK ASIK
        driver.open("https://sipp.bpjsketenagakerjaan.go.id/lapak-asik")
        driver.wait_for_element("h1:contains('Lapak Asik')", timeout=30)
        print("Berhasil masuk ke halaman Lapak Asik!")

        # PROSES SELANJUTNYA (tambahin sesuai kebutuhan kamu)
        # driver.click("button:contains('Upload Data')")
        # driver.upload_file("input[type='file']", "output/data.xlsx")
        # dst...

        print("sipp1_core selesai! Browser tetap terbuka untuk script berikutnya.")
        return driver  # return driver kalau mau dipakai lagi di cek.py / clean.py

    except Exception as e:
        print(f"Error di sipp1_core: {e}")
        driver.save_screenshot("error_sipp1.png")
        return False