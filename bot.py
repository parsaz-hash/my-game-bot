import logging
import random
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from geopy.distance import geodesic

# High Speed Config
logging.basicConfig(level=logging.ERROR)
TOKEN = "8607851457:AAHMVk_qJwjZmz5fPB7kAlKmi6OtNp79Yc0"

# Game 1: Street View Data
STREET_LOCS = [
    {"city": "Tehran, Iran", "lat": 35.6997, "lon": 51.3380, "sv": "https://www.google.com/maps/@40.75797,-73.98554,3a,75y,342h,90t/data=!3m8!1e1!3m6!1s-F6vGZ_X9-kAAAQfD_Z5_w!2e0!3e2!7i13312!8i66569"},
    {"city": "Paris, France", "lat": 48.8584, "lon": 2.2945, "sv": "https://www.google.com/maps/@27.17514,78.04214,3a,75y,15h,90t/data=!3m8!1e1!3m6!1s-T6vGZ_X9-kAAAQfD_Z5_w!2e0!3e2!7i13312!8i66560"},
    {"city": "Rome, Italy", "lat": 41.8902, "lon": 12.4922, "sv": "https://www.google.com/maps/@27.17514,78.04214,3a,75y,15h,90t/data=!3m8!1e1!3m6!1s-T6vGZ_X9-kAAAQfD_Z5_w!2e0!3e2!7i13312!8i66561"},
    {"city": "Tokyo, Japan", "lat": 35.6595, "lon": 139.7005, "sv": "https://www.google.com/maps/@35.6595,139.7005,3a,75y,90h,90t/data=!3m4!1e1"},
    {"city": "New York, USA", "lat": 40.7580, "lon": -73.9855, "sv": "https://www.google.com/maps/@40.7580,-73.9855,3a,75y,90h,90t/data=!3m4!1e1"}
]

# Game 2: Flag Quiz Data
FLAGS_DATA = [
    {"country": "Iran", "correct": "IR", "options": ["IR", "IQ", "TJ"]},
    {"country": "Germany", "correct": "DE", "options": ["DE", "BE", "AT"]},
    {"country": "Japan", "correct": "JP", "options": ["JP", "KR", "CN"]},
    {"country": "Brazil", "correct": "BR", "options": ["BR", "AR", "CO"]}
]

def main_menu():
    return ReplyKeyboardMarkup([["📍 GeoGuessr", "🚩 Flag Quiz"], ["🏆 Score", "ℹ️ Help"]], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to World Explorer! 🌍\nChoose your game:", reply_markup=main_menu())

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    
    if text == "📍 GeoGuessr":
        target = random.choice(STREET_LOCS)
        context.user_data['mode'] = 'geo'
        context.user_data['target'] = target
        kb = [[KeyboardButton("📍 Send Location", request_location=True)], ["🔙 Back"]]
        await update.message.reply_text(
            f"🌍 **Where is this?**\n\n1. [Open Street View]({target['sv']})\n2. Send your location guess!",
            parse_mode="Markdown", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True)
        )

    elif text == "🚩 Flag Quiz":
        item = random.choice(FLAGS_DATA)
        context.user_data['mode'] = 'flag'
        context.user_data['correct_flag'] = item['correct']
        options = item['options']
        random.shuffle(options)
        kb = [options, ["🔙 Back"]]
        await update.message.reply_text(f"Which flag code belongs to: **{item['country']}**?", parse_mode="Markdown", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))

    elif context.user_data.get('mode') == 'flag' and text != "🔙 Back":
        correct = context.user_data.get('correct_flag')
        if text == correct:
            await update.message.reply_text("✅ Correct!", reply_markup=main_menu())
        else:
            await update.message.reply_text(f"❌ Wrong! Correct was: {correct}", reply_markup=main_menu())
        context.user_data['mode'] = None

    elif text == "🔙 Back":
        await update.message.reply_text("Main Menu:", reply_markup=main_menu())

async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('mode') != 'geo': return
    user_loc = update.message.location
    target = context.user_data.get('target')
    dist = int(geodesic((user_loc.latitude, user_loc.longitude), (target['lat'], target['lon'])).km)
    await update.message.reply_text(f"🏁 Target: {target['city']}\n📏 Error: {dist} km", reply_markup=main_menu())

if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.LOCATION, handle_location))
    app.run_polling()
