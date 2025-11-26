import flet as ft
import subprocess
import threading
import os
import time
from datetime import datetime

# --- KONFIGURASI ---
# Set ke False jika ingin menjalankan script asli (membutuhkan file sipp1.py, dll)
# Set ke True untuk test tampilan UI saja
MODE_SIMULASI = True 

def main(page: ft.Page):
    page.title = "LAPAK ASIK BPJS — MANUAL MODE"
    page.window_width = 750
    page.window_height = 700
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0d1117"
    page.padding = 30
    page.scroll = "adaptive"

    # === LOG BOX ===
    log_box = ft.TextField(
        multiline=True,
        read_only=True,
        min_lines=10,
        max_lines=15,
        text_size=13,
        bgcolor="#161b22",
        color="#39d353", # Warna hijau terminal
        border_color="#30363d",
        cursor_color="white"
    )

    def log(msg):
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_box.value += f"[{timestamp}] {msg}\n"
        log_box.update()
        page.update()

    # === INPUT JUMLAH DATA ===
    input_jumlah = ft.TextField(
        label="Masukkan Jumlah Data",
        value="5000",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER,
        text_style=ft.TextStyle(color=ft.Colors.WHITE),
        bgcolor="#21262d",
        border_color="#30363d"
    )

    status_text = ft.Text("Siap! Masukkan jumlah → Klik PROSES", size=16, color=ft.colors.CYAN_400, weight="bold")

    # === FUNGSI LOGIKA ===
    def jalankan_semua():
        # Kunci tombol agar tidak di-spam
        btn_proses.disabled = True
        input_jumlah.disabled = True
        status_text.value = "⏳ SEDANG BERJALAN..."
        status_text.color = ft.colors.ORANGE_400
        page.update()

        jumlah = input_jumlah.value.strip()
        if not jumlah.isdigit():
            jumlah = "5000"
        
        log(f"⚡ Memulai proses untuk {int(jumlah):,} data...")

        # 1. Simpan Jumlah Data
        folder_path = "trans_angka"
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            log(f"📁 Folder '{folder_path}' dibuat.")

        try:
            with open(f"{folder_path}/jumlah_data.txt", "w") as f:
                f.write(jumlah)
            log("💾 Config: Jumlah data disimpan.")
        except Exception as e:
            log(f"❌ Gagal simpan config: {e}")

        # 2. Daftar Script Eksekusi
        scripts = [
            "trans_angka/gen_cmd",
            "sipp1",
            "cek",
            "clean",
            "test_lapak"
        ]

        for script in scripts:
            file_py = f"{script}.py"
            
            # --- BLOK EKSEKUSI ---
            if MODE_SIMULASI:
                # Mode Test UI (Tanpa file asli)
                log(f"🚀 [SIMULASI] Menjalankan {file_py}...")
                time.sleep(1.5) # Pura-pura loading
                log(f"✅ [SIMULASI] {file_py} Selesai.")
            else:
                # Mode Asli (Real Production)
                if not os.path.exists(file_py):
                    log(f"⚠️ File tidak ditemukan: {file_py} → Skip")
                    continue

                log(f"🚀 Menjalankan shell: {file_py}")
                try:
                    # Menggunakan python dari environment yang sama
                    result = subprocess.run(
                        ["python", file_py],
                        capture_output=True,
                        text=True,
                        timeout=7200 # 2 Jam timeout
                    )
                    
                    if result.returncode == 0:
                        log(f"✅ {file_py} → SUKSES!")
                        # Opsional: Tampilkan output script jika perlu
                        # log(result.stdout[:200]) 
                    else:
                        log(f"❌ {file_py} → GAGAL!")
                        log(f"Error Log: {result.stderr[-500:]}") # Ambil 500 char terakhir error
                except Exception as e:
                    log(f"💀 Error System saat eksekusi {file_py}: {e}")

        # 3. Finalisasi
        log("🎉 SEMUA PROSES SELESAI!")
        log("📲 Laporan dikirim ke WA Sendiri.")
        status_text.value = "✅ SELESAI! Silakan cek WA."
        status_text.color = ft.colors.GREEN_400
        
        # Buka folder hasil jika ada
        target_folder = "text_wa"
        if os.path.exists(target_folder):
            log(f"📂 Membuka folder {target_folder}...")
            try:
                if os.name == "nt": # Windows
                    os.startfile(target_folder)
                else: # Linux/Mac
                    os.system(f"xdg-open {target_folder}")
            except:
                pass
        
        # Buka kunci tombol
        btn_proses.disabled = False
        input_jumlah.disabled = False
        page.update()

    def mulai_proses(e):
        threading.Thread(target=jalankan_semua, daemon=True).start()

    # === TOMBOL UTAMA ===
    btn_proses = ft.ElevatedButton(
        text="PROSES SEKARANG",
        icon=ft.Icons.PLAY_CIRCLE_FILLED, # FIX: 'Icons' -> 'icon'
        width=400,
        height=80,
        style=ft.ButtonStyle(
            bgcolor={
                ft.MaterialState.DEFAULT: ft.Colors.GREEN_600,
                ft.MaterialState.HOVERED: ft.Colors.GREEN_500,
                ft.MaterialState.DISABLED: ft.Colors.GREY_700,
            },
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=15),
        ),
        on_click=mulai_proses
    )

    # === LAYOUT ===
    header = ft.Column([
        ft.Text("LAPAK ASIK MANUAL", size=35, weight="bold", color=ft.colors.GREEN_400),
        ft.Text("Dashboard Kontrol Automasi BPJS", size=16, color=ft.colors.GREY_400),
        ft.Divider(color=ft.colors.GREY_800),
    ], spacing=5, alignment="center", horizontal_alignment="center")

    control_panel = ft.Container(
        content=ft.Column([
            ft.Text("Konfigurasi Data:", weight="bold", size=14, color="white"),
            input_jumlah,
            ft.Container(height=20),
            btn_proses,
            ft.Container(height=10),
            status_text
        ], horizontal_alignment="center"),
        padding=20,
        bgcolor="#1c2128",
        border_radius=15,
        border=ft.border.all(1, "#30363d")
    )

    log_panel = ft.Column([
        ft.Text("Terminal Log:", weight="bold", size=14, color="white"),
        log_box
    ])

    # Menyusun halaman
    page.add(
        header,
        ft.Container(control_panel, alignment=ft.alignment.center),
        ft.Divider(height=20, color="transparent"),
        log_panel
    )

if __name__ == "__main__":
    # Jika ingin mode window desktop biasa, hapus view=ft.WEB_BROWSER
    try:
        ft.app(target=main)
    except Exception as e:
        print(f"Error: {e}")