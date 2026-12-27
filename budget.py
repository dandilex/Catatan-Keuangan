import sqlite3
from datetime import datetime

DB = "keuangan.db"

def init_budget():
db = sqlite3.connect(DB)

db.execute("""
CREATE TABLE IF NOT EXISTS anggaran (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bulan TEXT UNIQUE,
    nominal REAL NOT NULL
)
""")

db.commit()
db.close()

def set_anggaran(nominal, bulan=None):
init_budget()

if bulan is None:
    bulan = datetime.now().strftime("%Y-%m")

if nominal <= 0:
    raise ValueError("Anggaran harus lebih dari nol")

db = sqlite3.connect(DB)

db.execute("""
INSERT INTO anggaran (bulan, nominal)
VALUES (?, ?)
ON CONFLICT(bulan)
DO UPDATE SET nominal=excluded.nominal
""", (bulan, nominal))

db.commit()
db.close()

def laporan_anggaran(bulan=None):
init_budget()

if bulan is None:
    bulan = datetime.now().strftime("%Y-%m")

db = sqlite3.connect(DB)

anggaran = db.execute(
    "SELECT nominal FROM anggaran WHERE bulan=?",
    (bulan,)
).fetchone()

pengeluaran = db.execute("""
SELECT COALESCE(SUM(nominal), 0)
FROM transaksi
WHERE jenis='Pengeluaran'
AND tanggal LIKE ?
""", (bulan + "%",)).fetchone()[0]

db.close()

batas = anggaran[0] if anggaran else 0
sisa = batas - pengeluaran

persentase = (
    (pengeluaran / batas) * 100
    if batas > 0 else 0
)

return {
    "anggaran": batas,
    "pengeluaran": pengeluaran,
    "sisa": sisa,
    "persentase": round(persentase, 2)
}
