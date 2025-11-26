def klik_elemen_adaptif(sb, target, timeout=10, deskripsi=None):
    """
    Klik elemen dengan mekanisme adaptif.
    Coba selector utama dulu → text locator → XPath alternatif.
    """
    label = deskripsi or target
    sb.log(f"🤖 Mencoba klik adaptif: {label}")

    try:
        # 1️⃣ Coba selector langsung (CSS/XPath/ID)
        sb.wait_for_element_visible(target, timeout=timeout)
        sb.click(target)
        sb.log(f"✅ Klik berhasil: {label} (selector langsung)")
        return True

    except Exception:
        sb.log(f"⚠️ Gagal klik pakai selector langsung: {label}")

        # 2️⃣ Fallback ke pencarian berbasis teks
        try:
            text_selector = f"text={label}"  # dukungan text locator bawaan SeleniumBase
            sb.wait_for_element_visible(text_selector, timeout=timeout)
            sb.click(text_selector)
            sb.log(f"✅ Klik berhasil: {label} (berdasarkan teks)")
            return True
        except Exception:
            sb.log(f"⚠️ Gagal klik berdasarkan teks: {label}")

        # 3️⃣ Fallback terakhir: XPath berdasarkan teks
        try:
            xpath_selector = f"//*[contains(normalize-space(text()), '{label}')]"
            sb.wait_for_element_visible(xpath_selector, timeout=timeout)
            sb.click(xpath_selector)
            sb.log(f"✅ Klik berhasil: {label} (XPath teks alternatif)")
            return True
        except Exception as e:
            sb.log(f"❌ Semua metode gagal klik elemen: {label} → {e}")
            return False


# -----------------------------------------------------------
# Semua fungsi klik menggunakan mekanisme adaptif di atas 👇
# -----------------------------------------------------------

def klik_tombol_edit(sb):
    """Klik tombol 'Edit' di baris pertama tabel data."""
    sb.log("🟢 Aksi: Klik tombol Edit di tabel data")
    return klik_elemen_adaptif(
        sb,
        "#list-data-table > tbody > tr:nth-child(1) > td.text-center.actions > a:nth-child(1)",
        deskripsi="Edit"
    )


def klik_tombol_ok(sb):
    """Klik tombol 'OK' di SweetAlert."""
    sb.log("🟢 Aksi: Klik tombol OK di SweetAlert")
    return klik_elemen_adaptif(sb, ".swal2-confirm", deskripsi="OK")


def klik_tombol_ya(sb):
    """Klik tombol 'Ya' di SweetAlert."""
    sb.log("🟢 Aksi: Klik tombol Ya di SweetAlert")
    return klik_elemen_adaptif(sb, ".swal2-confirm", deskripsi="Ya")


def tambah_tk(sb):
    """Klik tombol 'Tambah TK' berdasarkan ID elemen."""
    sb.log("🟢 Aksi: Klik tombol Tambah TK")
    return klik_elemen_adaptif(sb, "#btn-tambah-tk", deskripsi="Tambah TK")


def klik_mutasi_data(sb):
    """Klik menu atau tombol 'Mutasi Data' di halaman."""
    sb.log("🟢 Aksi: Klik menu Mutasi Data")
    return klik_elemen_adaptif(sb, "Mutasi Data", deskripsi="Mutasi Data")


def scroll_halaman(sb):
    """Scroll halaman sampai bawah agar semua elemen terlihat."""
    try:
        sb.log("🟣 Scroll ke bagian bawah halaman...")
        sb.scroll_to_bottom()
        sb.sleep(1)
        sb.log("✅ Scroll selesai.")
    except Exception as e:
        sb.log(f"⚠️ Gagal scroll halaman: {e}")


def klik_tombol_sudah(sb):
    """Klik tombol 'Sudah' berdasarkan teks atau atribut elemen."""
    sb.log("🟢 Aksi: Klik tombol 'Sudah'")
    return klik_elemen_adaptif(sb, "button.btn.btn-primary", deskripsi="Sudah")
