import os
import telebot
from telebot import types
import time

# ===== CONFIG =====
TOKEN = os.getenv("TOKEN")  # Railway environment variable se token lega
CHANNEL_ID = "@sen_hacker_120fps"
REQUIRED_CHANNEL_URL = "https://t.me/AFGHANISTAN_0_0_0"
ADMIN_ID = 8122143945  # <-- apni telegram numeric ID

bot = telebot.TeleBot(TOKEN)

user_data = {}
all_users = set()  # <-- store user ids for broadcast

# ===== /start handler =====
@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    all_users.add(chat_id)  # add user for broadcast
    if 'offline_mode' in globals() and offline_mode:
        bot.send_message(chat_id, "⚠️ Bot is temporarily offline. Please wait until it is online again.")
        return

    keyboard = types.InlineKeyboardMarkup()
    join_btn = types.InlineKeyboardButton(text="✅ Join Channel", url=REQUIRED_CHANNEL_URL)
    confirm_btn = types.InlineKeyboardButton(text="✅ I joined", callback_data="joined")
    keyboard.add(join_btn)
    keyboard.add(confirm_btn)

    bot.send_message(chat_id, "Please join our channel first, then press 'I joined' to continue:", reply_markup=keyboard)

# ===== Callback for 'I joined' button =====
@bot.callback_query_handler(func=lambda call: call.data == "joined")
def joined_check(call):
    chat_id = call.message.chat.id
    bot.send_message(chat_id, "✅ Great! Now send your mobile model.")
    user_data[chat_id] = {}

# ===== Get mobile model =====
@bot.message_handler(func=lambda m: m.chat.id in user_data and 'model' not in user_data[m.chat.id])
def get_model(message):
    chat_id = message.chat.id
    user_data[chat_id]['model'] = message.text

    # Game selection inline buttons
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("PUBG Global", callback_data="game_1"),
        types.InlineKeyboardButton("BGMI", callback_data="game_2"),
        types.InlineKeyboardButton("PUBG KR", callback_data="game_3")
    )

    bot.send_message(chat_id, "Great! Now select your game:", reply_markup=keyboard)

# ===== Game selection callback =====
@bot.callback_query_handler(func=lambda call: call.data.startswith("game_"))
def game_selected(call):
    chat_id = call.message.chat.id
    if chat_id not in user_data:
        bot.send_message(chat_id, "⚠️ Session expired. Send /start to try again.")
        return

    game_map = {
        "game_1": "PUBG Global",
        "game_2": "BGMI",
        "game_3": "PUBG KR"
    }
    game = game_map[call.data]
    user_data[chat_id]['game'] = game

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("✅ Confirm", callback_data="confirm"),
        types.InlineKeyboardButton("❌ Cancel", callback_data="cancel")
    )

    model = user_data[chat_id]['model']
    bot.send_message(chat_id, f"Please confirm your info:\n\n📱 Model: {model}\n🎮 Game: {game}", reply_markup=keyboard)

# ===== Confirmation / cancel callback =====
@bot.callback_query_handler(func=lambda call: call.data in ["confirm", "cancel"])
def confirm_or_cancel(call):
    chat_id = call.message.chat.id
    if chat_id not in user_data:
        bot.send_message(chat_id, "⚠️ Session expired or invalid. Please send /start to begin again.")
        return

    if call.data == "confirm":
        data = user_data[chat_id]
        username = call.from_user.username or call.from_user.first_name

        bot.send_message(CHANNEL_ID, f"👤 User: @{username}\n📱 Model: {data['model']}\n🎮 Game: {data['game']}")
        bot.send_message(chat_id, "✅ Your info has been submitted successfully!", reply_markup=types.ReplyKeyboardRemove())
        user_data.pop(chat_id)
    else:
        bot.send_message(chat_id, "❌ Submission canceled. Send /start to try again.", reply_markup=types.ReplyKeyboardRemove())
        user_data.pop(chat_id)

# ===== Admin broadcast =====
@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text.startswith("/broadcast "))
def broadcast_message(message):
    text = message.text.replace("/broadcast ", "", 1)
    count = 0
    for user_id in all_users:
        try:
            bot.send_message(user_id, f"📢 Broadcast:\n\n{text}")
            count += 1
        except:
            pass
    bot.send_message(ADMIN_ID, f"✅ Broadcast sent to {count} users.")

# ===== Auto-reconnect polling =====
def start_polling():
    while True:
        try:
            bot.polling(none_stop=True, timeout=100)
        except Exception as e:
            print(f"⚠️ Connection error: {e}")
            time.sleep(5)

# ===== Start bot =====
if __name__ == "__main__":
    start_polling()