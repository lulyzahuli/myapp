# LAPAK_ASIK_PRO.py → VERSI FINAL + URL BROWSER KELIATAN + 100% STABIL!
import tkinter as tk
from tkinter import scrolledtext, messagebox
import subprocess
import threading
import os
import json
from datetime import datetime

CONFIG_FILE = "config.json"

class LapakAsikPro:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("LAPAK ASIK BPJS - URL KELIATAN + STABIL 1000%")
        self.root.geometry("1550x980")
        self.root.configure(bg="#0d1117")

        self.process = None
        self.running = False

        # Tambah variabel untuk URL
        self.current_url = tk.StringVar()
        self.current_url.set("Belum ada browser")

        self.root.grid_rowconfigure(0, weight=4)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=3)

        self.create_ui()
        self.log("Bot siap! Klik START → browser buka → URL muncul di atas → isi captcha → klik LANJUT!", "blue")

    def create_ui(self):
        # === PANEL KIRI ===
        left = tk.Frame(self.root, bg="#161b22", width=420)
        left.grid(row=0, column=0, rowspan=2, sticky="nswe", padx=10, pady=10)
        left.grid_propagate(False)

        tk.Label(left, text="LAPAK ASIK", font=("Arial Black", 26, "bold"), fg="#00ff41", bg="#161b22").pack(pady=30)

        # Akun
        f = tk.LabelFrame(left, text=" AKUN ", fg="#58a6ff", bg="#161b22", font=("bold",12))
        f.pack(pady=15, padx=25, fill="x")
        tk.Label(f, text="Username:", fg="white", bg="#161b22").pack(anchor="w", padx=10)
        self.user = tk.Entry(f, font=("Consolas",12), bg="#21262d", fg="white")
        self.user.pack(fill="x", padx=10, pady=5)
        tk.Label(f, text="Password:", fg="white", bg="#161b22").pack(anchor="w", padx=10)
        self.pwd = tk.Entry(f, show="*", font=("Consolas",12), bg="#21262d", fg="white")
        self.pwd.pack(fill="x", padx=10, pady=5)
        tk.Button(f, text="SIMPAN", bg="#00ff41", fg="black", command=self.simpan).pack(pady=10)

        # Angka
        tk.Label(left, text="Angka Awal:", fg="white", bg="#161b22", font=14).pack(pady=(30,5))
        self.angka = tk.Entry(left, font=("Consolas",18), width=18, justify="center", bg="#21262d", fg="#c9d1d9")
        self.angka.pack(pady=5)
        self.angka.insert(0, "17016682062")

        # Tombol utama
        self.btn_start = tk.Button(left, text="START AUTO", font=("bold",20), bg="#00ff41", fg="black", height=2, width=18, command=self.mulai)
        self.btn_start.pack(pady=30)

        self.btn_lanjut = tk.Button(left, text="LANJUT SETELAH\nISI CAPTCHA", font=("bold",16), bg="#ff3333", fg="white", 
                                   height=3, width=22, state="disabled", command=self.lanjut)
        self.btn_lanjut.pack(pady=15)

        tk.Button(left, text="BUKA LAPORAN", bg="#00d4ff", fg="black", width=20, command=self.buka_laporan).pack(pady=10)

        # === PANEL KANAN + URL BAR ===
        right = tk.Frame(self.root, bg="#161b22")
        right.grid(row=0, column=1, sticky="nswe", padx=(0,10), pady=10)

        # URL BAR — INI YANG BARU!
        url_frame = tk.Frame(right, bg="#161b22")
        url_frame.pack(fill="x", pady=(0,10))
        tk.Label(url_frame, text="URL BROWSER:", font=("bold",14), fg="#58a6ff", bg="#161b22").pack(side="left", padx=15)
        tk.Label(url_frame, textvariable=self.current_url, font=("Consolas",11), fg="#00ff41", bg="#21262d", relief="sunken", anchor="w", padx=10).pack(side="left", fill="x", expand=True, padx=10)

        # Log
        tk.Label(right, text="LIVE LOG", font=("bold",16), fg="#58a6ff", bg="#161b22").pack(anchor="w", padx=15)
        self.logbox = scrolledtext.ScrolledText(right, font=("Consolas",11), bg="#010409", fg="#c9d1d9")
        self.logbox.pack(fill="both", expand=True, padx=15, pady=(0,10))

        # STOP DARURAT
        bottom = tk.Frame(self.root, bg="#161b22", height=120)
        bottom.grid(row=1, column=1, sticky="ew", padx=(0,10), pady=(0,10))
        bottom.grid_propagate(False)
        self.btn_stop = tk.Button(bottom, text="STOP DARURAT", font=("Arial",24,"bold"), bg="#ff0033", fg="white", 
                                  width=20, height=2, state="disabled", command=self.stop_darurat)
        self.btn_stop.pack(expand=True)

        # Styling log
        for tag, color in [("green","#00ff41"),("red","#ff6b6b"),("yellow","#ffaa00"),("blue","#58a6ff")]:
            self.logbox.tag_config(tag, foreground=color)

        # Load akun
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE) as f:
                d = json.load(f)
                self.user.insert(0, d.get("username",""))
                self.pwd.insert(0, d.get("password",""))

    def simpan(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"username": self.user.get(), "password": self.pwd.get()}, f)
        self.log("Akun disimpan!", "green")

    def buka_laporan(self):
        if os.path.exists("text_wa"):
            try: os.startfile("text_wa") if os.name == "nt" else subprocess.run(["xdg-open", "text_wa"], check=False)
            except: pass
        else:
            self.log("Belum ada laporan!", "red")

    def log(self, msg, color="white"):
        ts = datetime.now().strftime("%H:%M:%S")
        self.logbox.insert("end", f"[{ts}] {msg}\n", color)
        self.logbox.see("end")
        self.root.update_idletasks()

    def mulai(self):
        angka = self.angka.get().strip()
        if len(angka) < 8:
            messagebox.showerror("Error", "Angka minimal 8 digit!")
            return

        self.running = True
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal", bg="#ff0033")
        self.btn_lanjut.config(state="disabled")

        threading.Thread(target=self.jalankan_semua, args=(angka,), daemon=True).start()

    def jalankan_semua(self, angka):
        self.log("="*80, "blue")
        self.log(f"MULAI DARI {angka}", "yellow")

        # 1. gencmd2
        self.run_cmd(["python", "gencmd2.py"], input_text=angka)
        if not self.running: return

        # 2. sipp1 → update URL live
        self.current_url.set("https://sipp.bpjsketenagakerjaan.go.id/")
        self.log("Browser dibuka → URL: https://sipp.bpjsketenagakerjaan.go.id/", "yellow")
        self.log("Silakan isi captcha di browser → lalu klik tombol merah LANJUT!", "yellow")
        self.btn_lanjut.config(state="normal")
        self.run_cmd(["python", "sipp1.py"])
        if not self.running: return

        # 3. Script lain
        for script in ["cek", "clean", "test_lapak", "totext", "kirim_wa"]:
            if os.path.exists(f"{script}.py") and self.running:
                self.run_cmd(["python", f"{script}.py"])

        self.selesai()

    def lanjut(self):
        open("captcha_done.txt", "w").close()
        self.log("LANJUT! Proses KPJ dilanjutkan...", "green")
        self.btn_lanjut.config(state="disabled", text="SEDANG JALAN...")

    def stop_darurat(self):
        if not self.running: return
        self.running = False
        if self.process and self.process.poll() is None:
            self.process.kill()
        try: os.remove("captcha_done.txt")
        except: pass
        self.current_url.set("PROSES DIHENTIKAN")
        self.selesai()
        self.log("DARURAT STOP! Semua dimatikan!", "red")

    def run_cmd(self, cmd, input_text=None):
        if not self.running:
            return

        stdin = subprocess.PIPE if input_text else None
        self.process = subprocess.Popen(
            cmd,
            stdin=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )

        if input_text:
            self.process.stdin.write(input_text + "\n")
            self.process.stdin.flush()
            self.process.stdin.close()

        for line in self.process.stdout:
            if self.running and line.strip():
                self.log(line.strip())  # FIXED: self.log bukan self14.log

        self.process.wait()

    def selesai(self):
        self.running = False
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled", bg="#666")
        self.btn_lanjut.config(state="disabled", text="LANJUT SETELAH CAPTCHA")
        self.current_url.set("SELESAI! Laporan masuk text_wa")
        self.log("="*80, "green")
        self.log("SELESAI 100%! Laporan siap kirim WA!", "green")

if __name__ == "__main__":
    LapakAsikPro().root.mainloop()