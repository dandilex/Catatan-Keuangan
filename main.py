Catatan-Keuangan/
│
├── main.py
├── database.py
├── security.py
├── reports.py
├── backup.py
├── themes.py
│
├── requirements.txt
├── buildozer.spec
│
└── .github/
    └── workflows/
        └── build.yml
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
import sqlite3
from datetime import datetime

DB = "keuangan.db"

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
    self.init_db()
    self.root = BoxLayout(
        orientation="vertical",
        padding=15,
        spacing=12
    )
    self.dashboard()
    return self.root

def init_db(self):
    db = sqlite3.connect(DB)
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
    db.commit()
    db.close()

def add_label(self, parent, text, size=18):
    label = Label(
        text=text,
        font_size=size,
        color=get_color_from_hex(THEMES[self.theme][1]),
        size_hint_y=None,
        height=42
    )
    parent.add_widget(label)
    return label

def add_button(self, parent, text, callback):
    btn = Button(
        text=text,
        font_size=16,
        background_normal="",
        background_color=get_color_from_hex(
            THEMES[self.theme][2]
        ),
        color=(1, 1, 1, 1),
        size_hint_y=None,
        height=48
    )
    btn.bind(on_release=callback)
    parent.add_widget(btn)

def dashboard(self):
    self.root.clear_widgets()
    self.root.background_color = get_color_from_hex(
        THEMES[self.theme][0]
    )

    self.add_label(self.root, "CATATAN KEUANGAN", 25)

    db = sqlite3.connect(DB)

    masuk = db.execute(
        "SELECT SUM(nominal) FROM transaksi WHERE jenis='Pemasukan'"
    ).fetchone()[0] or 0

    keluar = db.execute(
        "SELECT SUM(nominal) FROM transaksi WHERE jenis='Pengeluaran'"
    ).fetchone()[0] or 0

    db.close()

    saldo = masuk - keluar

    self.add_label(self.root, "TOTAL SALDO")
    self.add_label(
        self.root,
        f"Rp {saldo:,.0f}".replace(",", "."),
        30
    )

    self.add_label(
        self.root,
        f"Pemasukan: Rp {masuk:,.0f}".replace(",", ".")
    )

    self.add_label(
        self.root,
        f"Pengeluaran: Rp {keluar:,.0f}".replace(",", ".")
    )

    self.add_button(
        self.root, "+ Pemasukan",
        lambda x: self.form("Pemasukan")
    )

    self.add_button(
        self.root, "- Pengeluaran",
        lambda x: self.form("Pengeluaran")
    )

    self.add_button(
        self.root, "Riwayat Transaksi",
        self.riwayat
    )

    self.add_button(
        self.root, "Ganti Tema",
        self.pilih_tema
    )

def form(self, jenis):
    layout = BoxLayout(
        orientation="vertical",
        padding=15,
        spacing=10
    )

    kategori = TextInput(
        hint_text="Kategori",
        multiline=False
    )

    nominal = TextInput(
        hint_text="Nominal (contoh: 50000)",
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

    btn = Button(text="SIMPAN", size_hint_y=None, height=50)

    def simpan(instance):
        try:
            angka = float(nominal.text)

            if angka <= 0 or not kategori.text.strip():
                raise ValueError()

            db = sqlite3.connect(DB)

            db.execute("""
            INSERT INTO transaksi
            (jenis, kategori, nominal, keterangan, tanggal)
            VALUES (?, ?, ?, ?, ?)
            """, (
                jenis,
                kategori.text,
                angka,
                keterangan.text,
                datetime.now().strftime("%Y-%m-%d")
            ))

            db.commit()
            db.close()

            popup.dismiss()
            self.dashboard()

        except ValueError:
            error = Popup(
                title="Periksa data",
                content=Label(
                    text="Masukkan kategori dan nominal yang benar."
                ),
                size_hint=(0.8, 0.3)
            )
            error.open()

    btn.bind(on_release=simpan)
    layout.add_widget(btn)

    popup = Popup(
        title=jenis,
        content=layout,
        size_hint=(0.9, 0.7)
    )
    popup.open()

def riwayat(self, instance):
    layout = BoxLayout(
        orientation="vertical",
        spacing=5
    )

    db = sqlite3.connect(DB)

    rows = db.execute("""
    SELECT jenis, kategori, nominal, tanggal
    FROM transaksi ORDER BY id DESC
    """).fetchall()

    db.close()

    from kivy.uix.scrollview import ScrollView

    scroll = ScrollView()
    daftar = GridLayout(
        cols=1,
        spacing=5,
        size_hint_y=None
    )
    daftar.bind(minimum_height=daftar.setter("height"))

    for jenis, kategori, nominal, tanggal in rows:
        daftar.add_widget(Label(
            text=f"{tanggal} | {jenis}\n"
                 f"{kategori}: Rp {nominal:,.0f}",
            size_hint_y=None,
            height=65
        ))

    scroll.add_widget(daftar)
    layout.add_widget(scroll)

    btn = Button(text="KEMBALI", size_hint_y=None, height=45)
    layout.add_widget(btn)

    popup = Popup(
        title="Riwayat Transaksi",
        content=layout,
        size_hint=(0.95, 0.85)
    )

    btn.bind(on_release=popup.dismiss)
    popup.open()

def pilih_tema(self, instance):
    layout = BoxLayout(
        orientation="vertical",
        spacing=5
    )

    popup = Popup(
        title="Pilih Tema Warna",
        content=layout,
        size_hint=(0.85, 0.8)
    )

    for tema in THEMES:
        btn = Button(
            text=tema,
            size_hint_y=None,
            height=50
        )

        def ubah(instance, nama=tema):
            self.theme = nama
            popup.dismiss()
            self.dashboard()

        btn.bind(on_release=ubah)
        layout.add_widget(btn)

    popup.open()

if name == "main":
KeuanganApp().run()
