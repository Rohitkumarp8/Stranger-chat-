"""
=========================================
        CUPID CONNECT PRO BOT
=========================================

Advanced Telegram Dating Bot
Created for Railway / Render / VPS Deployment

Features:
✅ Profile System
✅ Gender Selection
✅ Matchmaking Queue
✅ Anonymous Chat
✅ Photo Sharing
✅ Video Sharing
✅ Video Notes
✅ Voice Notes
✅ Skip Match
✅ Stop Chat
✅ Beautiful UI
✅ Auto Match System
✅ Fast & Mobile Friendly

Install:
pip install python-telegram-bot==20.7

Run:
python main.py
"""

from telegram import (
    Update,
    ReplyKeyboardMarkup,
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# =========================================
# BOT TOKEN
# =========================================

TOKEN = "8935100093:AAHYF_oW7tTnhwsmcSCHGyE0I-riEQ5wTbo"

# =========================================
# DATABASE (Temporary Memory)
# =========================================

users = {}
waiting_male = []
waiting_female = []
waiting_other = []

active_chats = {}

# =========================================
# MENU
# =========================================

menu = [
    ["🔥 Create Profile", "💘 Find Match"],
    ["👤 My Profile", "⛔ Stop Chat"],
    ["⏭ Skip Match"]
]

# =========================================
# START COMMAND
# =========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    welcome_text = """
💖 Welcome To Cupid Connect Pro 💖

━━━━━━━━━━━━━━━━━━
✨ FEATURES
━━━━━━━━━━━━━━━━━━

💬 Anonymous Dating Chat
📸 Send Photos
🎬 Send Videos
🎥 Video Notes
🎙 Voice Messages
⚡ Fast Matchmaking
🚻 Gender Based Matching
🔥 Beautiful Experience

━━━━━━━━━━━━━━━━━━
Create your profile and
start your dating journey 🚀
━━━━━━━━━━━━━━━━━━
"""

    await update.message.reply_text(
        welcome_text,
        reply_markup=ReplyKeyboardMarkup(
            menu,
            resize_keyboard=True
        )
    )

# =========================================
# PROFILE CREATION
# =========================================

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.message.from_user.id
    text = update.message.text

    # CREATE PROFILE

    if text == "🔥 Create Profile":

        context.user_data["creating_profile"] = True

        await update.message.reply_text(
            "Send your profile in this format:\n\n"
            "Name | Age | Gender(Male/Female/Other) | Bio"
        )

        return

    # SAVE PROFILE

    if context.user_data.get("creating_profile"):

        try:
            name, age, gender, bio = text.split("|")

            gender = gender.strip().lower()

            users[user_id] = {
                "name": name.strip(),
                "age": age.strip(),
                "gender": gender,
                "bio": bio.strip()
            }

            context.user_data["creating_profile"] = False

            await update.message.reply_text(
                f"✅ Profile Created Successfully!\n\n"
                f"👤 Name: {name.strip()}\n"
                f"🎂 Age: {age.strip()}\n"
                f"🚻 Gender: {gender.title()}\n"
                f"📝 Bio: {bio.strip()}"
            )

        except:
            await update.message.reply_text(
                "❌ Wrong format.\n\n"
                "Example:\n"
                "Rohit | 19 | Male | Love music"
            )

        return

    # MY PROFILE

    if text == "👤 My Profile":

        if user_id not in users:
            await update.message.reply_text(
                "⚠️ Create your profile first."
            )
            return

        p = users[user_id]

        await update.message.reply_text(
            f"👤 {p['name']}\n"
            f"🎂 {p['age']}\n"
            f"🚻 {p['gender'].title()}\n"
            f"📝 {p['bio']}"
        )

        return

    # FIND MATCH

    if text == "💘 Find Match":

        if user_id not in users:
            await update.message.reply_text(
                "⚠️ Create profile first."
            )
            return

        if user_id in active_chats:
            await update.message.reply_text(
                "💬 You are already chatting."
            )
            return

        gender = users[user_id]["gender"]

        await update.message.reply_text(
            "🔍 Searching for your perfect match..."
        )

        if gender == "male":
            waiting_male.append(user_id)

        elif gender == "female":
            waiting_female.append(user_id)

        else:
            waiting_other.append(user_id)

        await match_users(context)

        return

    # STOP CHAT

    if text == "⛔ Stop Chat":

        await stop_chat(user_id, context)

        await update.message.reply_text(
            "✅ Chat ended."
        )

        return

    # SKIP MATCH

    if text == "⏭ Skip Match":

        if user_id in active_chats:

            partner = active_chats[user_id]

            await stop_chat(user_id, context)

            await context.bot.send_message(
                partner,
                "⏭ Stranger skipped the chat."
            )

            await update.message.reply_text(
                "🔄 Finding new match..."
            )

        return

    # NORMAL CHAT

    if user_id in active_chats:

        partner = active_chats[user_id]

        await context.bot.send_message(
            partner,
            f"💬 Stranger:\n{text}"
        )

# =========================================
# MATCH SYSTEM
# =========================================

async def match_users(context):

    while waiting_male and waiting_female:

        male = waiting_male.pop(0)
        female = waiting_female.pop(0)

        active_chats[male] = female
        active_chats[female] = male

        await context.bot.send_message(
            male,
            "💞 Match Found! Start chatting now."
        )

        await context.bot.send_message(
            female,
            "💞 Match Found! Start chatting now."
        )

# =========================================
# STOP CHAT FUNCTION
# =========================================

async def stop_chat(user_id, context):

    if user_id in active_chats:

        partner = active_chats[user_id]

        del active_chats[user_id]

        if partner in active_chats:
            del active_chats[partner]

        await context.bot.send_message(
            partner,
            "❌ Stranger left the chat."
        )

# =========================================
# MEDIA HANDLER
# =========================================

async def media_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.message.from_user.id

    if user_id not in active_chats:
        return

    partner = active_chats[user_id]

    # PHOTO

    if update.message.photo:

        await context.bot.send_photo(
            partner,
            update.message.photo[-1].file_id,
            caption="📸 Stranger sent a photo"
        )

    # VIDEO

    elif update.message.video:

        await context.bot.send_video(
            partner,
            update.message.video.file_id,
            caption="🎬 Stranger sent a video"
        )

    # VIDEO NOTE

    elif update.message.video_note:

        await context.bot.send_video_note(
            partner,
            update.message.video_note.file_id
        )

    # VOICE

    elif update.message.voice:

        await context.bot.send_voice(
            partner,
            update.message.voice.file_id
        )

# =========================================
# MAIN FUNCTION
# =========================================

def main():

    print("💖 Cupid Connect Pro Bot Running...")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_text
        )
    )

    app.add_handler(
        MessageHandler(
            filters.PHOTO |
            filters.VIDEO |
            filters.VIDEO_NOTE |
            filters.VOICE,
            media_handler
        )
    )

    app.run_polling()

# =========================================

if __name__ == "__main__":
    main()
