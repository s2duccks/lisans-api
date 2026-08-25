from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB = "keys.db"


def veritabani_hazirla():
    db = sqlite3.connect(DB)
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS keys (
            key TEXT PRIMARY KEY,
            used INTEGER DEFAULT 0
        )
    """)

    db.commit()
    db.close()


def kontrol_et(key):
    db = sqlite3.connect(DB)
    cursor = db.cursor()

    cursor.execute(
        "SELECT used FROM keys WHERE key = ?",
        (key,)
    )

    sonuc = cursor.fetchone()

    if sonuc is None:
        db.close()
        return False, "Geçersiz key"

    if sonuc[0] == 1:
        db.close()
        return False, "Bu key daha önce kullanılmış"

    cursor.execute(
        "UPDATE keys SET used = 1 WHERE key = ?",
        (key,)
    )

    db.commit()
    db.close()

    return True, "Key başarıyla aktifleştirildi"


@app.route("/")
def home():
    return "Lisans API aktif."


@app.route("/verify", methods=["POST"])
def verify():
    data = request.get_json(silent=True)

    if not data or "key" not in data:
        return jsonify({
            "success": False,
            "message": "Key gönderilmedi"
        }), 400

    key = str(data["key"]).strip().upper()

    success, message = kontrol_et(key)

    return jsonify({
        "success": success,
        "message": message
    })


if __name__ == "__main__":
    veritabani_hazirla()

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )
