import os
import time
import pandas as pd
import streamlit as st
from cak import transform_number

OUTPUT_DIR = "output"

def run():
    st.title("🔢 Aplikasi Modular Generate Angka")  # perbaiki baris ini

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # ... (lanjutan kode kamu tidak berubah) ...

if __name__ == "__main__":
    run()
