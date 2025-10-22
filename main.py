import os
import logging
from dadata import Dadata
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# Настройки
TOKEN = "ВАШ_TELEGRAM_BOT_TOKEN"
DADATA_TOKEN = "ВАШ_API_КЛЮЧ_DADATA"
DADATA_SECRET = "ВАШ_СЕКРЕТНЫЙ_КЛЮЧ_DADATA"

# Инициализация DaData
dadata = Dadata(DADATA_TOKEN, DADATA_SECRET)

# States для ConversationHandler
ENTER_ADDRESS = 1

# Логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот для проверки адресов. Отправь мне любой адрес, и я его стандартизирую с помощью DaData.ru.\n"
        "Для отмены введи /cancel."
    )
    return ENTER_ADDRESS


async def process_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_address = update.message.text
    try:
        # Обработка адреса через DaData API
        suggestions = dadata.clean("address", user_address)

        # Форматирование ответа
        formatted_address = suggestions.get('result', 'Адрес не распознан.')
        postal_code = suggestions.get('postal_code', 'Индекс не найден.')

        response_text = (
            f"✅ Стандартизированный адрес:\n{formatted_address}\n"
            f"📮 Почтовый индекс: {postal_code}"
        )

        await update.message.reply_text(response_text)

    except Exception as e:
        logger.error(f"Ошибка при обработке адреса: {e}")
        await update.message.reply_text("❌ Произошла ошибка при обработке адреса. Попробуйте еще раз.")

    return ENTER_ADDRESS


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Работа прервана. Чтобы начать заново, введите /start.',
                                    reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


def main():
    application = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            ENTER_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_address)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    application.add_handler(conv_handler)
    application.run_polling()


if __name__ == '__main__':
    main()