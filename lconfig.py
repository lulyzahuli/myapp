# LAPAK_ASIK_CONFIG.py → FITUR SETTING USER/PASS + MULTI AKUN + SIAP JADI .EXE!
import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import subprocess
import threading
import os
import json
from datetime import datetime

CONFIG_FILE = "config.json"

# Default config kalau belum ada
DEFAULT_CONFIG = {
    "accounts": [
        {"name": "Akun Utama", "username": "", "password": ""},
        {"name": "Akun Cadangan", "username": "", "password": ""}
    ],
    "last_used": 0
}

class LapakAsikConfig:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("LAPAK ASIK BPJS - CONFIG + FULL AUTO")
        self.root.geometry("1000x800")
        self.root.configure(bg="#0d1117")
        self.root.resizable(True, True)

        self.load_config()
        self.setup_ui()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
            except:
                self.config = DEFAULT_CONFIG
        else:
            self.config = DEFAULT_CONFIG
            self.save_config()

    def save_config(self):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)

    def setup_ui(self):
        # === JUDUL ===
        tk.Label(self.root, text="LAPAK ASIK BPJS", font=("Courier", 28, "bold"), fg="#00ff41", bg="#0d1117").pack(pady=20)
        tk.Label(self.root, text="Setting Akun + Full Automation", font=("Helvetica", 14), fg="#58a6ff", bg="#0d1117").pack()

        # === FRAME SETTING AKUN ===
        setting_frame = tk.LabelFrame(self.root, text=" SETTING AKUN LOGIN ", font=("Helvetica", 14, "bold"), fg="#58a6ff", bg="#161b22", padx=20, pady=20)
        setting_frame.pack(pady=20, padx=30, fill="x")

        # Pilih akun
        tk.Label(setting_frame, text="Pilih Akun:", fg="white", bg="#161b22", font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", pady=5)
        self.combo_akun = ttk.Combobox(setting_frame, values=[acc["name"] for acc in self.config["accounts"]], state="readonly", width=30)
        self.combo_akun.current(self.config["last_used"])
        self.combo_akun.grid(row=0, column=1, padx=10, pady=5)
        self.combo_akun.bind("<<ComboboxSelected>>", self.pilih_akun)

        # Username & Password
        tk.Label(setting_frame, text="Username:", fg="white", bg="#161b22").grid(row=1, column=0, sticky="w", pady=8)
        self.entry_user = tk.Entry(setting_frame, font=("Consolas", 14), width=35, bg="#21262d", fg="white")
        self.entry_user.grid(row=1, column=1, padx=10, pady=8)

        tk.Label(setting_frame, text="Password:", fg="white", bg="#161b22").grid(row=2, column=0, sticky="w", pady=8)
        self.entry_pass = tk.Entry(setting_frame, show="*", font=("Consolas", 14), width=35, bg="#21262d", fg="white")
        self.entry_pass.grid(row=2, column=1, padx=10, pady=8)

        # Tombol simpan & tambah akun
        btn_frame = tk.Frame(setting_frame, bg="#161b22")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        tk.Button(btn_frame, text="SIMPAN AKUN INI", bg="#00ff41", fg="black", font=("bold"), command=self.simpan_akun).pack(side="left", padx=10)
        tk.Button(btn_frame, text="TAMBAH AKUN BARU", bg="#ffaa00", command=self.tambah_akun).pack(side="left", padx=10)

        # Load akun pertama
        self.pilih_akun()

        # === INPUT ANGKA ===
        tk.Label(self.root, text="ANGKA AWAL UNTUK GENERATE:", fg="white", bg="#0d1117", font=("Helvetica", 14)).pack(pady=10)
        self.entry_angka = tk.Entry(self.root, font=("Consolas", 20), width=25, justify="center", bg="#21262d", fg="#c9d1d9")
        self.entry_angka.pack(pady=10)
        self.entry_angka.insert(0, "17016682062")

        # === TOMBOL UTAMA ===
        self.btn_gas = tk.Button(self.root, text="GAS POL!\nFULL AUTO MODE", font=("Helvetica", 20, "bold"),
                                 bg="#00ff41", fg="black", height=3, width=40, command=self.start_auto)
        self.btn_gas.pack(pady=30)

        self.btn_captcha = tk.Button(self.root, text="LANJUT SETELAH ISI CAPTCHA", font=("Helvetica", 16, "bold"),
                                     bg="#ff4444", fg="white", state="disabled", command=self.captcha_done)
        self.btn_captcha.pack(pady=10)

        self.status = tk.Label(self.root, text="Siap! Setting akun → masukkan angka → klik GAS POL!", fg="#58a6ff", bg="#0d1117", font=("Helvetica", 14))
        self.status.pack(pady=15)

        # === LOG ===
        log_frame = tk.LabelFrame(self.root, text=" LOG REAL-TIME ", font=("Helvetica", 13, "bold"), fg="#58a6ff", bg="#161b22")
        log_frame.pack(pady=20, padx=30, fill="both", expand=True)
        self.logbox = scrolledtext.ScrolledText(log_frame, font=("Consolas", 11), bg="#010409", fg="#c9d1d9")
        self.logbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.captcha_ok = False
        self.log("Bot siap! Setting akun dulu → lalu klik GAS POL!")

    def log(self, msg):
        self.logbox.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
        self.logbox.see("end")
        self.root.update()

    def pilih_akun(self, event=None):
        idx = self.combo_akun.current()
        if idx >= 0:
            acc = self.config["accounts"][idx]
            self.entry_user.delete(0, "end")
            self.entry_user.insert(0, acc["username"])
            self.entry_pass.delete(0, "end")
            self.entry_pass.insert(0, acc["password"])

    def simpan_akun(self):
        idx = self.combo_akun.current()
        if idx < 0:
            messagebox.showwarning("Pilih akun dulu!")
            return
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        if not username or not password:
            messagebox.showerror("Error", "Username & password harus diisi!")
            return

        self.config["accounts"][idx]["username"] = username
        self.config["accounts"][idx]["password"] = password
        self.config["last_used"] = idx
        self.save_config()
        self.log(f"Akun '{self.config['accounts'][idx]['name']}' berhasil disimpan!")
        messagebox.showinfo("Sukses", "Akun berhasil disimpan!")

    def tambah_akun(self):
        nama = tk.simpledialog.askstring("Nama Akun", "Masukkan nama akun baru:")
        if nama:
            self.config["accounts"].append({"name": nama, "username": "", "password": ""})
            self.combo_akun["values"] = [acc["name"] for acc in self.config["accounts"]]
            self.combo_akun.current(len(self.config["accounts"])-1)
            self.save_config()
            self.log(f"Akun baru '{nama}' ditambahkan!")

    def start_auto(self):
        if not any(acc["username"] and acc["password"] for acc in self.config["accounts"]):
            messagebox.showerror("Error", "Setting akun dulu bro!")
            return
        angka = self.entry_angka.get().strip()
        if len(angka) < 3 or not angka.isdigit():
            messagebox.showerror("Error", "Angka minimal 3 digit!")
            return

        # Simpan akun yang sedang dipakai ke environment
        idx = self.combo_akun.current()
        os.environ["LAPAK_USER"] = self.config["accounts"][idx]["username"]
        os.environ["LAPAK_PASS"] = self.config["accounts"][idx]["password"]

        threading.Thread(target=self.run_all, args=(angka,), daemon=True).start()

    def run_all(self, angka):
        self.btn_gas.config(state="disabled")
        self.log(f"START FULL AUTO dengan akun: {self.config['accounts'][self.combo_akun.current()]['name']}")

        # gencmd2
        r = subprocess.run(["python", "gencmd2.py"], input=angka, text=True, capture_output=True)
        self.log(r.stdout or r.stderr)

        # sipp1
        self.status.config(text="Isi captcha → klik tombol merah!", fg="orange")
        self.btn_captcha.config(state="normal")
        self.captcha_ok = False
        subprocess.Popen(["python", "sipp1.py"])

        while not self.captcha_ok:
            time.sleep(0.5)

        # Lanjut
        for s in ["cek", "clean", "test_lapak"]:
            if os.path.exists(f"{s}.py"):
                p = subprocess.Popen(["python", f"{s}.py"], stdout=subprocess.PIPE, text=True)
                for line in p.stdout: self.log(line.strip())
                p.wait()

        self.log("SELESAI TOTAL! Laporan masuk WA")
        self.status.config(text="SELESAI BRO! GANTI AKUN → GAS LAGI!", fg="#00ff41")
        self.btn_gas.config(state="normal")
        self.btn_captcha.config(state="disabled")
        messagebox.showinfo("JOSS!", "Semua selesai!")

    def captcha_done(self):
        self.log("Captcha selesai! Lanjut otomatis...")
        self.captcha_ok = True
        self.btn_captcha.config(state="disabled")

if __name__ == "__main__":
    from tkinter import simpledialog
    LapakAsikConfig().root.mainloop()