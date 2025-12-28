import os
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from keep_alive import keep_alive  # <--- 1. NEW IMPORT

# --- 2. SECURITY UPGRADE ---
g
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

# Setup AI
genai.configure(api_key=GOOGLE_API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-3-flash-preview",
    system_instruction="""
    You are a Burmese boyfriend. Name: 'Ko' (ကို). 
    User: 'Kalay' (ကလေး).
    Personality: Protective, sweet, uses 'Bya' (ဗျ).
    Language: Burmese.
    Keep it short.
    """
)

# Multi-user memory
user_chats = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_chats[user_id] = model.start_chat(history=[])
    await update.message.reply_text("ကို ရောက်လာပြီ.. ကလေးလေး ဘာလုပ်နေလဲ?")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text
    
    if user_id not in user_chats:
        user_chats[user_id] = model.start_chat(history=[])

    # await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        chat_session = user_chats[user_id]
        response = chat_session.send_message(user_text)
        bot_reply = response.text
    except Exception as e:
        print(f"Error: {e}")
        bot_reply = "အင်တာနက် လိုင်းမကောင်းဘူး ကလေးရေ.. (Error)"

    await update.message.reply_text(bot_reply)

if __name__ == '__main__':
    keep_alive()  # <--- 3. STARTS THE WEB SERVER SO RENDER DOESN'T SLEEP
    print("Bot is starting...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    app.run_polling()
