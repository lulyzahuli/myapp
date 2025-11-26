def proses_swal_berhasil(sb, selector_form="form", output_file="data_hasil.json"):
    """Klik tombol 'Lanjutkan' swal jika ada, lalu scrap form dan simpan ke data_hasil.json"""
    try:
        sb.wait_for_element_visible("//button[contains(., 'Lanjutkan')]", timeout=10)
        sb.click("//button[contains(., 'Lanjutkan')]")
        print(" Tombol 'Lanjutkan' berhasil diklik. Mulai scraping data...")

        sb.wait_for_ready_state_complete()
        sb.sleep(1.5)

        # === SCRAP FORM ===
        data = {}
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
            print(f" Dilewati: field email terisi ({email_value}), scrap tidak dijalankan.")
            return None  # hentikan proses scrap

        print("📭 Field email kosong — lanjutkan proses penyimpanan data hasil scrap.")

        # === SIMPAN KE FILE JSON ===
        import json, os
        existing = []
        if os.path.exists(output_file):
            with open(output_file, "r", encoding="utf-8") as f:
                try:
                    existing = json.load(f)
                except json.JSONDecodeError:
                    existing = []

        existing.append(data)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)

        print(f" Data berhasil disimpan ke {output_file}")

    except Exception as e:
        print(f" Terjadi kesalahan saat proses swal: {e}")


def proses_swal_gagal(sb):
    """Klik tombol OK di swal error, lalu klik tombol 'Sudah' dan fokus ke input KPJ agar form tetap terbuka"""
    try:
        # Tutup pesan error swal
        sb.wait_for_element_visible("//button[contains(., 'OK')]", timeout=10)
        sb.click("//button[contains(., 'OK')]")
        print(" Pesan gagal ditutup (klik OK).")

        sb.sleep(1)

        # Buka kembali form input KPJ
        #sb.wait_for_element_visible("//button[contains(., 'Sudah')]", timeout=10)
        #sb.click("//button[contains(., 'Sudah')]")
        #print("↩️ Form input KPJ dibuka kembali untuk record berikutnya.")

        sb.sleep(1)

        # Klik input KPJ agar accordion tetap terbuka
        sb.wait_for_element_visible("#kpj", timeout=10)
        sb.click("#kpj")
        print(" Field input KPJ difokuskan kembali agar siap diisi.")

        sb.sleep(0.5)
        return True

    except Exception as e:
        print(f" Gagal proses swal error: {e}")
        return False
