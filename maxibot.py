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

CREDIT_FILE = "credits.json"
def load_credits():
    try:
        with open(CREDIT_FILE) as f: return json.load(f)
    except: return {}
def save_credits(d):
    with open(CREDIT_FILE, "w") as f: json.dump(d, f)
def get_credit(uid): return load_credits().get(str(uid), 2)
def set_credit(uid, val):
    d = load_credits(); d[str(uid)] = val; save_credits(d)
def add_credit(uid, val): set_credit(uid, get_credit(uid)+val)

HARGA = "💰 HARGA MAXIBOT\n\n1 gambar = 1 kredit\nRM5 = 10 kredit\nRM10 = 25 kredit\nRM20 = 60 kredit\n\nCara beli:\n1. Bank in ke Maybank kau - TUKAR NOMBOR NI\n2. Hantar resit kat sini\n3. Admin tambah kredit kau\n\nTaip /start untuk mula"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    c = get_credit(uid)
    kb = [[InlineKeyboardButton("🛒 Beli Kredit", callback_data="beli")],[InlineKeyboardButton("🎨 Mula Edit", callback_data="mula")]]
    await update.message.reply_text(f"🤖 MaxiBot AI Betul-Betul POWER\n\nKredit kau: {c}\n\nTaip je apa kau nak, contoh:\ntukar baju jadi baju melayu merah\ntukar background jadi kat Paris\njadikan muka ni kartun pixar\n\nLepas taip, hantar 1 gambar.", reply_markup=InlineKeyboardMarkup(kb))

async def beli(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HARGA)

async def tambah(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_user.id) != str(ADMIN_ID):
        await update.message.reply_text("Admin je boleh guna ni.")
        return
    try:
        _, target, amount = update.message.text.split()
        add_credit(int(target), int(amount))
        await update.message.reply_text(f"Dah tambah {amount} kredit kat {target}. Baki dia: {get_credit(int(target))}")
    except:
        await update.message.reply_text("Cara: /tambah [ID user] [jumlah]\nContoh: /tambah 123456 10")

async def cek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Kredit kau: {get_credit(update.effective_user.id)}\n\nTaip /beli untuk topup.")

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    if q.data == "beli": await q.edit_message_text(HARGA)
    if q.data == "mula": await q.edit_message_text("Taip je arahan kau, contoh: tukar baju jadi merah\n\nLepas tu hantar gambar.")

async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["prompt"] = update.message.text
    await update.message.reply_text(f"Faham: {update.message.text}\n\nKredit kau: {get_credit(update.effective_user.id)}\n\nSekarang hantar 1 gambar.")

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user_prompt = context.user_data.get("prompt", "make this photo beautiful")
    prompt = f"{user_prompt}, ultra realistic, keep same face 100% identical, keep same person, high detail, sharp, professional photography, 4k, natural skin texture, perfect lighting, do not change face, do not distort"
    if get_credit(uid) <= 0:
        await update.message.reply_text("Kredit kau habis.\n\n" + HARGA)
        return
    await update.message.reply_text(f"AI tengah buat betul-betul: {user_prompt} ...\nTunggu 20-30 saat ya.")
    try:
