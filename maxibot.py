import os, io, threading
from flask import Flask
from PIL import Image, ImageEnhance, ImageOps, ImageDraw, ImageFont
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
PORT = int(os.environ.get("PORT", 10000))

MENU = {
    "orang": [
        "Tukar Background", "Tukar Baju / Outfit", "Tukar Rambut",
        "Wajah Kartun / Anime", "Wajah 3D Pixar", "Gambar Profile Cantik",
        "Gambar Pasangan / Kahwin", "Gambar Baby / Anak",
        "Gambar Raya", "Tukar Umur Muda / Tua",
    ],
    "bisnes": [
        "Poster Kedai / Makanan", "Produk Jadi Premium", "Logo Kedai",
        "Menu Makanan Sedap", "Saiz Shopee / TikTok / FB",
        "Kedai Nampak Viral", "Script / Caption Iklan",
    ],
    "edit": [
        "Buang Orang / Objek", "HD kan Gambar Blur", "Tukar Musim / Suasana",
        "Gambar Jadi Lukisan", "Buang Watermark / Background",
        "Hitam Putih Jadi Warna",
    ],
    "lain": [
        "Video Pendek Dari Gambar", "Gambar Jadi Sticker WA",
        "Gambar Rumah / Deco", "Kereta Nampak Premium",
        "Makanan Jadi 3D Comel", "Kad Jemputan / Ucapan",
        "Cover Lagu / YouTube",
    ],
}
CAT_NAMES = {"orang":"👤 Gambar Orang", "bisnes":"🏪 Kedai / Bisnes", "edit":"✨ Edit Gambar", "lain":"🔥 Lain-lain Power"}

def main_menu():
    kb = [
        [InlineKeyboardButton("👤 Gambar Orang (10)", callback_data="cat_orang")],
        [InlineKeyboardButton("🏪 Kedai / Bisnes (7)", callback_data="cat_bisnes")],
        [InlineKeyboardButton("✨ Edit Gambar (6)", callback_data="cat_edit")],
        [InlineKeyboardButton("🔥 Lain-lain Power (7)", callback_data="cat_lain")],
    ]
    return InlineKeyboardMarkup(kb)

def cat_menu(cat):
    kb = [[InlineKeyboardButton(x, callback_data=f"ai_{cat}_{i}")] for i, x in enumerate(MENU[cat])]
    kb.append([InlineKeyboardButton("⬅️ Balik Menu", callback_data="back")])
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "🤖 *MaxiBot - 30 Jenis AI Malaysia*\n\nFREE untuk test sekarang!\n\nPilih kategori dulu:",
        parse_mode="Markdown", reply_markup=main_menu()
    )

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "back":
        await q.edit_message_text("🤖 *MaxiBot - 30 Jenis AI Malaysia*\n\nPilih kategori dulu:", parse_mode="Markdown", reply_markup=main_menu())
        return
    if data.startswith("cat_"):
        cat = data.replace("cat_", "")
        await q.edit_message_text(f"{CAT_NAMES[cat]}\n\nPilih 1:", reply_markup=cat_menu(cat))
        return
    if data.startswith("ai_"):
        _, cat, idx = data.split("_")
        name = MENU[cat][int(idx)]
        context.user_data["ai"] = name
        await q.edit_message_text(f"✅ Kau pilih: *{name}*\n\nSekarang hantar 1 gambar.\nBot akan proses & hantar balik.", parse_mode="Markdown")

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = context.user_data.get("ai")
    if not name:
        await update.message.reply_text("Tekan /start dulu, pilih 1 AI, baru hantar gambar ya 😊")
        return
    await update.message.reply_text(f"⏳ Tengah proses: *{name}* ... tunggu sikit ya.", parse_mode="Markdown")
    try:
        photo = update.message.photo[-1]
        f = await photo.get_file()
        data = await f.download_as_bytearray()
        img = Image.open(io.BytesIO(data)).convert("RGB")
        img.thumbnail((1024, 1024))
        # Effect simple untuk test: cerahkan + tambah label
        img = ImageEnhance.Color(img).enhance(1.3)
        img = ImageEnhance.Contrast(img).enhance(1.1)
        d = ImageDraw.Draw(img)
        d.rectangle([0, img.height-45, img.width, img.height], fill=(0,0,0))
        d.text((10, img.height-35), f"MaxiBot - {name} (TEST)", fill=(255,255,255))
        out = io.BytesIO()
        img.save(out, format="JPEG")
        out.seek(0)
        await update.message.reply_photo(photo=out, caption=f"✅ Siap! *{name}*\n\nIni versi TEST. Nak AI sebenar, kita sambung API lepas ni.\n\nTekan /start untuk cuba AI lain.", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"Alamak error: {e}\nCuba hantar gambar lain.")

def run_flask():
    app = Flask(__name__)
    @app.route("/")
    def home():
        return "MaxiBot is Live!"
    app.run(host="0.0.0.0", port=PORT)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    app_bot = ApplicationBuilder().token(BOT_TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CallbackQueryHandler(on_button))
    app_bot.add_handler(MessageHandler(filters.PHOTO, on_photo))
    print("MaxiBot 30 AI - Running...")
    app_bot.run_polling()
