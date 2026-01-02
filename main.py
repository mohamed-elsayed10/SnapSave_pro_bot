import os
import logging
from telegram import Update, constants
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp
from flask import Flask
from threading import Thread

# ---------------- إعدادات السيرفر الوهمي (عشان Render) ----------------
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Bot is alive and running!"

def run_flask():
    app_flask.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.start()

# ---------------- إعدادات البوت ----------------
TOKEN = "7964652306:AAFbEffJJg17FWGXDBq1z_1rEbAtaklXxms"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(f"أهلاً يا {user_name}! 👋\nجاهز للتحميل.. ابعت الرابط.")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    status_msg = await update.message.reply_text("🔎 جاري المعالجة...")
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.RECORD_VIDEO)

    try:
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': 'downloads/%(id)s.%(ext)s',
            'noplaylist': True,
            'quiet': True,
            'max_filesize': 50 * 1024 * 1024,
            # إضافة كوكي (اختياري لو فيه مشاكل مستقبلية)
        }

        if not os.path.exists('downloads'):
            os.makedirs('downloads')

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            await status_msg.edit_text("⬇️ جاري التحميل من السيرفر...")
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            caption = info.get('title', 'Video')

        if filename and os.path.exists(filename):
            await status_msg.edit_text("⬆️ جاري الرفع ليك...")
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.UPLOAD_VIDEO)
            with open(filename, 'rb') as video_file:
                await update.message.reply_video(video=video_file, caption=caption)
            
            await status_msg.delete()
            os.remove(filename)
        else:
            await status_msg.edit_text("❌ فشل التحميل.")

    except Exception as e:
        print(e)
        await status_msg.edit_text("❌ حدث خطأ، تأكد من الرابط.")
        if filename and os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    keep_alive() # تشغيل السيرفر الوهمي الأول
    print("Bot is Running... 🚀")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    app.run_polling()