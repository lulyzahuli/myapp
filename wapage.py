# pages/whatsapp_page.py
from seleniumbase import BaseCase
import time
import os

class WhatsAppPage(BaseCase):
    # Selector yang sering berubah → kita buat variabel
    SEARCH_BOX = 'div[contenteditable="true"][title="Kotak teks pencarian"]'
    INPUT_BOX = 'div[contenteditable="true"][data-tab="10"]'
    ATTACH_BTN = 'div[title="Lampirkan"]'
    FILE_INPUT = 'input[type="file"]'
    SEND_BTN = 'span[data-icon="send"]'

    def buka_chat(self, nama_chat):
        print(f"Mencari chat: {nama_chat}")
        self.type(self.SEARCH_BOX, nama_chat)
        self.sleep(2)
        self.click(f'span[title="{nama_chat}"]')
        self.sleep(3)
        print(f"Chat '{nama_chat}' berhasil dibuka!")

    def kirim_pesan(self, pesan):
        self.type(self.INPUT_BOX, pesan + "\n")
        print("Pesan terkirim!")

    def kirim_file(self, path_file):
        print(f"Mengunggah file: {os.path.basename(path_file)}")
        self.click(self.ATTACH_BTN)
        self.sleep(1)
        self.choose_file(self.FILE_INPUT, path_file)
        self.sleep(5)
        self.click(self.SEND_BTN)
        self.sleep(3)
        print("File berhasil dikirim!")

    def tunggu_wa_siaga(self):
        print("Menunggu WhatsApp Web siap...")
        self.highlight('div[title="Cari atau mulai chat baru"]', loops=6)
        input("Tekan ENTER kalau WA Web sudah terbuka penuh & chat terlihat...")