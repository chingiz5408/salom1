import os
import asyncio
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
# ====== CONFIG ======
TOKEN = "8269506748:AAEZHgE2Kz0Bya-9yONgztHmzKzNleT4PU8"  # <-- bu yerga bot tokeningizni yozing
ADMIN_CHAT_ID =376611398   # <-- bu yerga o'z Telegram ID'ingizni yozing

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ====== /start komandasi ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salom!\n"
        "Menga quyidagi platformalardan istalgan link yuboring:\n"
        "📸 Instagram\n🎬 TikTok\n▶️ YouTube\n\n"
        "Men esa sizga videoni yuboraman 😉"
    )

# ====== Video yuklab beruvchi funksiya ======
async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    chat_id = update.message.chat_id
    user_id = update.message.from_user.id
    username = update.message.from_user.username or "NoUsername"


    await update.message.reply_text("⏳ Video yuklanmoqda, biroz kuting...")

    # Yuklab olish uchun sozlamalar
    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_DIR}/%(title)s.%(ext)s',
        'format': 'best',
        'quiet': True,
    }

    try:
        # Yuklab olish
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        # Foydalanuvchiga yuborish
        await context.bot.send_document(chat_id=chat_id, document=open(file_path, 'rb'))
        await update.message.reply_text("✅ Yuklab olindi!\nSizni yana kutaman 😉")

        # Platformani aniqlash
        if "youtu" in url:
            platform = "YouTube"
        elif "tiktok" in url:
            platform = "TikTok"
        elif "instagram" in url:
            platform = "Instagram"
        else:
            platform = "Boshqa"

        # Adminni xabardor qilish
        msg = (
            f"📥 Yangi yuklash:\n\n"
            f"👤 Foydalanuvchi: @{username}\n"
            f"🆔 ID: {user_id}\n"
            f"🌐 Platforma: {platform}\n"
            f"🔗 Link: {url}"
        )
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=msg)

        # 10 soniyadan keyin faylni o‘chirish
        await asyncio.sleep(10)
        if os.path.exists(file_path):
            os.remove(file_path)

    except Exception as e:
        await update.message.reply_text(f"⚠️ Yuklab bo‘lmadi")

# ====== BOT ISHGA TUSHIRISH ======
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    print("✅ Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()