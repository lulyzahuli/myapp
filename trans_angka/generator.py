import os
import time
import json
import pandas as pd
import streamlit as st
import subprocess
from cak import transform_number

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def run():
    st.title("🔢 Aplikasi Modular Generate Angka")
    st.write("Transformasi angka otomatis 1000 kali per sesi dan lanjut dari hasil terakhir.")

    # === Inisialisasi session state ===
    if "last_number" not in st.session_state:
        st.session_state.last_number = ""
    if "file_index" not in st.session_state:
        st.session_state.file_index = 0

    # === Input awal ===
    input_num = st.text_input(
        "Masukkan angka awal (minimal 3 digit):",
        value=st.session_state.last_number,
        max_chars=11
    )

    # === Tombol kontrol ===
    col1, col2 = st.columns([3, 1])
    with col1:
        start_button = st.button("▶️ Mulai Proses 1000 Loop")
    with col2:
        process_button = st.button("🚀 Jalankan sipp1.py")

    total_loops = 1000
    progress = st.progress(0)
    progress_text = st.empty()
    info = st.empty()

    if start_button:
        if not input_num or len(input_num) < 3:
            st.error("⚠️ Harap masukkan angka minimal 3 digit.")
            return

        results = []
        current_num = input_num

        start_time = time.time()
        for i in range(1, total_loops + 1):
            try:
                current_num = transform_number(current_num)
            except ValueError as e:
                st.error(f"❌ Error transformasi: {e}")
                break

            results.append({"Loop": i, "Angka": current_num})

            percent = int((i / total_loops) * 100)
            elapsed = time.time() - start_time
            est_remaining = (elapsed / i) * (total_loops - i)
            m, s = divmod(int(est_remaining), 60)

            progress.progress(percent / 100)
            progress_text.markdown(
                f"<div style='color: lime; font-weight: bold;'>"
                f"Progres {percent}% selesai</div>",
                unsafe_allow_html=True
            )
            info.markdown(
                f"✅ Loop: **{i:,}/{total_loops:,}** | ⏳ Estimasi sisa: **{m:02}:{s:02}** | 🔢 Angka terakhir: **{current_num}**"
            )
            time.sleep(0.01)

        # === Simpan hasil ===
        st.session_state.last_number = current_num
        st.session_state.file_index += 1
        base_name = f"hasil_generate_{st.session_state.file_index}"

        excel_path = os.path.join(OUTPUT_DIR, f"{base_name}.xlsx")
        json_path = os.path.join(OUTPUT_DIR, f"{base_name}.json")

        df = pd.DataFrame(results)
        df.to_excel(excel_path, index=False)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

        st.success(f"✅ Proses selesai! Angka terakhir: **{current_num}**")
        st.info(f"Hasil disimpan ke:\n📘 {excel_path}\n📗 {json_path}")

        # Tombol unduh hasil
        with open(excel_path, "rb") as f_excel, open(json_path, "rb") as f_json:
            st.download_button(
                label="💾 Unduh Excel",
                data=f_excel,
                file_name=os.path.basename(excel_path),
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch"
            )
            st.download_button(
                label="📄 Unduh JSON",
                data=f_json,
                file_name=os.path.basename(json_path),
                mime="application/json",
                width="stretch"
            )

    # ============================
    #  Jalankan File sipp1.py
    # ============================
    if process_button:
        try:
            python_path = r"C:\selbase\venv\Scripts\python.exe"  # venv SeleniumBase
            sipp_path = r"C:\selbase\sipp1.py"

            if not os.path.exists(sipp_path):
                st.error(f"❌ File sipp1.py tidak ditemukan di: {sipp_path}")
            elif not os.path.exists(python_path):
                st.error(f"❌ Interpreter Python tidak ditemukan di: {python_path}")
            else:
                st.info(f"🚀 Menjalankan sipp1.py menggunakan {python_path} ...")

                process = subprocess.Popen(
                    [python_path, sipp_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                log_container = st.empty()
                logs = ""

                for line in process.stdout:
                    logs += line
                    log_container.text_area("📜 Log Proses", logs, height=400, width="stretch")

                process.wait()
                if process.returncode == 0:
                    st.success("✅ sipp1.py selesai dijalankan tanpa error.")
                else:
                    st.error(f"⚠️ sipp1.py selesai dengan kode error: {process.returncode}")

        except Exception as e:
            st.error(f"❌ Terjadi error saat menjalankan sipp1.py:\n{e}")

if __name__ == "__main__":
    run()
