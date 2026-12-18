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

HARGA = "HARGA MAXIBOT\n\nUNLIMITED AI BIASA:\nSehari RM5\n3 Hari RM12\nSeminggu RM35\nSebulan RM49\n\nKREDIT AI LIMITED:\nRM5 = 10 kredit\nRM10 = 25 kredit\nRM20 = 60 kredit\n1 gambar Limited = 1 kredit\n\nCara beli: Bank in Maybank - TUKAR NOMBOR NI, hantar resit"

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
        kb.append(
