import os
from asyncio import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

TOKEN = "8847921704:AAEdzK6rQvURYWOhm4BiM7NnyavOZGg0YcU"
ADMIN_ID = 7720536464

# Dummy Web Server (Render Web Service Error Se Bachane Ke Liye)
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is Running!")

def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

# Telegram Bot Logic
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Namaste! Aap apna message yahan likhein, hum aapse jald hi contact karenge.")

async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    chat_id = update.message.chat_id

    if chat_id != ADMIN_ID:
        text_to_admin = (
            f"📩 Naya Message!\n"
            f"User: @{user.username if user.username else 'No Username'}\n"
            f"ID: {user.id}\n\n"
            f"Message: {update.message.text}"
        )
        await context.bot.send_message(chat_id=ADMIN_ID, text=text_to_admin)
        await update.message.reply_text("Aapka message mil gaya hai, hum jald hi reply karenge.")

    elif update.message.reply_to_message:
        try:
            original_text = update.message.reply_to_message.text
            if "ID: " in original_text:
                target_id = int(original_text.split("ID: ")[1].split("\n")[0].strip())
                await context.bot.send_message(chat_id=target_id, text=f"💬 Admin Reply:\n{update.message.text}")
                await update.message.reply_text("✅ Message user ko bhej diya gaya hai!")
            else:
                await update.message.reply_text("❌ Error: Kripya notification message par hi reply karein.")
        except Exception as e:
            await update.message.reply_text(f"❌ Error: Message bhejane me dikkat aayi. ({e})")

if __name__ == '__main__':
    # Start Dummy Web Server in Background
    threading.Thread(target=run_dummy_server, daemon=True).start()
    
    # Start Bot
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_message))

    print("Bot chalu ho gaya hai!")
    app.run_polling()