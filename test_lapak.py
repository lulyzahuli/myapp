import os
import json
import glob
import pytest
import time
from datetime import datetime
from seleniumbase import BaseCase

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module='seleniumbase')


class TestIsiFormulir(BaseCase):

    def setUp(self):
        super().setUp()
        # Pastikan folder siap JMO dari awal
        os.makedirs("siap JMO", exist_ok=True)
        print("Folder 'siap JMO' siap digunakan!")
        
        # Variable untuk menyimpan nama file output sesi ini
        self.file_output_sesi_ini = None

    def click_with_js(self, selector):
        self.execute_script("arguments[0].click();", self.find_element(selector))

    def buka_url_dengan_retry(self, url, max_retry=3):
        for attempt in range(1, max_retry + 1):
            try:
                print(f"Membuka URL (percobaan {attempt}) ...")
                self.open(url)
                self.wait_for_ready_state_complete(timeout=120)
                print("Halaman berhasil dimuat!")
                return True
            except Exception as e:
                print(f"Gagal buka URL: {e}")
                if attempt < max_retry:
                    print("Coba lagi dalam 10 detik...")
                    self.sleep(10)
                else:
                    self.fail(f"Gagal buka halaman setelah {max_retry} kali!")

    def tutup_banner_otomatis(self):
        print("Mendeteksi banner...")
        try:
            self.wait_for_element_visible("#btn-close-popup-banner", timeout=10)
            print("Banner terdeteksi! Menutup...")
            self.js_click("#btn-close-popup-banner")
            self.wait_for_element_absent("#btn-close-popup-banner", timeout=10)
            print("Banner berhasil ditutup!\n")
        except:
            print("Tidak ada banner.\n")

    def tunggu_popup_lokasi(self):
        print("Menunggu popup lokasi...")
        try:
            self.wait_for_element_visible("button.swal2-confirm", timeout=20)
            self.js_click("button.swal2-confirm")
            print("Popup lokasi ditutup.\n")
        except:
            print("Tidak ada popup lokasi.\n")

    def ambil_file_json_terbaru(self):
        folder = "cleaning_output"
        # Buat folder jika belum ada untuk menghindari error
        if not os.path.exists(folder):
            os.makedirs(folder)
            
        files = glob.glob(os.path.join(folder, "*.json"))
        if not files:
            print("PERINGATAN: Tidak ada file JSON di cleaning_output!")
            return []

        latest = max(files, key=os.path.getmtime)
        print(f"Menggunakan file input: {os.path.basename(latest)}")

        with open(latest, "r", encoding="utf-8") as f:
            data = json.load(f)

        print(f"Total data: {len(data)} record\n")
        return data

    def cek_dan_handle_popup(self, current_record=None):
        print("CEK POPUP: Mencari SweetAlert2...")
    
        try:
            self.wait_for_element_visible("#swal2-content", timeout=10)
            print("POPUP SweetAlert2 TERDETEKSI!")
        except:
            return "tidak_ada"
    
        time.sleep(2.5)
    
        try:
            # Ambil isi popup
            content = self.get_text("#swal2-content", timeout=6)
            try:
                title = self.get_text("#swal2-title", timeout=3)
            except:
                title = ""
            full_text = f"{title} {content}".lower()
            print(f"POPUP: {content.strip()}")
    
            # TENTUKAN JENIS POPUP
            is_error = any(k in full_text for k in ["kode: -2", "tidak sesuai", "tidak ditemukan", "gagal"])
            is_sukses = any(k in full_text for k in ["konfirmasi", "persetujuan", "bersedia", "setuju", "berhasil", "lanjut"])
    
            # KLIK TOMBOL YANG TEPAT
            if is_error:
                print("INI POPUP ERROR → Klik OK & SKIP")
                self.execute_script("document.querySelector('.swal2-confirm')?.click();")
                time.sleep(1.5)
                return "error"
    
            elif is_sukses:
                print("INI POPUP BERSEDIA → Simpan ke FILE OUTPUT SESI INI!")
    
                # Klik tombol Bersedia / Ya / OK
                self.execute_script("""
                    let btn = Array.from(document.querySelectorAll('button'))
                                  .find(b => /Bersedia|Ya|OK|Setuju/.test(b.textContent));
                    if (btn) btn.click();
                    else document.querySelector('.swal2-confirm')?.click();
                """)
                time.sleep(3)
    
                # === LOGIKA PENYIMPANAN SATU FILE PER SESI ===
                if current_record and self.file_output_sesi_ini:
                    
                    # 1. Baca data yang sudah ada di file sesi ini (jika ada)
                    data_existing = []
                    if os.path.exists(self.file_output_sesi_ini):
                        try:
                            with open(self.file_output_sesi_ini, "r", encoding="utf-8") as f:
                                data_existing = json.load(f)
                        except:
                            data_existing = []

                    # 2. Siapkan data baru
                    record_baru = current_record.copy()
                    record_baru["_waktu_sukses"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    # 3. Masukkan ke list
                    data_existing.append(record_baru)

                    # 4. Tulis ulang file sesi ini dengan data yang bertambah
                    with open(self.file_output_sesi_ini, "w", encoding="utf-8") as f:
                        json.dump(data_existing, f, ensure_ascii=False, indent=2)
        
                    print(f"SUKSES TOTAL → Data ke-{len(data_existing)} disimpan di: {os.path.basename(self.file_output_sesi_ini)}")
                else:
                    print("SUKSES, tapi record kosong atau nama file belum diset.")
                    
                return "bersedia"
    
            else:
                print("Popup lain → klik aja")
                self.execute_script("document.querySelector('.swal2-confirm')?.click();")
                return "tidak_dikenali"
    
        except Exception as e:
            print(f"Error: {e} → klik paksa")
            self.execute_script("document.querySelector('.swal2-confirm')?.click();")
            return "error"

    def isi_form_dari_data(self, data):
        if not data:
            print("Data kosong, melewati proses pengisian form.")
            return

        # === SETUP NAMA FILE OUTPUT UNTUK SESI INI ===
        # Nama file dibuat unik menggunakan timestamp saat ini
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nama_file = f"HASIL_RUN_{timestamp}.json"
        self.file_output_sesi_ini = os.path.join("siap JMO", nama_file)
        
        print(f"=== SESI BARU DIMULAI ===")
        print(f"Output sesi ini akan disimpan di: {self.file_output_sesi_ini}")
        print(f"Mulai isi {len(data)} data...\n")

        for i, record in enumerate(data, start=1):
            nama = record.get("Nama Pemilih", "Tanpa Nama")
            nik = record.get("no_identitas", "")
            kpj = record.get("kpj", "")

            print(f"[{i}] → {nama} | NIK: {nik}")

            try:
                # Clear dulu biar aman
                self.clear("input[placeholder='Isi Nomor E-KTP']")
                self.type("input[placeholder='Isi Nomor E-KTP']", nik)

                self.clear("input[placeholder='Isi Nomor KPJ']")
                self.type("input[placeholder='Isi Nomor KPJ']", kpj)

                self.clear("input[placeholder='Isi Nama sesuai KTP']")
                self.type("input[placeholder='Isi Nama sesuai KTP']", nama)
                self.press_keys("input[placeholder='Isi Nama sesuai KTP']", "\n")

                self.sleep(2)

                # Handle popup
                result = self.cek_dan_handle_popup(current_record=record)

                if result == "error":
                    print("SKIP → Data tidak valid\n")
                    continue
                elif result == "bersedia":
                    print("SUKSES → Data masuk file sesi ini!\n")
                else:
                    print("Lanjut ke data berikutnya...\n")

            except Exception as e:
                print(f"Gagal isi data ke-{i}: {e}\n")
                continue

        print(f"SEMUA DATA SELESAI DIPROSES! Cek file: {self.file_output_sesi_ini}")

    def test_isian_otomatis(self):
        url = "https://lapakasik.bpjsketenagakerjaan.go.id/?source=e419a6aed6c50fefd9182774c25450b333de8d5e29169de6018bd1abb1c8f89b"
        
        # Cek dulu apakah ada data sebelum buka browser
        data = self.ambil_file_json_terbaru()
        if not data:
            print("Tidak ada data untuk diproses. Stop.")
            return

        self.buka_url_dengan_retry(url)
        self.tutup_banner_otomatis()
        self.tunggu_popup_lokasi()
        self.isi_form_dari_data(data)

if __name__ == "__main__":
    pytest.main(["-v", "--headed", "--slow", "--browser=chrome", __file__])