import sqlite3
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def ambil_transaksi(bulan=None, db_path="keuangan.db"):
db = sqlite3.connect(db_path)

if bulan:
    rows = db.execute("""
        SELECT tanggal, jenis, kategori,
               nominal, keterangan
        FROM transaksi
        WHERE tanggal LIKE ?
        ORDER BY tanggal
    """, (bulan + "%",)).fetchall()
else:
    rows = db.execute("""
        SELECT tanggal, jenis, kategori,
               nominal, keterangan
        FROM transaksi
        ORDER BY tanggal
    """).fetchall()

db.close()
return rows

def ekspor_excel(lokasi, bulan=None, db_path="keuangan.db"):
rows = ambil_transaksi(bulan, db_path)

wb = Workbook()
ws = wb.active
ws.title = "Catatan Keuangan"

ws.append([
    "Tanggal",
    "Jenis",
    "Kategori",
    "Nominal",
    "Keterangan"
])

for row in rows:
    ws.append(list(row))

masuk = sum(
    r[3] for r in rows if r[1] == "Pemasukan"
)

keluar = sum(
    r[3] for r in rows if r[1] == "Pengeluaran"
)

ws.append([])
ws.append(["Total Pemasukan", masuk])
ws.append(["Total Pengeluaran", keluar])
ws.append(["Saldo", masuk - keluar])

wb.save(lokasi)
return lokasi

def ekspor_pdf(lokasi, bulan=None, db_path="keuangan.db"):
rows = ambil_transaksi(bulan, db_path)

pdf = canvas.Canvas(lokasi, pagesize=A4)

lebar, tinggi = A4
y = tinggi - 50

masuk = sum(
    r[3] for r in rows if r[1] == "Pemasukan"
)

keluar = sum(
    r[3] for r in rows if r[1] == "Pengeluaran"
)

pdf.setFont("Helvetica-Bold", 16)
pdf.drawString(40, y, "CATATAN KEUANGAN")
y -= 30

pdf.setFont("Helvetica", 10)

pdf.drawString(
    40, y,
    "Laporan: " + (bulan or "Semua Transaksi")
)
y -= 25

pdf.drawString(40, y, f"Pemasukan: Rp {masuk:,.0f}")
y -= 18

pdf.drawString(40, y, f"Pengeluaran: Rp {keluar:,.0f}")
y -= 18

pdf.drawString(40, y, f"Saldo: Rp {masuk-keluar:,.0f}")
y -= 30

for row in rows:
    tanggal, jenis, kategori, nominal, keterangan = row

    teks = (
        f"{tanggal} | {jenis} | {kategori} | "
        f"Rp {nominal:,.0f}"
    )

    pdf.drawString(40, y, teks[:95])
    y -= 18

    if y < 50:
        pdf.showPage()
        y = tinggi - 50
        pdf.setFont("Helvetica", 10)

pdf.save()
return lokasi
