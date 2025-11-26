import json
import os
import glob
from datetime import datetime

# === KONFIGURASI ===
# Sesuaikan nama folder dengan output dari test_lapak.py ("siap JMO")
FOLDER_JSON = "siap JMO" 
FOLDER_TXT = "text_wa"

# Pastikan folder output ada
os.makedirs(FOLDER_TXT, exist_ok=True)

def json_ke_text_full():
    print("--- MEMULAI PROSES KONVERSI LAPORAN ---")

    # 1. CARI FILE JSON TERBARU MENGGUNAKAN GLOB
    # Pola pencarian: Folder/HASIL_RUN_*.json
    pola_file = os.path.join(FOLDER_JSON, "HASIL_RUN_*.json")
    
    # Ambil semua file yang cocok dengan pola
    daftar_file = glob.glob(pola_file)

    # Cek jika tidak ada file ditemukan
    if not daftar_file:
        print(f"❌ ERROR: Tidak ada file JSON ditemukan di folder '{FOLDER_JSON}'")
        print(f"Pola yang dicari: {pola_file}")
        print("Pastikan script 'test_lapak.py' sudah dijalankan dan menghasilkan data sukses.")
        return

    # Ambil file PALING BARU berdasarkan waktu modifikasi
    file_json_terpilih = max(daftar_file, key=os.path.getmtime)
    print(f"✅ File JSON terbaru ditemukan: {os.path.basename(file_json_terpilih)}")

    # 2. BACA FILE JSON
    try:
        with open(file_json_terpilih, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ File JSON rusak/korup: {e}")
        return
    except Exception as e:
        print(f"❌ Gagal membaca file: {e}")
        return

    total = len(data)
    if total == 0:
        print("⚠️ File JSON kosong (tidak ada data).")
        return

    # 3. SIAPKAN NAMA FILE OUTPUT
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_txt_output = os.path.join(FOLDER_TXT, f"SIAP_JMO_LAPORAN_WA_{timestamp}.txt")

    print(f"📊 Total Data: {total} orang")
    print(f"💾 Menyimpan ke folder '{FOLDER_TXT}'...")

    # 4. TULIS KE FORMAT TXT (Format WA Friendly)
    with open(file_txt_output, "w", encoding="utf-8") as f:
        # Header Laporan
        f.write("*LAPORAN LENGKAP DATA SIAP JMO*\n")
        f.write(f"📅 Tanggal: {datetime.now().strftime('%d-%m-%Y %H:%M')}\n")
        f.write(f"📂 Sumber: {os.path.basename(file_json_terpilih)}\n")
        f.write(f"👥 Total: {total} Peserta\n")
        f.write("=" * 30 + "\n\n")

        # Loop Data Peserta
        for idx, orang in enumerate(data, 1):
            nama = orang.get('Nama Pemilih', 'Tanpa Nama').upper()
            
            # Format Header per orang
            f.write(f"{idx}. {nama}\n")
            
            # Loop SEMUA key dan value yang ada di dictionary 'orang'
            for key, value in orang.items():
                # Skip 'Nama Pemilih' di list bawah karena sudah dipakai di header di atas
                if key == "Nama Pemilih":
                    continue
                
                # Format Key: Hilangkan underscore, huruf kapital di awal kata
                key_display = key.replace("_", " ").title()
                
                # Format Value: Handle None/Null dan strip whitespace
                if value is None:
                    val_display = "-"
                else:
                    val_display = str(value).strip()
                
                f.write(f"   {key_display} : {val_display}\n")

            f.write("-" * 20 + "\n")

        # Footer
        f.write(f"\n✅ *Laporan Selesai Dibuat Otomatis*")

    print(f"🎉 SUKSES! File Laporan: {os.path.basename(file_txt_output)}")
    
    # Coba buka file otomatis (Windows/Linux)
    try:
        if os.name == 'nt': # Windows
            os.startfile(file_txt_output)
        else: # Linux/Mac
            os.system(f"xdg-open \"{file_txt_output}\"")
    except:
        pass

if __name__ == "__main__":
    json_ke_text_full()