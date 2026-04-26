from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# =========================
# DB CONNECT
# =========================
def get_db():
    return sqlite3.connect("kasir.db")

# =========================
# INIT DB (AUTO CREATE)
# =========================
def init_db():
    db = get_db()
    c = db.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS barang (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        harga INTEGER,
        stok INTEGER
    )
    """)

    db.commit()
    db.close()

# =========================
# DATA
# =========================
keranjang = []

# =========================
# ROUTES
# =========================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/barang")
def barang():
    db = get_db()
    c = db.cursor()

    c.execute("SELECT * FROM barang")
    data = c.fetchall()

    db.close()

    hasil = []
    for d in data:
        hasil.append({
            "id": d[0],
            "nama": d[1],
            "harga": d[2],
            "stok": d[3]
        })

    return jsonify(hasil)

@app.route("/tambah_barang", methods=["POST"])
def tambah_barang():
    data = request.json

    db = get_db()
    c = db.cursor()

    c.execute("INSERT INTO barang (nama, harga, stok) VALUES (?, ?, ?)",
              (data["nama"], data["harga"], data["stok"]))

    db.commit()
    db.close()

    return jsonify({"status": "ok"})

@app.route("/beli", methods=["POST"])
def beli():
    data = request.json

    db = get_db()
    c = db.cursor()

    c.execute("SELECT * FROM barang WHERE id=?", (data["id"],))
    item = c.fetchone()

    if not item:
        return jsonify({"error": "barang tidak ada"})

    jumlah = int(data["jumlah"])

    if item[3] < jumlah:
        return jsonify({"error": "stok kurang"})

    total = item[2] * jumlah

    keranjang.append({
        "id": item[0],
        "nama": item[1],
        "jumlah": jumlah,
        "total": total
    })

    db.close()

    return jsonify({"status": "ok"})

@app.route("/keranjang")
def get_keranjang():
    return jsonify(keranjang)

@app.route("/bayar", methods=["POST"])
def bayar():
    global keranjang

    data = request.json
    uang = int(data["uang"])

    total = sum(x["total"] for x in keranjang)

    if uang < total:
        return jsonify({"error": "uang kurang"})

    db = get_db()
    c = db.cursor()

    # update stok
    for item in keranjang:
        c.execute("UPDATE barang SET stok = stok - ? WHERE id=?",
                  (item["jumlah"], item["id"]))

    db.commit()
    db.close()

    kembalian = uang - total
    keranjang = []

    return jsonify({
        "total": total,
        "kembalian": kembalian
    })

# =========================
init_db()
if __name__ == "__main__":
    app.run()
