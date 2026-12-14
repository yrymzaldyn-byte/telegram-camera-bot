
from flask import Flask, render_template, request, jsonify
import os
import requests

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    if "photo" not in request.files:
        return jsonify({"error": "لم يتم اختيار صورة"}), 400

    photo = request.files["photo"]

    if not BOT_TOKEN or not CHAT_ID:
        return jsonify({"error": "إعدادات Telegram غير مكتملة"}), 500

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
            data={"chat_id": CHAT_ID},
            files={
                "photo": (
                    photo.filename or "photo.jpg",
                    photo.stream,
                    photo.mimetype or "image/jpeg"
                )
            },
            timeout=30
        )

        result = response.json()

        if response.ok and result.get("ok"):
            return jsonify({"success": True})

        return jsonify({"error": "تعذر إرسال الصورة"}), 500

    except requests.RequestException:
        return jsonify({"error": "حدث خطأ في الاتصال"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
