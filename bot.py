import os
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

TRIGGER_KEYWORDS = ["សួស្តី", "hello", "hi", "ជំនួយ", "help"]

KEYBOARD_BUTTONS = [
    [KeyboardButton("📋 ព័ត៌មាន"), KeyboardButton("📞 ទំនាក់ទំនង")],
    [KeyboardButton("❓ ជំនួយ"), KeyboardButton("🔙 ត្រឡប់")],
]
REPLY_MARKUP = ReplyKeyboardMarkup(
    KEYBOARD_BUTTONS,
    resize_keyboard=True,
    one_time_keyboard=False,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 សួស្តី! ខ្ញុំជា Bot របស់អ្នក។\n"
        "សូមវាយ *សួស្តី*, *hello*, *hi*, *ជំនួយ*, ឬ *help* ដើម្បីបើក keyboard។",
        parse_mode="Markdown",
        reply_markup=REPLY_MARKUP,
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    lower = text.lower().strip()

    if any(kw in lower for kw in TRIGGER_KEYWORDS):
        await update.message.reply_text(
            f"✅ ខ្ញុំបានឮ: *{text}*\nសូមជ្រើសរើសពី keyboard ខាងក្រោម:",
            parse_mode="Markdown",
            reply_markup=REPLY_MARKUP,
        )
    elif text == "📋 ព័ត៌មាន":
        await update.message.reply_text(
            "ℹ️ *ព័ត៌មាន*\nBot នេះជួយអ្នកក្នុង group ដោយបង្ហាញ keyboard ស្វ័យប្រវត្តិ។",
            parse_mode="Markdown",
            reply_markup=REPLY_MARKUP,
        )
    elif text == "📞 ទំនាក់ទំនង":
        await update.message.reply_text(
            "📞 *ទំនាក់ទំនង*\nសូមទំនាក់ទំនងតាម: @admin",
            parse_mode="Markdown",
            reply_markup=REPLY_MARKUP,
        )
    elif text == "❓ ជំនួយ":
        await update.message.reply_text(
            "❓ *ជំនួយ*\nវាយ: `សួស្តី`, `hello`, `hi`, `ជំនួយ`, ឬ `help` ដើម្បីបង្ហាញ keyboard ។",
            parse_mode="Markdown",
            reply_markup=REPLY_MARKUP,
        )
    elif text == "🔙 ត្រឡប់":
        await update.message.reply_text(
            "🔙 បានត្រឡប់ទៅ menu ដើម។",
            reply_markup=REPLY_MARKUP,
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *របៀបប្រើ Bot*\n\n"
        "• វាយ `សួស្តី` ឬ `hello` ដើម្បីបើក keyboard\n"
        "• Bot ធ្វើការទាំងក្នុង *group* និង *private chat*\n"
        "• Commands: /start /help /setkeyword",
        parse_mode="Markdown",
        reply_markup=REPLY_MARKUP,
    )


async def setkeyword_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "ការប្រើ: `/setkeyword ពាក្យ1 ពាក្យ2 ...`\n"
            "ឧទាហរណ៍: `/setkeyword ជំនួយ hello hi`\n\n"
            f"ពាក្យបច្ចុប្បន្ន: `{', '.join(TRIGGER_KEYWORDS)}`",
            parse_mode="Markdown",
        )
        return

    new_keywords = [kw.lower().strip() for kw in context.args]
    TRIGGER_KEYWORDS.clear()
    TRIGGER_KEYWORDS.extend(new_keywords)

    await update.message.reply_text(
        f"✅ បានកំណត់ keyword ថ្មី:\n`{', '.join(TRIGGER_KEYWORDS)}`",
        parse_mode="Markdown",
    )


def main():
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN មិនទាន់កំណត់!")
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("setkeyword", setkeyword_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot កំពុងដំណើរការ...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
