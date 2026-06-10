import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === SOZLAMALAR ===
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

# Har foydalanuvchi uchun suhbat tarixi
conversation_history = {}

# Anthropic client
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# === /start buyrug'i ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men Claude AI bilan ishlaydigon botman 🤖\n"
        "Menga istalgan savol bering!\n\n"
        "/yangi — yangi suhbat boshlash\n"
        "/yordam — yordam"
    )

# === /yangi buyrug'i ===
async def yangi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text("✅ Yangi suhbat boshlandi!")

# === /yordam buyrug'i ===
async def yordam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Yordam:\n\n"
        "• Menga istalgan savol yuboring\n"
        "• /yangi — suhbatni tozalash\n"
        "• /yordam — bu xabar"
    )

# === Xabarlarni qayta ishlash ===
async def xabar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    # Suhbat tarixini boshlash
    if user_id not in conversation_history:
        conversation_history[user_id] = []

    # Foydalanuvchi xabarini qo'shish
    conversation_history[user_id].append({
        "role": "user",
        "content": user_text
    })

    # "Yozmoqda..." ko'rsatish
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    try:
        # Claude API ga so'rov
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system="Siz foydali va do'stona yordamchisiz. O'zbek tilida javob bering.",
            messages=conversation_history[user_id]
        )

        bot_reply = response.content[0].text

        # Bot javobini tarixga qo'shish
        conversation_history[user_id].append({
            "role": "assistant",
            "content": bot_reply
        })

        # Tarixni 20 ta xabar bilan cheklash
        if len(conversation_history[user_id]) > 20:
            conversation_history[user_id] = conversation_history[user_id][-20:]

        await update.message.reply_text(bot_reply)

    except Exception as e:
        await update.message.reply_text(
            f"❌ Xatolik yuz berdi: {str(e)}\n\nIltimos qayta urinib ko'ring."
        )

# === Botni ishga tushirish ===
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("yangi", yangi))
    app.add_handler(CommandHandler("yordam", yordam))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, xabar))

    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
