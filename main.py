import os
import sqlite3
import hashlib
import secrets
import hmac
import shutil
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

from budget import set_anggaran, laporan_anggaran
from charts import statistik_bulanan
from backup import backup_database, restore_database
from reports import ekspor_excel, ekspor_pdf

THEMES = {
"Classic": ["#101010", "#FFFFFF", "#292929"],
"Midnight": ["#080D18", "#FFFFFF", "#202A3C"],
"Emerald": ["#071A13", "#FFFFFF", "#164B35"],
"Ocean": ["#071827", "#FFFFFF", "#174A70"],
"Purple": ["#190F24", "#FFFFFF", "#49305F"],
"Coffee": ["#211711", "#FFFFFF", "#604331"]
}

class KeuanganApp(App):

def build(self):
    self.title = "Catatan Keuangan"
    self.theme = "Classic"
    self.db_path = os.path.join(
        self.user_data_dir, "keuangan.db"
    )

    global DB
    DB = self.db_path

    self.init_db()
    self.dashboard()
    return self.root

def init_db(self):
    db = sqlite3.connect(self.db_path)

    db.execute("""
    CREATE TABLE IF NOT EXISTS transaksi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jenis TEXT,
        kategori TEXT,
        nominal REAL,
        keterangan TEXT,
        tanggal TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS keamanan (
        id INTEGER PRIMARY KEY,
        salt TEXT,
        pin_hash TEXT
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS anggaran (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bulan TEXT UNIQUE,
        nominal REAL NOT NULL
    )
    """)

    db.commit()
    db.close()

def query(self, sql, args=()):
    db = sqlite3.connect(self.db_path)
    result = db.execute(sql, args).fetchall()
    db.commit()
    db.close()
    return result

def warna(self, index):
    return get_color_from_hex(THEMES[self.theme][index])

def buat_layout(self):
    layout = BoxLayout(
        orientation="vertical",
        padding=15,
        spacing=10
    )
    layout.canvas.before.clear()
    return layout

def label(self, parent, text, size=17):
    parent.add_widget(Label(
        text=text,
        font_size=size,
        color=self.warna(1),
        size_hint_y=None,
        height=40
    ))

def tombol(self, parent, text, callback):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=48,
        background_normal="",
        background_color=self.warna(2),
        color=self.warna(1)
    )
    btn.bind(on_release=callback)
    parent.add_widget(btn)

def popup(self, title, content, height=0.7):
    p = Popup(
        title=title,
        content=content,
        size_hint=(0.9, height)
    )
    p.open()
    return p

def dashboard(self):
    self.root = self.buat_layout()
    Window.clearcolor = self.warna(0)

    masuk = self.query(
        "SELECT COALESCE(SUM(nominal),0) FROM transaksi WHERE jenis='Pemasukan'"
    )[0][0]

    keluar = self.query(
        "SELECT COALESCE(SUM(nominal),0) FROM transaksi WHERE jenis='Pengeluaran'"
    )[0][0]

    self.label(self.root, "CATATAN KEUANGAN", 25)
    self.label(self.root, "TOTAL SALDO", 15)
    self.label(
        self.root,
        f"Rp {masuk-keluar:,.0f}".replace(",", "."),
        30
    )

    self.label(
        self.root,
        f"Pemasukan: Rp {masuk:,.0f}".replace(",", ".")
    )

    self.label(
        self.root,
        f"Pengeluaran: Rp {keluar:,.0f}".replace(",", ".")
    )

    scroll = ScrollView()
    menu = GridLayout(
        cols=1,
        spacing=8,
        size_hint_y=None
    )
    menu.bind(minimum_height=menu.setter("height"))

    self.tombol(menu, "+ Pemasukan",
                lambda x: self.form("Pemasukan"))

    self.tombol(menu, "- Pengeluaran",
                lambda x: self.form("Pengeluaran"))

    self.tombol(menu, "Riwayat Transaksi",
                lambda x: self.riwayat())

    self.tombol(menu, "Anggaran Bulanan",
                lambda x: self.anggaran())

    self.tombol(menu, "Statistik Keuangan",
                lambda x: self.statistik())

    self.tombol(menu, "Backup Database",
                lambda x: self.backup())

    self.tombol(menu, "Pulihkan Database",
                lambda x: self.restore())

    self.tombol(menu, "Ekspor Excel",
                lambda x: self.ekspor("excel"))

    self.tombol(menu, "Ekspor PDF",
                lambda x: self.ekspor("pdf"))

    self.tombol(menu, "Ganti Tema",
                lambda x: self.pilih_tema())

    scroll.add_widget(menu)
    self.root.add_widget(scroll)

def form(self, jenis):
    layout = self.buat_layout()

    kategori = TextInput(
        hint_text="Kategori",
        multiline=False
    )

    nominal = TextInput(
        hint_text="Nominal",
        input_filter="float",
        multiline=False
    )

    keterangan = TextInput(
        hint_text="Keterangan",
        multiline=False
    )

    layout.add_widget(kategori)
    layout.add_widget(nominal)
    layout.add_widget(keterangan)

    p = self.popup(jenis, layout)

    def simpan(instance):
        try:
            angka = float(nominal.text)

            if angka <= 0 or not kategori.text.strip():
                raise ValueError()

            self.query("""
            INSERT INTO transaksi
            (jenis,kategori,nominal,keterangan,tanggal)
            VALUES (?,?,?,?,?)
            """, (
                jenis,
                kategori.text.strip(),
                angka,
                keterangan.text,
                datetime.now().strftime("%Y-%m-%d")
            ))

            p.dismiss()
            self.dashboard()

        except ValueError:
            self.pesan("Nominal dan kategori harus diisi dengan benar.")

    self.tombol(layout, "SIMPAN", simpan)

def pesan(self, teks):
    self.popup(
        "Informasi",
        Label(text=teks),
        0.35
    )

def riwayat(self):
    layout = self.buat_layout()
    scroll = ScrollView()
    daftar = GridLayout(
        cols=1,
        size_hint_y=None,
        spacing=5
    )
    daftar.bind(minimum_height=daftar.setter("height"))

    rows = self.query("""
    SELECT tanggal,jenis,kategori,nominal
    FROM transaksi ORDER BY id DESC
    """)

    for tanggal, jenis, kategori, nominal in rows:
        self.label(
            daftar,
            f"{tanggal} | {jenis}\n{kategori}: Rp {nominal:,.0f}"
        )

    scroll.add_widget(daftar)
    layout.add_widget(scroll)

    self.tombol(layout, "KEMBALI",
                lambda x: (p.dismiss(), self.dashboard()))

    p = self.popup("Riwayat Transaksi", layout, 0.85)

def anggaran(self):
    layout = self.buat_layout()
    nominal = TextInput(
        hint_text="Anggaran bulanan",
        input_filter="float",
        multiline=False
    )

    layout.add_widget(nominal)

    def simpan(instance):
        try:
            set_anggaran(float(nominal.text), db_path=self.db_path)
            p.dismiss()
            self.pesan("Anggaran berhasil disimpan.")
        except Exception:
            self.pesan("Anggaran tidak valid.")

    self.tombol(layout, "SIMPAN", simpan)

    try:
        info = laporan_anggaran(db_path=self.db_path)
        self.label(
            layout,
            f"Pengeluaran: Rp {info['pengeluaran']:,.0f}"
        )
    except Exception:
        pass

    p = self.popup("Anggaran Bulanan", layout)

def statistik(self):
    try:
        info = statistik_bulanan(db_path=self.db_path)

        teks = (
            f"Bulan: {info['bulan']}\n"
            f"Pemasukan: Rp {info['pemasukan']:,.0f}\n"
            f"Pengeluaran: Rp {info['pengeluaran']:,.0f}\n"
            f"Saldo: Rp {info['saldo']:,.0f}"
        )

        self.pesan(teks)

    except Exception as e:
        self.pesan(str(e))

def pilih_tema(self):
    layout = self.buat_layout()
    p = self.popup("Pilih Tema", layout)

    for tema in THEMES:
        self.tombol(
            layout,
            tema,
            lambda x, t=tema: self.ubah_tema(t, p)
        )

def ubah_tema(self, tema, popup):
    self.theme = tema
    popup.dismiss()
    self.dashboard()

def backup(self):
    try:
        lokasi = os.path.join(
            self.user_data_dir,
            "Catatan-Keuangan-Backup.db"
        )

        backup_database(lokasi, db_path=self.db_path)
        self.pesan("Backup tersimpan:\n" + lokasi)

    except Exception as e:
        self.pesan(str(e))

def restore(self):
    self.pesan(
        "Fitur pemulihan file akan dihubungkan "
        "dengan pemilih dokumen Android."
    )

def ekspor(self, jenis):
    try:
        nama = "laporan." + jenis
        lokasi = os.path.join(self.user_data_dir, nama)

        if jenis == "excel":
            ekspor_excel(lokasi, db_path=self.db_path)
        else:
            ekspor_pdf(lokasi, db_path=self.db_path)

        self.pesan("Laporan berhasil dibuat:\n" + lokasi)

    except Exception as e:
        self.pesan(str(e))

if name == "main":
KeuanganApp().run()
