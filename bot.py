import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك ❤️\n"
        "أرسل صورة بموافقتك وسأستقبلها."
    )

async def receive_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]

    await update.message.reply_photo(
        photo=photo.file_id,
        caption="تم استلام صورتك بنجاح!"
    )

async def show_id(update, context):
    await update.message.reply_text(
        f"رقم المحادثة هو: {update.effective_chat.id}"
    )
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("id", show_id))
app.add_handler(MessageHandler(filters.PHOTO, receive_photo))

print("Bot is running...")
app.run_polling()
