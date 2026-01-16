import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from apscheduler.schedulers.background import BackgroundScheduler

# ===============================
# Logging
# ===============================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===============================
# Configuration
# ===============================
BOT_TOKEN = "8517105128:AAE7PSoWlZdfIkF1DxxUii695MLwcMhbYj8"
TARGET_USER_ID = 6371972449  # The user/chat to which all messages go

# Scheduler
scheduler = BackgroundScheduler()
scheduler.start()


# ===============================
# Start Command
# ===============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! Send me a message, photo, or video — I'll forward it.\n\n"
        "📅 Use /schedule <minutes> <text> to send later."
    )


# ===============================
# Forwarding Handler
# ===============================
async def forward_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    try:
        # Send text
        if msg.text:
            await context.bot.send_message(chat_id=TARGET_USER_ID, text=msg.text)
            await msg.reply_text("✅ Text sent!")

        # Send photo
        elif msg.photo:
            photo_id = msg.photo[-1].file_id
            await context.bot.send_photo(chat_id=TARGET_USER_ID, photo=photo_id)
            await msg.reply_text("✅ Photo sent!")

        # Send video
        elif msg.video:
            video_id = msg.video.file_id
            await context.bot.send_video(chat_id=TARGET_USER_ID, video=video_id)
            await msg.reply_text("✅ Video sent!")

        else:
            await msg.reply_text("⚠️ Only text, photos, or videos are supported.")
    except Exception as e:
        logger.error(f"Error forwarding: {e}")
        await msg.reply_text("❌ Failed to send message.")


# ===============================
# Scheduler Function
# ===============================
def scheduled_send(context: ContextTypes.DEFAULT_TYPE, text):
    try:
        context.bot.send_message(chat_id=TARGET_USER_ID, text=f"⏰ Scheduled Message:\n{text}")
    except Exception as e:
        logger.error(f"Error sending scheduled message: {e}")


# ===============================
# Schedule Command
# ===============================
async def schedule_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        delay = int(context.args[0])
        text = " ".join(context.args[1:])
        if not text:
            await update.message.reply_text("⚠️ Please include a message text.")
            return

        run_time = datetime.now() + timedelta(minutes=delay)
        scheduler.add_job(
            scheduled_send,
            'date',
            run_date=run_time,
            args=[context, text]
        )

        await update.message.reply_text(f"📅 Scheduled message in {delay} minute(s).")
    except (IndexError, ValueError):
        await update.message.reply_text("⚠️ Usage: /schedule <minutes> <message>")
    except Exception as e:
        logger.error(f"Error scheduling: {e}")
        await update.message.reply_text("❌ Failed to schedule message.")


# ===============================
# Main Function
# ===============================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("schedule", schedule_message))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO | filters.VIDEO, forward_message))

    print("🤖 Bot running...")
    print(f"📤 Messages and schedules go to chat ID: {TARGET_USER_ID}")
    app.run_polling()


if __name__ == "__main__":
    main()
