"""Обработчики команд поиска"""
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from app.utils.keyboards import search_keyboard, social_media_keyboard, main_keyboard
from app.utils.search import PersonSearcher, SocialMediaSearcher, GroupSearcher
from app.handlers.payment_handler import check_balance, deduct_search, buy_single_search
from app.database.database import get_db
from app.database.models import SearchResult, Contact
import json

# Состояния конверсации
SEARCH_TYPE, SEARCH_QUERY = range(2)
SOCIAL_PLATFORM = 1


async def search_people(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начать поиск людей"""
    await update.message.reply_text(
        "🔍 *Поиск людей*\n\n"
        "Выберите способ поиска:",
        parse_mode='Markdown',
        reply_markup=search_keyboard()
    )
    return SEARCH_TYPE


async def search_by_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Поиск по номеру телефона"""
    await update.message.reply_text(
        "📲 Введите номер телефона:\n"
        "(Например: +7 (999) 123-45-67)"
    )
    context.user_data['search_type'] = 'phone'
    return SEARCH_QUERY


async def search_by_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Поиск по имени"""
    await update.message.reply_text(
        "👤 Введите имя или фамилию:"
    )
    context.user_data['search_type'] = 'name'
    return SEARCH_QUERY


async def search_by_username(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Поиск по юзернейму"""
    await update.message.reply_text(
        "🔗 Введите юзернейм (с @ или без):\n"
        "Пример: @username или username"
    )
    context.user_data['search_type'] = 'username'
    return SEARCH_QUERY


async def process_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка результатов поиска"""
    query = update.message.text
    search_type = context.user_data.get('search_type', 'unknown')
    user_id = update.effective_user.id
    
    # Проверить баланс
    balance = await check_balance(user_id)
    
    # Если нет премиума и нет бесплатных проверок
    if not balance['has_premium'] and balance['free_searches'] <= 0:
        await update.message.reply_text(
            "❌ *Недостаточно поисков!*\n\n"
            "💰 Ваш баланс: 0 проверок\n\n"
            "*Варианты:*\n"
            "1️⃣ Купить один поиск за 15 звезд\n"
            "2️⃣ Купить премиум на месяц за 1000 звезд\n"
            "3️⃣ Активировать промокод\n",
            parse_mode='Markdown'
        )
        
        # Предложить купить
        keyboard = [
            ['🎁 Один поиск (15 ⭐)', '⭐ Премиум (1000 ⭐)'],
            ['◀️ Назад']
        ]
        from telegram import ReplyKeyboardMarkup
        await update.message.reply_text(
            "Выберите действие:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        return ConversationHandler.END
    
    # Списать один поиск
    deducted = await deduct_search(user_id)
    if not deducted:
        await update.message.reply_text("❌ Ошибка при списании поиска")
        return ConversationHandler.END
    
    # Отправить статус поиска
    await update.message.reply_text(
        f"⏳ Ищу информацию: *{query}*\n"
        "Пожалуйста, подождите...",
        parse_mode='Markdown'
    )
    
    # Выполнение поиска в зависимости от типа
    if search_type == 'phone':
        result = PersonSearcher.search_by_phone(query)
        search_record_type = 'phone'
    elif search_type == 'name':
        result = PersonSearcher.search_by_name(query)
        search_record_type = 'name'
    elif search_type == 'username':
        # Удаляем @ если пользователь его ввел
        username_query = query.lstrip('@')
        result = PersonSearcher.search_by_username(username_query)
        
        # Найти публичные группы где пользователь
        from app.utils.search import PublicGroupFinder
        public_channels = PublicGroupFinder.find_public_channels(username_query)
        result['public_channels'] = public_channels
        
        search_record_type = 'username'
        query = username_query  # Сохраняем очищенный query
    else:
        result = {}
        search_record_type = 'unknown'
    
    # Сохранение результата в БД
    db = get_db()
    search_record = SearchResult(
        user_id=user_id,
        query=query,
        username=result.get('username'),
        phone=result.get('phone'),
        first_name=result.get('first_name'),
        last_name=result.get('last_name'),
        bio=result.get('bio'),
        username_history=json.dumps(result.get('username_history', [])),
        phone_history=json.dumps(result.get('phone_history', [])),
        instagram=result.get('instagram'),
        tiktok=result.get('tiktok'),
        telegram_username=result.get('telegram_username'),
        twitter=result.get('twitter'),
        public_channels=json.dumps(result.get('public_channels', [])),
        location=result.get('location'),
        country=result.get('country'),
        search_type=search_record_type
    )
    db.add(search_record)
    db.commit()
    
    # Получить обновлённый баланс
    new_balance = await check_balance(user_id)
    
    # Формирование ответа
    response_text = f"🔍 *Результаты поиска:*\n\n"
    
    if result.get('username'):
        response_text += f"👤 *Юзернейм:* @{result['username']}\n"
    if result.get('phone'):
        response_text += f"📱 *Телефон:* {result['phone']}\n"
    if result.get('first_name'):
        response_text += f"*Имя:* {result['first_name']}"
        if result.get('last_name'):
            response_text += f" {result['last_name']}"
        response_text += "\n"
    
    # Соцсети
    if result.get('instagram'):
        response_text += f"📷 *Instagram:* @{result['instagram']}\n"
    if result.get('tiktok'):
        response_text += f"🎵 *TikTok:* @{result['tiktok']}\n"
    if result.get('twitter'):
        response_text += f"𝕏 *Twitter:* @{result['twitter']}\n"
    
    # История юзернеймов
    username_history = result.get('username_history', [])
    if username_history:
        response_text += f"\n📜 *История юзернеймов:*\n"
        for old_username in username_history:
            response_text += f"  • @{old_username}\n"
    
    # История номеров
    phone_history = result.get('phone_history', [])
    if len(phone_history) > 1:
        response_text += f"\n📞 *История номеров:*\n"
        for old_phone in phone_history:
            response_text += f"  • {old_phone}\n"
    
    # Публичные группы
    public_channels = result.get('public_channels', [])
    if public_channels:
        response_text += f"\n👥 *Публичные группы ({len(public_channels)}):*\n"
        for i, channel in enumerate(public_channels[:5], 1):  # Показываем первые 5
            response_text += f"{i}. *{channel.get('name', 'N/A')}*\n"
            if channel.get('members'):
                response_text += f"   Участников: {channel['members']}\n"
            elif channel.get('subscribers'):
                response_text += f"   Подписчиков: {channel['subscribers']}\n"
    
    response_text += f"\n💰 Осталось проверок: {new_balance['free_searches']}"
    
    await update.message.reply_text(response_text, parse_mode='Markdown')
    
    # Предложение вернуться в меню
    await update.message.reply_text(
        "Выберите дальнейшее действие:",
        reply_markup=main_keyboard()
    )
    
    return ConversationHandler.END


async def search_social_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начать поиск в соцсетях"""
    await update.message.reply_text(
        "📊 *Поиск в социальных сетях*\n\n"
        "Выберите платформу:",
        parse_mode='Markdown',
        reply_markup=social_media_keyboard()
    )
    return SOCIAL_PLATFORM


async def search_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Поиск в Instagram"""
    await update.message.reply_text("📷 Введите юзернейм в Instagram:")
    context.user_data['social_platform'] = 'instagram'
    return SEARCH_QUERY


async def search_groups(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начать поиск групп Telegram"""
    await update.message.reply_text(
        "👥 *Поиск групп в Telegram*\n\n"
        "Введите тему или название группы для поиска:"
    )
    return SEARCH_QUERY


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена операции"""
    await update.message.reply_text(
        "❌ Операция отменена",
        reply_markup=main_keyboard()
    )
    return ConversationHandler.END
