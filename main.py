"""Главный файл бота"""
import logging
import subprocess
import time
import os
import sys
import asyncio
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    PreCheckoutQueryHandler,
)

from app.config import TELEGRAM_BOT_TOKEN
from app.database.database import init_db
from app.handlers.start_handler import start, help_command, about_command
from app.handlers.search_handler import (
    search_people,
    search_by_phone,
    search_by_name,
    search_by_username,
    search_instagram,
    search_groups,
    process_search,
    search_social_media,
    cancel
)
from app.handlers.payment_handler import (
    add_promo_code,
    apply_promo_code,
    show_balance,
    buy_subscription,
    buy_single_search,
    pre_checkout_callback,
    successful_payment_callback,
    cancel_promo
)
from app.handlers.admin_handler import (
    admin_panel,
    create_promo_start,
    save_promo_code_name,
    save_promo_searches,
    save_promo_usage_limit,
    promo_stats,
    user_stats,
    cancel_admin
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния конверсаций
SEARCH_TYPE, SEARCH_QUERY = range(2)
SOCIAL_PLATFORM = 1
PROMO_INPUT = 0


async def text_handler(update, context):
    """Обработчик текстовых сообщений"""
    text = update.message.text
    
    # Поиск людей
    if text == '🔍 Поиск людей':
        return await search_people(update, context)
    
    # Поиск по номеру
    elif text == '📲 По номеру':
        return await search_by_phone(update, context)
    
    # Поиск по имени
    elif text == '👤 По имени':
        return await search_by_name(update, context)
    
    # Поиск по юзернейму
    elif text == '🔗 По юзернейму':
        return await search_by_username(update, context)
    
    # Соцсети
    elif text == '📊 Соцсети':
        return await search_social_media(update, context)
    
    # Instagram
    elif text == '📷 Instagram':
        return await search_instagram(update, context)
    
    # Группы
    elif text == '👥 Группы ТГ':
        return await search_groups(update, context)
    
    # Баланс
    elif text == '💰 Баланс':
        await show_balance(update, context)
    
    # Промокод
    elif text == '🎟️ Промокод':
        return await add_promo_code(update, context)
    
    # Премиум
    elif text == '⭐ Премиум':
        await buy_subscription(update, context)
    
    # Один поиск
    elif text == '🎁 Один поиск (15 ⭐)':
        await buy_single_search(update, context)
    
    # Помощь
    elif text == '❓ Помощь':
        await help_command(update, context)
    
    # О боте
    elif text == 'ℹ️ О боте':
        await about_command(update, context)
    
    # Назад
    elif text == '◀️ Назад':
        await start(update, context)
    
    else:
        await update.message.reply_text("❓ Не понял команду. Используйте кнопки меню.")


def main():
    """Запуск бота"""
    # Создание приложения
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Обработчики команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    
    # Обработчик поиска
    search_conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex('^🔍 Поиск людей$'), search_people),
            MessageHandler(filters.Regex('^📱 Поиск контактов$'), search_people),
            MessageHandler(filters.Regex('^📊 Соцсети$'), search_social_media),
            MessageHandler(filters.Regex('^👥 Группы ТГ$'), search_groups),
        ],
        states={
            SEARCH_TYPE: [
                MessageHandler(filters.Regex('^📲 По номеру$'), search_by_phone),
                MessageHandler(filters.Regex('^👤 По имени$'), search_by_name),
                MessageHandler(filters.Regex('^🔗 По юзернейму$'), search_by_username),
                MessageHandler(filters.Regex('^📷 Instagram$'), search_instagram),
            ],
            SEARCH_QUERY: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_search),
            ],
            SOCIAL_PLATFORM: [
                MessageHandler(filters.Regex('^📷 Instagram$'), search_instagram),
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex('^◀️ Назад$'), cancel),
            CommandHandler('cancel', cancel),
        ],
    )
    
    app.add_handler(search_conv_handler)
    
    # Обработчик промокодов
    promo_conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex('^🎟️ Промокод$'), add_promo_code),
        ],
        states={
            PROMO_INPUT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, apply_promo_code),
            ],
        },
        fallbacks=[
            CommandHandler('cancel', cancel_promo),
        ],
    )
    
    app.add_handler(promo_conv_handler)
    
    # Обработчики платежей Telegram Stars
    app.add_handler(PreCheckoutQueryHandler(pre_checkout_callback))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    
    # Обработчик текста (должен быть последним)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    
    # Запуск бота
    logger.info("🤖 Бот запущен...")
    
    # Создаём новый event loop для Python 3.14 compatibility
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    app.run_polling(allowed_updates=["message", "callback_query", "pre_checkout_query"])


def start_api_server():
    """Запуск API сервера в отдельном процессе"""
    try:
        logger.info("🌐 Запуск API сервера на порту 5000...")
        # Используем subprocess для запуска uvicorn в отдельном процессе
        subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "5000", "--log-level", "warning"],
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        time.sleep(2)  # Даём серверу время на запуск
        logger.info("✅ API сервер запущен успешно")
    except Exception as e:
        logger.error(f"❌ Ошибка при запуске API сервера: {e}")


if __name__ == '__main__':
    # Инициализируем БД
    init_db()
    logger.info("✅ Database initialized")
    
    # Запускаем API сервер в отдельном процессе
    start_api_server()
    
    # Запускаем бот polling в основном процессе
    main()

