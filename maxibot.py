import os, io, threading, json, requests, time
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
REPLICATE_TOKEN = os.environ.get("REPLICATE_API_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID", "")
PORT = int(os.environ.get("PORT", 10000))
flask_app = Flask(__name__)

@flask_app.route("/")
def home(): return "MaxiBot Live!"
@flask_app.route("/ping")
def ping(): return "OK"

def load_json(name):
    try:
        with open(name) as f: return json.load(f)
    except: return {}
def save_json(name, d):
    with open(name, "w") as f: json.dump(d, f)
def get_credit(uid): return load_json("credits.json").get(str(uid), 0)
def set_credit(uid, v):
    d = load_json("credits.json"); d[str(uid)] = v; save_json("credits.json", d)
def add_credit(uid, v): set_credit(uid, get_credit(uid)+v)
def is_unlimited(uid):
    exp = load_json("unlimited.json").get(str(uid), 0)
    return time.time() < exp
def set_unlimited(uid, hari):
    d = load_json("unlimited.json"); d[str(uid)] = time.time() + (hari*86400); save_json("unlimited.json", d)

BIASA = ["Tukar Background","Tukar Baju","Tukar Rambut","HD kan Gambar","Hitam Putih Jadi Warna","Buang Background","Gambar Jadi Lukisan","Tukar Musim","Buang Orang","Gambar Profile","Poster Kedai","Produk Premium","Menu Makanan","Saiz Shopee","Kedai Viral","Gambar Rumah","Kereta Premium","Makanan 3D","Sticker WA","Cover YouTube"]
LIMITED = ["Wajah 3D Pixar","Wajah Kartun Anime","Gambar Kahwin","Gambar Raya Premium","Gambar Baby Premium","Tukar Umur","Logo Kedai Premium","Kad Jemputan Premium","Video Cinematic","Gambar Pasangan Premium"]

HARGA = "HARGA MAXIBOT\n\nUNLIMITED AI BIASA:\nSehari RM5\n3 Hari RM12\nSeminggu RM35\nSebulan RM49\n\nKREDIT AI LIMITED:\nRM5 = 10 kredit\nRM10 = 25 kredit\nRM20 = 60 kredit\n1 gambar Limited = 1 kredit\n\nCara beli: Bank in Maybank - TUKAR NOMBOR NI, hantar resit kat admin"

def main_menu():
    kb = [[InlineKeyboardButton("AI Biasa (20) - Unlimited RM5 Sehari", callback_data="cat_biasa")],[InlineKeyboardButton("AI Limited (10) - Kena Kredit", callback_data="cat_limited")],[InlineKeyboardButton("Beli / Harga", callback_data="beli")],[InlineKeyboardButton("Cek Status Saya", callback_data="cek")]]
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    status = "UNLIMITED ✅" if is_unlimited(uid) else "Belum Unlimited ❌"
    await update.message.reply_text(f"MaxiBot AI - 30 Jenis\n\nStatus: {status}\nKredit Limited: {get_credit(uid)}\n\nPilih:", reply_markup=main_menu())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    if q.data == "beli": await q.edit_message_text(HARGA); return
    if q.data == "cek":
        uid = update.effective_user.id
        await q.edit_message_text(f"Status: {'UNLIMITED ✅' if is_unlimited(uid) else 'Belum Unlimited'}\nKredit Limited: {get_credit(uid)}"); return
    if q.data == "back": await q.edit_message_text("Pilih:", reply_markup=main_menu()); return
    if q.data.startswith("cat_"):
        cat = q.data.replace("cat_", "")
        lst = BIASA if cat == "biasa" else LIMITED
        kb = [[InlineKeyboardButton(x, callback_data=f"ai_{cat}_{i}")] for i, x in enumerate(lst)]
        kb.append([InlineKeyboardButton("Balik", callback_data="back")])
        await q.edit_message_text("Pilih 1:", reply_markup=InlineKeyboardMarkup(kb)); return
    if q.data.startswith("ai_"):
        _, cat, idx = q.data.split("_")
        name = (BIASA if cat=="biasa" else LIMITED)[int(idx)]
        context.user_data["ai"] = name; context.user_data["cat"] = cat; context.user_data["prompt"] = name
        await q.edit_message_text(f"Kau pilih: {name}\n\nSekarang hantar 1 gambar.")

async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["prompt"] = update.message.text; context.user_data["ai"] = update.message.text; context.user_data["cat"] = "biasa"
    await update.message.reply_text(f"Faham: {update.message.text}\nHantar 1 gambar.")

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    cat = context.user_data.get("cat", "biasa")
    name = context.user_data.get("ai", "edit")
    user_prompt = context.user_data.get("prompt", "make beautiful")
    prompt = f"{user_prompt}, ultra realistic, keep same face 100% identical, high detail, 4k, professional photography, perfect lighting, do not change face"
    if cat == "limited":
        if get_credit(uid) <= 0:
            await update.message.reply_text("AI Limited ni wajib kredit.\n\n" + HARGA); return
    else:
        if not is_unlimited(uid) and get_credit(uid) <= 0:
            await update.message.reply_text("Kena Unlimited atau ada kredit.\n\n" + HARGA); return
    await update.message.reply_text(f"AI tengah buat betul-betul: {name} ... Tunggu 20-30 saat")
    try:
        photo = update.message.photo[-1]; f = await photo.get_file(); img_url = f.file_path
        headers = {"Authorization": f"Bearer {REPLICATE_TOKEN}", "Content-Type": "application/json"}
        r = requests.post("https://api.replicate.com/v1/models/black-forest-labs/flux-kontext-pro/predictions", headers=headers, json={"input": {"image": img_url, "prompt": prompt}}, timeout=30)
        get_url = r.json().get("urls", {}).get("get")
        if not get_url:
            await update.message.reply_text(f"Replicate error: {r.text[:200]}"); return
        for _ in range(30):
            time.sleep(2); rr = requests.get(get_url, headers=headers, timeout=20).json()
            if rr.get("status") == "succeeded":
                out_url = rr["output"]
                if isinstance(out_url, list): out_url = out_url[0]
                if cat == "limited" or not is_unlimited(uid):
                    set_credit(uid, get_credit(uid)-1)
                img_data = requests.get(out_url, timeout=30).content
                await update.message.reply_photo(photo=io.BytesIO(img_data), caption=f"Siap! {name}\nBaki kredit: {get_credit(uid)}")
                return
            if rr.get("status") in ["failed","canceled"]: break
        await update.message.reply_text("AI gagal. Kredit tak ditolak.")
    except Exception as e: await update.message.reply_text(f"Error: {e}\nPastikan REPLICATE_API_TOKEN dah letak kat Render.")

async def tambah_unlimited(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_user.id) != str(ADMIN_ID): return
    try:
        _, target, hari = update.message.text.split()
        set_unlimited(int(target), int(hari))
        await update.message.reply_text(f"Dah bagi UNLIMITED {hari} hari kat {target}")
    except: await update.message.reply_text("Cara: /tambah_unlimited [ID] [1/3/7/30]")
async def tambah(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_user.id) != str(ADMIN_ID): return
    try:
        _, target, amount = update.message.text.split(); add_credit(int(target), int(amount))
        await update.message.reply_text(f"Dah tambah {amount} kredit kat {target}")
    except: await update.message.reply_text("Cara: /tambah [ID] [jumlah]")
async def cek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"Status: {'UNLIMITED ✅' if is_unlimited(uid) else 'Belum Unlimited'}\nKredit Limited: {get_credit(uid)}")

app_bot = ApplicationBuilder().token(BOT_TOKEN).build()
app_bot.add_handler(CommandHandler("start", start))
app_bot.add_handler(CommandHandler("cek", cek))
app_bot.add_handler(CommandHandler("tambah", tambah))
app_bot.add_handler(CommandHandler("tambah_unlimited", tambah_unlimited))
app_bot.add_handler(CallbackQueryHandler(on_button))
app_bot.add_handler(MessageHandler(filters.PHOTO, on_photo))
app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
def run_bot(): app_bot.run_polling()
if __name__ == "__main__":
    threading.Thread(target=lambda: flask_app.run(host="0.0.0.0", port=PORT), daemon=True).start()
    run_bot()
