# kirim_ke_sendiri.py → VERSI FINAL & PALING STABIL
import os
import glob
import json
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# === CARI FILE TEXT TERBARU ===
files = glob.glob("text_wa/SIAP_JMO_LAPORAN_WA_*.txt")
if not files:
    print("Belum ada file text! Jalankan dulu json_to_text_full.py")
    exit()
file_txt = max(files, key=os.path.getmtime)
print(f"File laporan: {os.path.basename(file_txt)}")

# === TOTAL DATA ===
try:
    total = len(json.load(open("siap JMO/SEMUA_SIAP_JMO_SEKALI_JALAN.json")))
except:
    total = "???"

# === CHROME SETUP — ANTI CRASH ===
options = Options()
options.add_argument("--user-data-dir=./chrome_wa_profile")   # QR cuma sekali
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--disable-extensions")
options.add_argument("--start-maximized")
options.add_argument("--disable-infobars")
options.add_argument("--disable-notifications")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 60)  # tunggu lebih lama

try:
    driver.get("https://web.whatsapp.com")
    print("\nBuka WhatsApp Web...")
    print("Kalau muncul QR Code → SCAN pake HP!")
    
    # Tunggu sampai WA Web benar-benar siap
    wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')))
    print("WhatsApp Web SIAP!")

    # === LANGSUNG KLIK PROFIL SENDIRI (CARA PALING CEPAT & STABIL) ===
    print("Membuka chat 'Sendiri'...")
    # Klik avatar/profil di kiri atas (yang paling stabil)
    driver.find_element(By.XPATH, '//header//div[contains(@class, "avatar")]//img').click()
    time.sleep(2)
    # Klik "Sendiri" atau "You"
    driver.find_element(By.XPATH, '//span[contains(text(), "Sendiri") or contains(text(), "You")]').click()
    time.sleep(3)
    print("Chat 'Sendiri' berhasil dibuka!")

    # === KIRIM PESAN ===
    print("Mengirim pesan...")
    input_box = driver.find_element(By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')
    pesan = f"LAPORAN SIAP JMO TERBARU\n{datetime.now().strftime('%d %B %Y - %H:%M')}\nTotal: {total:,} orang"
    input_box.send_keys(pesan)
    input_box.send_keys(Keys.ENTER)
    print("Pesan terkirim!")

    # === KIRIM FILE ===
    print("Mengunggah file laporan...")
    driver.find_element(By.XPATH, '//div[@title="Lampirkan" or @aria-label="Lampirkan"]').click()
    time.sleep(1)
    file_input = driver.find_element(By.XPATH, '//input[@type="file"]')
    file_input.send_keys(os.path.abspath(file_txt))
    time.sleep(6)  # kasih waktu upload
    driver.find_element(By.XPATH, '//span[@data-icon="send"]').click()
    time.sleep(3)

    print(f"\nSELESAI 1000%! Laporan sudah masuk ke chat 'Sendiri'")
    print(f"Total orang: {total:,}")
    print(f"File: {os.path.basename(file_txt)}")
    print("Buka WA di HP → tinggal forward ke bos/grup!")

except Exception as e:
    print(f"\nAda error: {e}")
    print("Tapi tenang — coba lagi, biasanya karena jaringan/Chrome crash")
finally:
    input("\nTekan ENTER untuk tutup browser...")
    driver.quit()