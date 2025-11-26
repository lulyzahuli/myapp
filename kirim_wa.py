import json
import os
import glob
import urllib.parse
from datetime import datetime
# Tambahkan import untuk membuka browser
import webbrowser 

# === KONFIGURASI ===
# Sesuaikan nama folder dengan output dari test_lapak.py ("siap JMO")
FOLDER_JSON = "siap JMO" 
FOLDER_TXT = "text_wa"

# Pastikan folder output ada
os.makedirs(FOLDER_TXT, exist_ok=True)

# Variabel untuk menyimpan path file TXT yang terakhir dibuat
LAST_GENERATED_TXT_FILE = None

def cari_file_txt_terbaru():
    """Mencari dan mengembalikan path file TXT terbaru di FOLDER_TXT."""
    
    pola_file = os.path.join(FOLDER_TXT, "SIAP_JMO_LAPORAN_WA_*.txt")
    daftar_file = glob.glob(pola_file)
    
    if not daftar_file:
        return None

    # Ambil file PALING BARU berdasarkan waktu modifikasi
    file_terbaru = max(daftar_file, key=os.path.getmtime)
    return file_terbaru


def json_ke_text_full():
    global LAST_GENERATED_TXT_FILE
    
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
    LAST_GENERATED_TXT_FILE = file_txt_output # Simpan path file yang baru dibuat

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
            f.write(f"*{idx}. {nama}*\n")
            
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
    
    # Otomatis buka file TXT yang baru dibuat (opsional)
    try:
        if os.name == 'nt': # Windows
            os.startfile(file_txt_output)
        else: # Linux/Mac
            os.system(f"xdg-open \"{file_txt_output}\"")
    except:
        pass


def kirim_wa_otomatis(nomor_wa=""):
    """
    Membaca isi file TXT terakhir yang dibuat dan membukanya di browser
    sebagai tautan WhatsApp.
    """
    global LAST_GENERATED_TXT_FILE

    # Jika LAST_GENERATED_TXT_FILE belum diset (misal hanya panggil kirim_wa_otomatis()), 
    # coba cari file TXT terbaru
    if not LAST_GENERATED_TXT_FILE or not os.path.exists(LAST_GENERATED_TXT_FILE):
        file_terbaru = cari_file_txt_terbaru()
        if file_terbaru:
            LAST_GENERATED_TXT_FILE = file_terbaru
            print(f"Menggunakan file TXT terbaru yang ditemukan: {os.path.basename(file_terbaru)}")
        else:
            print("❌ ERROR: File laporan TXT belum ditemukan.")
            print("Pastikan ada file dengan pola 'SIAP_JMO_LAPORAN_WA_*.txt' di folder 'text_wa'.")
            return


    print("\n--- MEMBUAT TAUTAN WHATSAPP ---")
    
    # 1. Baca konten file TXT
    try:
        with open(LAST_GENERATED_TXT_FILE, "r", encoding="utf-8") as f:
            konten_teks = f.read()
    except Exception as e:
        print(f"❌ Gagal membaca konten file TXT: {e}")
        return

    # 2. URL Encoding pada teks
    # Ini penting agar karakter seperti spasi, enter (\n), dan simbol aman di dalam URL
    teks_encoded = urllib.parse.quote(konten_teks)
    
    # 3. Buat URL WhatsApp
    # Hapus semua karakter non-digit dari nomor WA
    nomor_wa_bersih = "".join(filter(str.isdigit, nomor_wa))
    
    if nomor_wa_bersih:
        # Tambahkan 62 jika nomor belum diawali 62
        if not nomor_wa_bersih.startswith("62") and nomor_wa_bersih.startswith("0"):
            nomor_wa_bersih = "62" + nomor_wa_bersih[1:]
        elif not nomor_wa_bersih.startswith("62") and len(nomor_wa_bersih) > 4: # Anggap format 8...
             nomor_wa_bersih = "62" + nomor_wa_bersih
        
        url_wa = f"https://wa.me/{nomor_wa_bersih}?text={teks_encoded}"
        print(f"✅ Nomor WA Tujuan: {nomor_wa_bersih}")
    else:
        url_wa = f"https://wa.me/?text={teks_encoded}"
        print("⚠️ Catatan: Tidak ada nomor WA yang dimasukkan. Akan membuka WA Web/Aplikasi dengan teks terisi.")
    
    print("⏳ Membuka browser...")
    
    # 4. Buka URL di browser menggunakan modul webbrowser
    try:
        webbrowser.open(url_wa)
        print("Sukses membuka WhatsApp. Silakan kirim pesan dari browser/aplikasi Anda.")
    except Exception as e:
        print(f"❌ Gagal membuka browser secara otomatis: {e}")
        print(f"Silakan salin link berikut dan buka manual di browser:")
        print(f"Link: {url_wa}")


if __name__ == "__main__":
    # 1. (DILEWATI) Konversi JSON ke TXT sudah dilakukan pada sesi sebelumnya.
    # json_ke_text_full() 
    
    print("--- HANYA MENGIRIM WA (MEMBACA FILE TXT TERBARU) ---")
    
    # 2. Kirim via WA (GANTI NOMOR INI dengan nomor WA tujuan Anda)
    # Contoh: "081234567890" atau "6281234567890" atau "" (kosong jika tidak tahu)
    nomor_penerima = "" 
    
    # Panggil langsung fungsi kirim_wa_otomatis. 
    # Fungsi ini akan secara otomatis mencari file TXT terbaru di 'text_wa' jika perlu.
    kirim_wa_otomatis(nomor_wa=nomor_penerima)