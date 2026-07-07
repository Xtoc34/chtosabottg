"""Обработчик команды /start"""
from telegram import Update
from telegram.ext import ContextTypes
from app.utils.keyboards import main_keyboard
from app.database.database import get_db
from app.database.models import User


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Сохранение пользователя в БД
    db = get_db()
    existing_user = db.query(User).filter(User.user_id == user.id).first()
    
    if not existing_user:
        new_user = User(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
        )
        db.add(new_user)
        db.commit()
        welcome_text = f"👋 Добро пожаловать, {user.first_name}!\n\n"
    else:
        welcome_text = f"👋 С возвращением, {user.first_name}!\n\n"
    
    welcome_text += (
        "🔍 *Active Eye Bot* — ваш помощник в поиске информации\n\n"
        "Я помогу вам:\n"
        "📱 Найти информацию о людях\n"
        "🔗 Поискать в социальных сетях\n"
        "👥 Найти интересные группы в Telegram\n"
        "💾 Сохранить контакты\n\n"
        "Выберите действие ниже 👇"
    )
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=main_keyboard()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    help_text = (
        "📖 *Справка по командам:*\n\n"
        "/start - Главное меню\n"
        "/help - Эта справка\n"
        "/search - Начать поиск\n"
        "/contacts - Управление контактами\n"
        "/groups - Поиск групп\n"
        "/settings - Настройки\n\n"
        "💡 *Советы:*\n"
        "• Используйте кнопки меню для навигации\n"
        "• Сохраняйте интересные контакты\n"
        "• Подпишитесь на рекомендуемые группы\n"
    )
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /about"""
    about_text = (
        "ℹ️ *О боте:*\n\n"
        "*Active Eye Bot v1.0*\n"
        "Телеграм-бот для поиска информации\n\n"
        "*Функции:*\n"
        "🔍 Поиск людей по контактам\n"
        "📱 Поиск по номерам телефонов\n"
        "📷 Поиск в Instagram, TikTok и других соцсетях\n"
        "👥 Поиск групп в Telegram\n"
        "💾 Сохранение и управление контактами\n"
        "📊 История поисков\n\n"
        "*Разработчик:* @combonik\n"
        "*Версия:* 1.0.0\n"
    )
    
    await update.message.reply_text(about_text, parse_mode='Markdown')
