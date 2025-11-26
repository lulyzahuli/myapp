import time

def aktifkan_detektor_swal(sb):
    """
    Pasang detektor swal() dan observer DOM untuk modal SweetAlert.
    Setiap kali swal() atau modal swal muncul, dicatat di window.__swalLogs.
    """
    js_hook = """
    (function() {
        // Hindari double hook
        if (window.__swalHooked) return;
        window.__swalHooked = true;
        window.__swalLogs = [];
        
        // Hook swal() JS
        const oldSwal = window.swal;
        if (typeof oldSwal === 'function') {
            window.swal = function(...args) {
                const time = new Date().toISOString();
                const stack = new Error().stack.split("\\n").slice(2, 6).join("\\n");
                const log = { waktu: time, argumen: args, pemanggil: stack };
                console.group(" SweetAlert Detected!");
                console.log(" Waktu:", time);
                console.log(" Argumen:", args);
                console.log(" Pemanggil:", stack);
                console.groupEnd();
                window.__swalLogs.push(log);
                return oldSwal.apply(this, args);
            };
        }

        // Observer DOM kalau swal modal muncul
        const observer = new MutationObserver((mutations) => {
            for (const m of mutations) {
                m.addedNodes.forEach(n => {
                    if (n.classList && n.classList.contains('swal2-container')) {
                        const time = new Date().toISOString();
                        console.log(" Modal SweetAlert muncul:", time);
                        window.__swalLogs.push({ waktu: time, html: n.outerHTML });
                    }
                });
            }
        });
        observer.observe(document.body, { childList: true, subtree: true });
    })();
    """
    try:
        sb.execute_script(js_hook)
        print(" Detektor swal() otomatis aktif di browser.")
    except Exception as e:
        print(f" Gagal memasang detektor swal: {e}")
        
        
def tutup_baner(sb):
    """
    Menutup banner/modal yang punya tombol <button class='close'>×</button>.
    Deteksi otomatis dan klik dengan aman.
    """
    print(" Mendeteksi banner dengan tombol close...")

    try:
        # Tunggu tombol muncul
        sb.wait_for_element_visible("button.close", timeout=5)
        btn = sb.find_element("button.close")

        # Pastikan tombol terlihat di layar
        sb.scroll_to(btn)
        sb.sleep(0.3)

        # Coba klik biasa dulu
        try:
            sb.click("button.close")
            print(" Tombol  berhasil diklik (metode biasa).")
            return
        except Exception:
            pass

        # Kalau masih gagal, pakai JS click
        try:
            sb.execute_script("document.querySelector('button.close')?.click()")
            print(" Tombol berhasil diklik (pakai JS).")
            return
        except Exception as e:
            print(f" Klik pakai JS gagal: {e}")

    except Exception as e:
        print(f"Tidak ada banner yang muncul atau tidak ditemukan tombol close: {e}")



def ambil_log_swal(sb):
    """
    Ambil semua log swal yang sudah terdeteksi dari browser.
    """
    try:
        logs = sb.execute_script("return window.__swalLogs || []")
        print(f" Ditemukan {len(logs)} event swal() di halaman.")
        return logs
    except Exception as e:
        print(f" Tidak bisa mengambil log swal: {e}")
        return []


def scroll_halaman(sb):
    scroll_height = sb.execute_script("return document.body.scrollHeight")

    print(" Scroll ke bawah perlahan...")
    for y in range(0, scroll_height, 150):
        sb.execute_script(f"window.scrollTo(0, {y});")
        sb.sleep(0.4)

    print(" Scroll ke atas perlahan...")
    for y in range(scroll_height, -1, -150):
        sb.execute_script(f"window.scrollTo(0, {y});")
        sb.sleep(0.4)

    print(" Selesai scroll ke atas dan bawah.")


def klik_mutasi_data(sb):
    print(" Mencari elemen 'Mutasi Data'...")
    aktifkan_detektor_swal(sb)
    try:
        sb.wait_for_element_visible("//span[contains(text(), 'Mutasi Data')]", timeout=15)
        print(" Hover ke ikon 'Mutasi Data'...")
        sb.hover("//span[contains(text(), 'Mutasi Data')]/preceding-sibling::i")
        sb.sleep(1.5)
        sb.click("//span[contains(text(), 'Mutasi Data')]/preceding-sibling::i")
        print(" Klik pada ikon 'Mutasi Data' berhasil.")
    except Exception as e:
        print(f"⚠️ Gagal menemukan atau mengklik 'Mutasi Data': {e}")
    ambil_log_swal(sb)

def klik_tombol_edit(sb):
    print("🔎 Mencari tombol 'Edit' di tabel data...")
    aktifkan_detektor_swal(sb)
    try:
        sb.wait_for_ready_state_complete()
        sb.scroll_to_bottom()
        sb.sleep(1)
        sb.wait_for_element_visible(
            "#list-data-table > tbody > tr:nth-child(1) > td.text-center.actions > a:nth-child(1)",
            timeout=15
        )
        sb.hover("#list-data-table > tbody > tr:nth-child(1) > td.text-center.actions > a:nth-child(1)")
        sb.sleep(0.5)
        sb.click("#list-data-table > tbody > tr:nth-child(1) > td.text-center.actions > a:nth-child(1)")
        print(" Klik tombol 'Edit' berhasil, menunggu respon AJAX...")
        sb.sleep(2)
        sb.wait_for_ready_state_complete()
        print(" Respons AJAX sepertinya sudah selesai dimuat.")
    except Exception as e:
        print(f" Gagal menemukan atau mengklik tombol 'Edit': {e}")
    ambil_log_swal(sb)

def klik_tombol_ok(sb):
    print(" Menunggu tombol 'OK' di modal SweetAlert...")
    aktifkan_detektor_swal(sb)
    try:
        sb.wait_for_element_visible(".swal2-confirm", timeout=10)
        sb.sleep(0.5)
        sb.hover(".swal2-confirm")
        sb.click(".swal2-confirm")
        print(" Tombol 'OK' di SweetAlert berhasil diklik!")
        sb.sleep(1)
        sb.wait_for_ready_state_complete()
    except Exception as e:
        print(f" Gagal klik tombol 'OK' di SweetAlert: {e}")
    ambil_log_swal(sb)

def klik_tombol_ya(sb):
    print(" Menunggu tombol 'Ya' di modal SweetAlert...")
    aktifkan_detektor_swal(sb)
    try:
        sb.wait_for_ready_state_complete()
        sb.sleep(0.5)
        sb.wait_for_element_visible(".swal2-confirm", timeout=10)
        sb.hover(".swal2-confirm")
        sb.sleep(0.3)
        sb.click(".swal2-confirm")
        print(" Tombol 'Ya' berhasil diklik!")
        sb.sleep(1)
        sb.wait_for_ready_state_complete()
        print(" Respons setelah klik 'Ya' telah selesai dimuat.")
    except Exception as e:
        print(f" Gagal klik tombol 'Ya' di SweetAlert: {e}")
    ambil_log_swal(sb)

def tambah_tk(sb):
    print(" Mencari tombol 'Tambah TK' di halaman...")
    aktifkan_detektor_swal(sb)
    try:
        sb.wait_for_ready_state_complete()
        sb.sleep(0.5)
        sb.wait_for_element_visible("#btn-tambah-tk", timeout=10)
        sb.hover("#btn-tambah-tk")
        sb.sleep(0.3)
        sb.click("#btn-tambah-tk")
        print(" Tombol 'Tambah TK' berhasil diklik!")
        sb.sleep(1)
        sb.wait_for_ready_state_complete()
        sb.tutup_baner()
        print(" Respons setelah klik 'Tambah TK' selesai dimuat.")
    except Exception as e:
        print(f" Gagal klik tombol 'Tambah TK': {e}")
    ambil_log_swal(sb)
    
    
def klik_tombol_pilih(sb):
    print(" Mencoba klik tombol 'Pilih' di SweetAlert modal...")

    try:
        # Pastikan overlay container benar-benar aktif
        sb.wait_for_element_visible(".swal2-container", timeout=10)
        sb.wait_for_element_visible(".swal2-modal", timeout=10)
        sb.sleep(0.5)  # beri waktu animasi selesai

        # Scroll ke tombol
        sb.scroll_to("button.swal2-confirm")

        # Klik via JavaScript agar mengabaikan overlay
        sb.execute_script("""
            const btns = [...document.querySelectorAll('button.swal2-confirm')];
            const btn = btns.find(b => b.textContent.trim().toLowerCase().includes('pilih'));
            if (btn) { btn.click(); }
        """)
        print(" Tombol 'Pilih' diklik via JavaScript.")
    except Exception as e:
        print(f" Gagal klik tombol 'Pilih': {e}")



def pilih_tambah_individu(sb):
    print(" Aksi: Mengisi modal SweetAlert 'Pilihan tambah tenaga kerja'")
    aktifkan_detektor_swal(sb)
    tutup_baner(sb)
    try:
        # Tunggu modal swal muncul
        sb.wait_for_element_visible(".swal2-modal", timeout=10)
        print(" Modal SweetAlert terdeteksi.")

        # Klik checkbox persetujuan
        sb.wait_for_element_visible("#persetujuan", timeout=10)
        sb.click("#persetujuan")
        print(" Checkbox 'Saya setuju' berhasil diklik.")

        # Pilih radio individu
        sb.wait_for_element_visible("input[name='swal2-radio'][value='individu']", timeout=10)
        sb.click("input[name='swal2-radio'][value='individu']")
        print(" Radio 'TAMBAH INDIVIDU' berhasil dipilih.")

        # 🔍 Deteksi apakah muncul banner tambahan (biasanya modal dengan tombol .close)
        sb.sleep(0.5)

        tutup_baner(sb)

        # Klik tombol Pilih
        klik_tombol_pilih(sb)

        # Tunggu proses swal selesai
        sb.sleep(1.5)
        sb.wait_for_ready_state_complete()
        print(" Modal SweetAlert selesai diproses.")

    except Exception as e:
        print(f" Terjadi kesalahan saat mengisi modal SweetAlert: {e}")

    ambil_log_swal(sb)
    
def scroll_dan_hover_tombol_sudah(sb):
    """
    Scroll dan hover ke tombol yang teks-nya mengandung 'Sudah'
    """
    try:
        # cari tombol dengan teks "Sudah"
        tombol_selector = "//button[contains(normalize-space(.), 'Sudah')]"
        sb.wait_for_element_visible(tombol_selector, timeout=10)

        # scroll ke posisi tombol
        sb.scroll_to(tombol_selector)
        sb.sleep(0.5)

        # lakukan hover agar terlihat aktif (misal jika accordion butuh hover)
        sb.hover_and_click(tombol_selector, click=False)
        print(" Berhasil scroll dan hover ke tombol 'Sudah'.")
        return True

    except Exception as e:
        print(f" Gagal scroll/hover ke tombol 'Sudah': {e}")
        return False


def klik_tombol_sudah(sb):
    """
    Klik tombol 'Sudah' yang memiliki ikon mdi-account-check menggunakan JavaScript langsung,
    lalu fokuskan ke input dengan placeholder 'Input No KPJ'.
    """
    scroll_dan_hover_tombol_sudah(sb)
    print(" Mencoba klik tombol 'Sudah' menggunakan JavaScript...")

    try:
        sb.wait_for_ready_state_complete()
        sb.sleep(0.5)

        # Klik tombol 'Sudah' via JavaScript
        sb.execute_script("""
            const el = [...document.querySelectorAll('button.btn.btn-primary')]
                .find(btn => btn.textContent.trim().includes('Sudah') ||
                             btn.querySelector('i.mdi-account-check'));
            if (el) {
                el.scrollIntoView({behavior: 'smooth', block: 'center'});
                el.click();
                console.log(" Tombol 'Sudah' berhasil diklik via JS.");
            } else {
                console.log(" Tombol 'Sudah' tidak ditemukan di halaman.");
            }
        """)

        sb.sleep(1)

        # Fokus otomatis ke input dengan placeholder "Input No KPJ"
        print(" Mencoba fokus ke input dengan placeholder 'Input No KPJ'...")
        sb.execute_script("""
            const input = document.querySelector("input[placeholder='Input No KPJ']");
            if (input) {
                input.scrollIntoView({behavior: 'smooth', block: 'center'});
                input.focus();
                console.log(" Fokus berhasil ke input 'Input No KPJ'.");
            } else {
                console.log(" Input 'Input No KPJ' tidak ditemukan.");
            }
        """)

        sb.sleep(0.5)
        sb.wait_for_ready_state_complete()
        print(" Aksi klik tombol 'Sudah' dan fokus input selesai dijalankan.")

    except Exception as e:
        print(f" Gagal klik tombol 'Sudah' atau fokus ke input: {e}")


def isi_input_kpj(sb, kpj):
    print(" Mengisi input 'No KPJ'...")

    try:
        # 1️⃣ Pastikan accordion terbuka terlebih dahulu
        accordion_open = sb.is_element_visible("#kpj")
        if not accordion_open:
            print("⚠️ Accordion tertutup — membuka dengan klik tombol 'Sudah'...")
            try:
                sb.click("//button[contains(., 'Sudah')]")
                sb.wait_for_element_visible("#kpj", timeout=10)
                print(" Accordion berhasil dibuka.")
            except Exception:
                print(" Gagal membuka accordion, lanjut ke loop berikutnya.")
                return False

        # 2️⃣ Setelah terbuka, baru isi input KPJ
        sb.scroll_to("#kpj")
        #sb.sleep(0.3)
        sb.clear("#kpj")
        sb.type("#kpj", str(kpj))
        print(f" Nomor KPJ '{kpj}' berhasil diketik.")

        # 3️⃣ Pastikan tidak tertutup kembali (misalnya setelah input)
        sb.sleep(0.8)
        sb.wait_for_ready_state_complete()
        klik_tombol_lanjut(sb)

        if not sb.is_element_visible("#kpj"):
            print(" Accordion tertutup kembali setelah input.")
        else:
            print(" Accordion tetap terbuka.")

        return True

    except Exception as e:
        print(f" Gagal mengisi input KPJ: {e}")
        return False


    except Exception as e:
        print(f" Gagal mengetik ke input #kpj: {e}")
        return False




def klik_tombol_lanjut(sb):
    print(" Mencari dan mengklik tombol 'Lanjut'...")
    try:
        sb.wait_for_element_visible(
            "//button[contains(., 'Lanjut') and .//i[contains(@class, 'mdi-account-check')]]",
            timeout=10
        )
        sb.scroll_to("//button[contains(., 'Lanjut') and .//i[contains(@class, 'mdi-account-check')]]")
        sb.sleep(0.5)
        sb.hover("//button[contains(., 'Lanjut') and .//i[contains(@class, 'mdi-account-check')]]")
        sb.sleep(0.3)
        sb.click("//button[contains(., 'Lanjut') and .//i[contains(@class, 'mdi-account-check')]]")
        print(" Tombol 'Lanjut' berhasil diklik.")
        sb.sleep(1.5)
        sb.wait_for_ready_state_complete()
        print(" Respons setelah klik 'Lanjut' selesai dimuat.")
    except Exception as e:
        print(f" Gagal klik tombol 'Lanjut': {e}")


def klik_tombol_lanjutkan(sb):
    print(" Mencari dan mengklik tombol 'Lanjutkan' di modal SweetAlert...")
    try:
        sb.wait_for_element_visible(".swal2-modal", timeout=10)
        sb.wait_for_element_visible(
            "//button[contains(@class, 'swal2-confirm') and contains(., 'Lanjutkan')]",
            timeout=10
        )
        sb.scroll_to("//button[contains(@class, 'swal2-confirm') and contains(., 'Lanjutkan')]")
        sb.sleep(0.4)
        sb.hover("//button[contains(@class, 'swal2-confirm') and contains(., 'Lanjutkan')]")
        sb.sleep(0.3)
        sb.click("//button[contains(@class, 'swal2-confirm') and contains(., 'Lanjutkan')]")
        print(" Tombol 'Lanjutkan' berhasil diklik.")
        sb.sleep(1.5)
        sb.wait_for_ready_state_complete()
        print(" Respons setelah klik 'Lanjutkan' selesai dimuat.")
    except Exception as e:
        print(f"⚠️ Gagal klik tombol 'Lanjutkan': {e}")


def go_to_back_page(sb):
    sb.go_back()
    sb.wait_for_ready_state_complete()


import os
import json
import datetime
from bs4 import BeautifulSoup

# === variabel global untuk satu sesi ===
SESSION_DATA = []      # menampung semua hasil form dalam 1 sesi
SESSION_FILE = None    # nama file JSON sesi aktif


def init_session_file(output_dir="data_hasil"):
    """Inisialisasi file JSON baru per sesi dengan timestamp."""
    global SESSION_FILE
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    SESSION_FILE = os.path.join(output_dir, f"data_hasil_{timestamp}.json")
    print(f"🆕 Membuat file hasil sesi baru: {SESSION_FILE}")



# =======================================================
def proses_swal_berhasil(sb, selector_form="form"):
    """Klik tombol 'Lanjutkan' swal jika ada, scrap modal & form, simpan ke file sesi."""
    global SESSION_DATA, SESSION_FILE
    try:
        # --- Ambil teks swal sebelum diklik ---
        sb.wait_for_element_visible("//div[contains(@class, 'swal2-content')]", timeout=10)
        swal_text = sb.get_text("//div[contains(@class, 'swal2-content')]").strip()

        # Ambil nama setelah "atas nama" dan sebelum "terdaftar"
        nama_tk = ""
        if "atas nama" in swal_text and "terdaftar" in swal_text:
            nama_tk = swal_text.split("atas nama")[1].split("terdaftar")[0].strip()

        print(f"📋 Nama terdeteksi dari swal: {nama_tk}")

        # Klik tombol lanjutkan
        sb.wait_for_element_visible("//button[contains(., 'Lanjutkan')]", timeout=10)
        sb.click("//button[contains(., 'Lanjutkan')]")
        print("🟢 Tombol 'Lanjutkan' berhasil diklik. Mulai scraping data...")

        sb.wait_for_ready_state_complete()
        sb.sleep(1.5)

        # === SCRAP FORM ===
        data = {"nama_tk": nama_tk}
        try:
            sb.wait_for_element_visible(selector_form, timeout=5)
            elements = (
                sb.find_elements(f"{selector_form} input")
                + sb.find_elements(f"{selector_form} select")
                + sb.find_elements(f"{selector_form} textarea")
            )

            for el in elements:
                nama = el.get_attribute("name") or el.get_attribute("id")
                if not nama:
                    continue

                try:
                    nilai = sb.get_value(f"#{nama}")
                except Exception:
                    nilai = el.get_attribute("value") or ""

                data[nama] = (nilai or "").strip()

        except Exception as e:
            print(f"⚠️ Gagal ambil data form (metode SeleniumBase): {e}")
            try:
                html = sb.get_attribute(selector_form, "outerHTML")
                soup = BeautifulSoup(html, "html.parser")
                for tag in soup.find_all(["input", "select", "textarea"]):
                    nama = tag.get("name") or tag.get("id")
                    if not nama:
                        continue
                    nilai = tag.get("value", "")
                    data[nama] = nilai.strip()
            except Exception as e:
                print(f" Gagal parsing HTML manual: {e}")

        # === FILTER CEK EMAIL ===
        email_value = data.get("email", "").strip()
        if email_value:
            print(f"📭 Dilewati: field email terisi ({email_value}), data tidak disimpan.")
            return None

        print("📩 Field email kosong — lanjutkan penyimpanan data hasil scrap.")

        # === TAMBAHKAN KE HASIL SESI ===
        SESSION_DATA.append(data)

        # Simpan langsung setiap kali (autosave aman)
        if SESSION_FILE:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(SESSION_DATA, f, ensure_ascii=False, indent=2)
            print(f"💾 Data ditambahkan ke {SESSION_FILE}")

    except Exception as e:
        print(f"❌ Terjadi kesalahan saat proses swal: {e}")

        # === TAMBAHKAN KE HASIL SESI ===
        SESSION_DATA.append(data)

        # Simpan langsung setiap kali (autosave aman)
        if SESSION_FILE:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(SESSION_DATA, f, ensure_ascii=False, indent=2)
            print(f"💾 Data ditambahkan ke {SESSION_FILE}")

    except Exception as e:
        print(f"❌ Terjadi kesalahan saat proses swal: {e}")
