import sqlite3
from datetime import datetime

def init_budget(db_path="keuangan.db"):
db = sqlite3.connect(db_path)

db.execute("""
CREATE TABLE IF NOT EXISTS anggaran (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bulan TEXT UNIQUE,
    nominal REAL NOT NULL
)
""")

db.commit()
db.close()

def set_anggaran(nominal, bulan=None, db_path="keuangan.db"):
if nominal <= 0:
raise ValueError("Anggaran harus lebih dari nol")

if bulan is None:
    bulan = datetime.now().strftime("%Y-%m")

init_budget(db_path)

db = sqlite3.connect(db_path)

db.execute("""
INSERT INTO anggaran (bulan, nominal)
VALUES (?, ?)
ON CONFLICT(bulan)
DO UPDATE SET nominal=excluded.nominal
""", (bulan, nominal))

db.commit()
db.close()

def laporan_anggaran(bulan=None, db_path="keuangan.db"):
if bulan is None:
bulan = datetime.now().strftime("%Y-%m")

init_budget(db_path)

db = sqlite3.connect(db_path)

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
    pengeluaran / batas * 100
    if batas > 0 else 0
)

return {
    "anggaran": batas,
    "pengeluaran": pengeluaran,
    "sisa": sisa,
    "persentase": round(persentase, 2)
}
