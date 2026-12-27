import sqlite3
from datetime import datetime

def statistik_bulanan(bulan=None, db_path="keuangan.db"):
if bulan is None:
bulan = datetime.now().strftime("%Y-%m")

db = sqlite3.connect(db_path)

pemasukan = db.execute("""
    SELECT COALESCE(SUM(nominal), 0)
    FROM transaksi
    WHERE jenis='Pemasukan'
    AND tanggal LIKE ?
""", (bulan + "%",)).fetchone()[0]

pengeluaran = db.execute("""
    SELECT COALESCE(SUM(nominal), 0)
    FROM transaksi
    WHERE jenis='Pengeluaran'
    AND tanggal LIKE ?
""", (bulan + "%",)).fetchone()[0]

db.close()

return {
    "bulan": bulan,
    "pemasukan": pemasukan,
    "pengeluaran": pengeluaran,
    "saldo": pemasukan - pengeluaran
}

def statistik_harian(bulan=None, db_path="keuangan.db"):
if bulan is None:
bulan = datetime.now().strftime("%Y-%m")

db = sqlite3.connect(db_path)

rows = db.execute("""
    SELECT tanggal, jenis, SUM(nominal)
    FROM transaksi
    WHERE tanggal LIKE ?
    GROUP BY tanggal, jenis
    ORDER BY tanggal
""", (bulan + "%",)).fetchall()

db.close()

hasil = {}

for tanggal, jenis, nominal in rows:
    if tanggal not in hasil:
        hasil[tanggal] = {
            "pemasukan": 0,
            "pengeluaran": 0
        }

    if jenis == "Pemasukan":
        hasil[tanggal]["pemasukan"] = nominal
    elif jenis == "Pengeluaran":
        hasil[tanggal]["pengeluaran"] = nominal

return hasil
