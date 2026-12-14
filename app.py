
from flask import Flask, render_template, request, jsonify
import os
import requests

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

@app.route("/")
def home():
    return render_template("index.html")


def send_to_telegram(endpoint, field, file, default_name, mime):
    if not BOT_TOKEN or not CHAT_ID:
        return jsonify({"error": "إعدادات Telegram غير مكتملة"}), 500

    if not file or not file.filename:
        return jsonify({"error": "لم يتم اختيار الملف"}), 400

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/{endpoint}",
            data={"chat_id": CHAT_ID},
            files={
                field: (
                    file.filename or default_name,
                    file.stream,
                    file.mimetype or mime
                )
            },
            timeout=60
        )

        result = response.json()

        if response.ok and result.get("ok"):
            return jsonify({"success": True})

        return jsonify({"error": "تعذر إرسال الملف"}), 500

    except (requests.RequestException, ValueError):
        return jsonify({"error": "حدث خطأ في الاتصال"}), 500


@app.route("/upload", methods=["POST"])
def upload():
    return send_to_telegram(
        "sendPhoto", "photo",
        request.files.get("photo"),
        "photo.jpg", "image/jpeg"
    )


@app.route("/upload-video", methods=["POST"])
def upload_video():
    return send_to_telegram(
        "sendVideo", "video",
        request.files.get("video"),
        "video.webm", "video/webm"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
