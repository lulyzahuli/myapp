from flask import Flask, request, render_template, jsonify
import threading, json, os, time

app = Flask(__name__)

TOKENS_FILE = "tokens.json"

# ============================================
# Load dan simpan token client
# ============================================
def load_tokens():
    if os.path.exists(TOKENS_FILE):
        with open(TOKENS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_tokens(tokens):
    with open(TOKENS_FILE, "w") as f:
        json.dump(tokens, f, indent=2)

TOKENS = load_tokens()

# ============================================
# Fungsi otorisasi (auto-register)
# ============================================
def authorize_client(client_id, token):
    if client_id not in TOKENS:
        TOKENS[client_id] = token
        save_tokens(TOKENS)
        print(f"[INFO] Client baru terdaftar: {client_id} (token={token})")
        return True
    return TOKENS[client_id] == token

# ============================================
# Proses utama (dummy contoh proses)
# ============================================
def proses_sipp(client_id, angka_awal):
    hasil = []
    for i in range(100):
        angka = angka_awal + i
        log = f"[{client_id}] Loop ke-{i+1}, angka={angka}"
        hasil.append(log)
        print(log)
        time.sleep(0.05)
    print(f"[{client_id}] Selesai 100 loop.")
    with open(f"hasil_{client_id}.log", "w") as f:
        f.write("\n".join(hasil))

# ============================================
# Halaman utama dengan form input
# ============================================
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        client_id = request.form.get("client_id")
        token = request.form.get("token")
        angka_awal = int(request.form.get("angka_awal", "0"))

        if not authorize_client(client_id, token):
            return render_template("index.html", error="Token salah!", success=None)

        threading.Thread(target=proses_sipp, args=(client_id, angka_awal)).start()
        return render_template("index.html", success=f"Proses untuk {client_id} dimulai!", error=None)

    return render_template("index.html", error=None, success=None)

# ============================================
@app.route("/clients")
def daftar_client():
    """Lihat semua client yang sudah terdaftar"""
    return jsonify(TOKENS)

# ============================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
