from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB = "keys.db"
ADMIN_SECRET = os.environ.get("ADMIN_SECRET", "BENIM_GIZLI_SIFREM_123")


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


@app.route("/", methods=["GET"])
def ana_sayfa():
    return jsonify({
        "success": True,
        "message": "Lisans API çalışıyor"
    })


@app.route("/add-key", methods=["POST"])
def add_key():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Veri gönderilmedi"
        }), 400

    if data.get("secret") != ADMIN_SECRET:
        return jsonify({
            "success": False,
            "message": "Yetkisiz"
        }), 403

    key = data.get("key")

    if not key:
        return jsonify({
            "success": False,
            "message": "Key gönderilmedi"
        }), 400

    key = key.strip().upper()

    db = sqlite3.connect(DB)
    cursor = db.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO keys (key, used) VALUES (?, 0)",
        (key,)
    )

    db.commit()
    db.close()

    return jsonify({
        "success": True,
        "message": "Key kaydedildi",
        "key": key
    })


@app.route("/verify", methods=["POST"])
def verify():
    try:
        data = request.get_json(silent=True)

        if not data or "key" not in data:
            return jsonify({
                "success": False,
                "message": "Key gönderilmedi"
            }), 400

        key = data["key"].strip().upper()

        db = sqlite3.connect(DB)
        cursor = db.cursor()

        cursor.execute(
            "SELECT used FROM keys WHERE key = ?",
            (key,)
        )

        sonuc = cursor.fetchone()

        if sonuc is None:
            db.close()
            return jsonify({
                "success": False,
                "message": "Gecersiz key"
            })

        if sonuc[0] == 1:
            db.close()
            return jsonify({
                "success": False,
                "message": "Bu key daha once kullanilmis"
            })

        cursor.execute(
            "UPDATE keys SET used = 1 WHERE key = ?",
            (key,)
        )

        db.commit()
        db.close()

        return jsonify({
            "success": True,
            "message": "Key gecerli"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


veritabani_hazirla()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
