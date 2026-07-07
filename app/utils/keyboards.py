"""Создание клавиатур для бота"""
from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton


def main_keyboard():
    """Главная клавиатура"""
    keyboard = [
        ['🔍 Поиск людей', '� Соцсети'],
        ['👥 Группы ТГ', '💰 Баланс'],
        ['🎟️ Промокод', '⭐ Премиум'],
        ['ℹ️ О боте', '❓ Помощь']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def search_keyboard():
    """Клавиатура поиска"""
    keyboard = [
        ['📲 По номеру', '👤 По имени'],
        ['🔗 По юзернейму', '📧 По email'],
        ['◀️ Назад']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def social_media_keyboard():
    """Клавиатура социальных сетей"""
    keyboard = [
        ['📷 Instagram', '🎵 TikTok'],
        ['✈️ Telegram', '𝕏 Twitter'],
        ['▶️ YouTube', '🌐 Везде'],
        ['◀️ Назад']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def groups_keyboard():
    """Клавиатура работы с группами"""
    keyboard = [
        ['🔎 Найти группу', '⭐ Популярные'],
        ['📋 Мои подписки', '➕ Добавить'],
        ['◀️ Назад']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def contacts_keyboard():
    """Клавиатура работы с контактами"""
    keyboard = [
        ['➕ Добавить контакт', '📋 Список контактов'],
        ['🔍 Поиск контакта', '🗑️ Удалить'],
        ['◀️ Назад']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def inline_search_results(query_type: str) -> InlineKeyboardMarkup:
    """Inline клавиатура для результатов поиска"""
    buttons = [
        [InlineKeyboardButton("💾 Сохранить", callback_data=f"save_{query_type}"),
         InlineKeyboardButton("🔄 Новый поиск", callback_data="new_search")],
        [InlineKeyboardButton("📤 Поделиться", callback_data="share_result")]
    ]
    return InlineKeyboardMarkup(buttons)


def inline_contact_actions() -> InlineKeyboardMarkup:
    """Inline клавиатура действий с контактом"""
    buttons = [
        [InlineKeyboardButton("✏️ Редактировать", callback_data="edit_contact"),
         InlineKeyboardButton("🗑️ Удалить", callback_data="delete_contact")],
        [InlineKeyboardButton("📱 Позвонить", callback_data="call_contact")]
    ]
    return InlineKeyboardMarkup(buttons)
