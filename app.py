
from flask import Flask, render_template, request, jsonify
import os
import requests

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 45 * 1024 * 1024

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")


@app.route("/")
def home():
    return render_template("index.html")


def send_to_telegram(endpoint, field, file, filename, mime):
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
                    filename,
                    file.stream,
                    file.mimetype or mime
                )
            },
            timeout=90
        )

        result = response.json()

        if response.ok and result.get("ok"):
            return jsonify({"success": True})

        return jsonify({"error": "تعذر إرسال الملف"}), 500

    except (requests.RequestException, ValueError):
        return jsonify({"error": "خطأ في الاتصال بـ Telegram"}), 500


@app.route("/upload", methods=["POST"])
def upload():
    return send_to_telegram(
        "sendPhoto",
        "photo",
        request.files.get("photo"),
        "photo.jpg",
        "image/jpeg"
    )


@app.route("/upload-video", methods=["POST"])
def upload_video():
    return send_to_telegram(
        "sendVideo",
        "video",
        request.files.get("video"),
        "video.webm",
        "video/webm"
    )


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "حجم الملف أكبر من المسموح"}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
