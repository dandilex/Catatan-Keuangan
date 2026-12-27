import sqlite3
import shutil
import os
from datetime import datetime

def backup_database(lokasi, db_path="keuangan.db"):
if not os.path.isfile(db_path):
raise FileNotFoundError("Database tidak ditemukan")

folder = os.path.dirname(lokasi)

if folder:
    os.makedirs(folder, exist_ok=True)

shutil.copy2(db_path, lokasi)

return lokasi

def restore_database(lokasi, db_path="keuangan.db"):
if not os.path.isfile(lokasi):
raise FileNotFoundError("File backup tidak ditemukan")

sumber = sqlite3.connect(lokasi)

try:
    hasil = sumber.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    if hasil != "ok":
        raise ValueError("Database backup tidak valid")

    tabel = sumber.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='transaksi'
    """).fetchone()

    if not tabel:
        raise ValueError("File bukan backup Catatan Keuangan")

finally:
    sumber.close()

shutil.copy2(lokasi, db_path)

return True

def nama_backup():
waktu = datetime.now().strftime("%Y%m%d_%H%M%S")

return f"Catatan-Keuangan-{waktu}.db"
