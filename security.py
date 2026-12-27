import sqlite3
import hashlib
import secrets
import hmac

def init_security(db_path):
db = sqlite3.connect(db_path)

db.execute("""
    CREATE TABLE IF NOT EXISTS keamanan (
        id INTEGER PRIMARY KEY,
        salt TEXT NOT NULL,
        pin_hash TEXT NOT NULL
    )
""")

db.commit()
db.close()

def pin_tersedia(db_path):
init_security(db_path)

db = sqlite3.connect(db_path)

data = db.execute(
    "SELECT id FROM keamanan WHERE id=1"
).fetchone()

db.close()

return data is not None

def buat_hash(pin, salt):
return hashlib.pbkdf2_hmac(
"sha256",
pin.encode(),
bytes.fromhex(salt),
200000
).hex()

def buat_pin(pin, db_path):
if not pin.isdigit() or len(pin) != 6:
raise ValueError("PIN harus terdiri dari 6 angka")

init_security(db_path)

salt = secrets.token_hex(16)
hasil = buat_hash(pin, salt)

db = sqlite3.connect(db_path)

db.execute("""
    INSERT OR REPLACE INTO keamanan
    (id, salt, pin_hash)
    VALUES (1, ?, ?)
""", (salt, hasil))

db.commit()
db.close()

def verifikasi_pin(pin, db_path):
if not pin.isdigit() or len(pin) != 6:
return False

init_security(db_path)

db = sqlite3.connect(db_path)

data = db.execute("""
    SELECT salt, pin_hash
    FROM keamanan WHERE id=1
""").fetchone()

db.close()

if not data:
    return False

salt, pin_hash = data

hasil = buat_hash(pin, salt)

return hmac.compare_digest(hasil, pin_hash)
