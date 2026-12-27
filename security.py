import sqlite3
import hashlib
import secrets
import hmac

DB = "keuangan.db"

def init_security():
db = sqlite3.connect(DB)

db.execute("""
CREATE TABLE IF NOT EXISTS keamanan (
    id INTEGER PRIMARY KEY,
    salt TEXT NOT NULL,
    pin_hash TEXT NOT NULL
)
""")

db.commit()
db.close()

def buat_hash(pin, salt):
return hashlib.pbkdf2_hmac(
"sha256",
pin.encode(),
bytes.fromhex(salt),
200000
).hex()

def buat_pin(pin):
if not pin.isdigit() or len(pin) != 6:
raise ValueError("PIN harus 6 digit angka")

init_security()

salt = secrets.token_hex(16)
pin_hash = buat_hash(pin, salt)

db = sqlite3.connect(DB)

db.execute("DELETE FROM keamanan")
db.execute(
    "INSERT INTO keamanan (id, salt, pin_hash) VALUES (1, ?, ?)",
    (salt, pin_hash)
)

db.commit()
db.close()

def verifikasi_pin(pin):
if not pin.isdigit() or len(pin) != 6:
return False

init_security()

db = sqlite3.connect(DB)

data = db.execute(
    "SELECT salt, pin_hash FROM keamanan WHERE id=1"
).fetchone()

db.close()

if not data:
    return False

salt, pin_hash = data

hasil = buat_hash(pin, salt)

return hmac.compare_digest(hasil, pin_hash)
