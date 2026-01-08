import telebot
from telebot import types
import time

# ===== CONFIG =====
TOKEN = "8569766856:AAEg689qoBd0pvdCwAPWG3UQ2fq-mmxuvfM"
CHANNEL_ID = "@sen_hacker_120fps"
REQUIRED_CHANNEL_URL = "https://t.me/AFGHANISTAN_0_0_0"
ADMIN_ID = 8122143945  # <-- apni telegram numeric ID

bot = telebot.TeleBot(TOKEN)

user_data = {}
all_users = set()   # <-- NEW (for broadcast)

# /start handler
@bot.message_handler(commands=['start'])
def start(message):
    all_users.add(message.chat.id)   # <-- NEW

    keyboard = types.InlineKeyboardMarkup()
    join_btn = types.InlineKeyboardButton(
        text="✅ Join Channel", url=REQUIRED_CHANNEL_URL
    )
    confirm_btn = types.InlineKeyboardButton(
        text="✅ I joined", callback_data="joined"
    )
    keyboard.add(join_btn)
    keyboard.add(confirm_btn)

    bot.send_message(
        message.chat.id,
        "Please join our channel first, then press 'I joined' to continue:",
        reply_markup=keyboard
    )

# Callback for 'I joined' button
@bot.callback_query_handler(func=lambda call: call.data == "joined")
def joined_check(call):
    all_users.add(call.message.chat.id)   # <-- NEW
    user_data[call.message.chat.id] = {}
    bot.send_message(call.message.chat.id, "✅ Great! Now send your mobile model.")

# Get mobile model
@bot.message_handler(func=lambda m: m.chat.id in user_data and 'model' not in user_data[m.chat.id])
def get_model(message):
    user_data[message.chat.id]['model'] = message.text

    keyboard = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("PUBG Global", callback_data="game_1")
    btn2 = types.InlineKeyboardButton("BGMI", callback_data="game_2")
    btn3 = types.InlineKeyboardButton("PUBG KR", callback_data="game_3")
    keyboard.add(btn1, btn2, btn3)

    bot.send_message(
        message.chat.id,
        "Great! Now select your game:",
        reply_markup=keyboard
    )

# Game selection callback
@bot.callback_query_handler(func=lambda call: call.data.startswith("game_"))
def game_selected(call):
    if call.message.chat.id not in user_data:
        bot.send_message(call.message.chat.id, "⚠️ Session expired. Send /start to try again.")
        return

    game_map = {
        "game_1": "PUBG Global",
        "game_2": "BGMI",
        "game_3": "PUBG KR"
    }
    game = game_map[call.data]
    user_data[call.message.chat.id]['game'] = game

    keyboard = types.InlineKeyboardMarkup()
    confirm_btn = types.InlineKeyboardButton("✅ Confirm", callback_data="confirm")
    cancel_btn = types.InlineKeyboardButton("❌ Cancel", callback_data="cancel")
    keyboard.add(confirm_btn, cancel_btn)

    model = user_data[call.message.chat.id]['model']
    bot.send_message(
        call.message.chat.id,
        f"Please confirm your info:\n\n📱 Model: {model}\n🎮 Game: {game}",
        reply_markup=keyboard
    )

# Confirmation / cancel callback
@bot.callback_query_handler(func=lambda call: call.data in ["confirm", "cancel"])
def confirm_or_cancel(call):
    if call.message.chat.id not in user_data:
        bot.send_message(call.message.chat.id, "⚠️ Session expired. Send /start again.")
        return

    if call.data == "confirm":
        data = user_data[call.message.chat.id]
        username = call.from_user.username or call.from_user.first_name

        bot.send_message(
            CHANNEL_ID,
            f"👤 User: @{username}\n📱 Model: {data['model']}\n🎮 Game: {data['game']}"
        )
        bot.send_message(call.message.chat.id, "✅ Submitted successfully!")
        user_data.pop(call.message.chat.id)

    else:
        bot.send_message(call.message.chat.id, "❌ Canceled. Send /start again.")
        user_data.pop(call.message.chat.id)

# ===== ADMIN BROADCAST (NEW) =====
@bot.message_handler(commands=['broadcast'])
def broadcast(message):
    if message.chat.id != ADMIN_ID:
        bot.reply_to(message, "❌ You are not admin")
        return

    text = message.text.replace("/broadcast", "").strip()
    if not text:
        bot.reply_to(message, "Use:\n/broadcast your message")
        return

    sent = 0
    failed = 0

    for uid in all_users:
        try:
            bot.send_message(uid, f"📢 Admin Message:\n\n{text}")
            sent += 1
        except:
            failed += 1

    bot.reply_to(message, f"✅ Sent: {sent}\n❌ Failed: {failed}")

# =====================
# Auto-reconnect polling
# =====================
def start_polling():
    while True:
        try:
            bot.polling(none_stop=True, timeout=100)
        except Exception as e:
            print("Error:", e)
            time.sleep(5)

start_polling()