import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Halo! Saya MaxiBot, bot kau dah hidup! ✅\nTaip /help untuk tengok apa saya boleh buat.")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("/start - Mula bot\n/help - Bantuan\n/hi - Sapa bot")

async def hi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi jugak! Apa khabar? 😊")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Kau cakap: {update.message.text}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("hi", hi))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    print("MaxiBot dah start...")
    app.run_polling()

if __name__ == "__main__":
    main()
