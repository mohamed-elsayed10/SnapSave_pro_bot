import os
import logging
from telegram import Update, constants
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# ---------------- إعدادات البوت ----------------
TOKEN = "7964652306:AAFbEffJJg17FWGXDBq1z_1rEbAtaklXxms"

# تفعيل الـ Logging عشان لو حصل خطأ نعرف سببه
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ---------------- دالة البداية ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"أهلاً يا {user_name}! 👋\n\n"
        "أنا جاهز يا بطل.. ابعتلي أي رابط (TikTok, Instagram, YouTube Shorts)\n"
        "وهحملهولك فوراً بجودة عالية. 🚀"
    )

# ---------------- دالة التحميل المطور ----------------
async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    
    # 1. رسالة مبدئية وتأثير "جاري الكتابة"
    status_msg = await update.message.reply_text("🔎 جاري فحص الرابط... ثواني")
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.RECORD_VIDEO)

    try:
        # إعدادات yt-dlp الاحترافية
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best', # أفضل جودة MP4
            'outtmpl': 'downloads/%(id)s.%(ext)s', # حفظ في فولدر اسمه downloads
            'noplaylist': True, # فيديو واحد بس مش قائمة تشغيل
            'quiet': True,
            'max_filesize': 50 * 1024 * 1024, # (اختياري) تجنب الفيديوهات الأكبر من 50 ميجا عشان تليجرام بيزعل
        }

        # التأكد من وجود فولدر التحميل
        if not os.path.exists('downloads'):
            os.makedirs('downloads')

        filename = None
        caption_text = "تم التحميل ✅"

        # 2. بدء التحميل من الموقع
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            await status_msg.edit_text("⬇️ جاري التحميل من الموقع...")
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            caption_text = info.get('title', 'Video Downloaded') # محاولة جلب عنوان الفيديو

        # 3. رفع الفيديو لتليجرام
        if filename and os.path.exists(filename):
            await status_msg.edit_text("⬆️ جاري الرفع ليك... (بيعتمد على سرعة النت)")
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.UPLOAD_VIDEO)
            
            with open(filename, 'rb') as video_file:
                await update.message.reply_video(
                    video=video_file, 
                    caption=f"{caption_text}\n\n🤖 @YourBotName",
                    supports_streaming=True
                )
            
            # مسح الملف ورسالة الحالة
            await status_msg.delete()
            os.remove(filename)
        else:
            await status_msg.edit_text("❌ حصلت مشكلة: الملف منزلش، ممكن الرابط غلط أو خاص.")

    except Exception as e:
        print(e) # عشان يظهرلك الخطأ في الـ Terminal
        if "File is too large" in str(e):
             await status_msg.edit_text("❌ الفيديو ده حجمه كبير أوي (أكبر من 50 ميجا) وتليجرام بيرفضه.")
        else:
            await status_msg.edit_text("❌ حصل خطأ أثناء التحميل. تأكد إن الرابط متاح للعام (Public).")
            
        # تنظيف لو فيه ملف اتبقى
        if filename and os.path.exists(filename):
            os.remove(filename)

# ---------------- التشغيل ----------------
if __name__ == "__main__":
    print("Bot is Running V2.0... 🚀")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    app.run_polling()