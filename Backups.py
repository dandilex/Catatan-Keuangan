import sqlite3
import shutil
import os
from datetime import datetime

DB = "keuangan.db"

def backup_database(lokasi):
if not os.path.exists(DB):
raise FileNotFoundError("Database belum tersedia")

folder = os.path.dirname(lokasi)

if folder:
    os.makedirs(folder, exist_ok=True)

shutil.copy2(DB, lokasi)

return lokasi

def restore_database(lokasi):
if not os.path.isfile(lokasi):
raise FileNotFoundError("File backup tidak ditemukan")

sumber = sqlite3.connect(lokasi)

hasil = sumber.execute(
    "PRAGMA integrity_check"
).fetchone()[0]

if hasil != "ok":
    sumber.close()
    raise ValueError("Database backup tidak valid")

sumber.close()

if os.path.exists(DB):
    cadangan = DB + ".sebelum_restore"
    shutil.copy2(DB, cadangan)

shutil.copy2(lokasi, DB)

return True

def nama_backup():
waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
return f"Catatan-Keuangan-{waktu}.db"
