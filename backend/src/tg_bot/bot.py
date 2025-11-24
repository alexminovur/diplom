import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from backend.src.database import new_async_session
from backend.src.models.pending_reg import PendingRegistration


BOT_TOKEN = "7814682220:AAECgs71OOWpqaVJCaBPbbz-oS3-qauyXKY"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠ Неверная ссылка")
        return

    session_id = context.args[0]

    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, session_id)
        if not reg:
            await update.message.reply_text("⛔ Сессия не найдена или истекла")
            return

        reg.tg_chat_id = update.message.chat_id
        await session.commit()

        await update.message.reply_text(
            f"Ваш код подтверждения: {reg.code}\nВведите его в приложении."
        )


def run_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.run_polling()