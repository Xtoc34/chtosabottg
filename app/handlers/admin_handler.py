"""Админ команды для управления ботом и промокодами"""
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from app.database.database import get_db
from app.database.models import PromoCode, User
from app.config import ADMIN_IDS, FREE_PROMO_SEARCHES
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

CREATE_PROMO_CODE, PROMO_SEARCHES, PROMO_USAGE_LIMIT = range(3)


async def check_admin(user_id: int) -> bool:
    """Проверить, админ ли пользователь"""
    return user_id in ADMIN_IDS


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Админ панель"""
    if not await check_admin(update.effective_user.id):
        await update.message.reply_text("❌ Доступ запрещён")
        return
    
    admin_text = (
        "🔐 *Админ Панель*\n\n"
        "Команды:\n"
        "/create_promo - Создать промокод\n"
        "/promo_stats - Статистика промокодов\n"
        "/user_stats - Статистика пользователей\n"
        "/deactivate_promo - Отключить промокод\n"
    )
    
    await update.message.reply_text(admin_text, parse_mode='Markdown')


async def create_promo_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало создания промокода"""
    if not await check_admin(update.effective_user.id):
        await update.message.reply_text("❌ Доступ запрещён")
        return ConversationHandler.END
    
    await update.message.reply_text(
        "🎟️ *Создание промокода*\n\n"
        "Введите код промокода:\n"
        "(Например: FREESEARCH100, SUMMER2024)\n"
        "(нажмите /cancel для отмены)"
    )
    return CREATE_PROMO_CODE


async def save_promo_code_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение названия промокода"""
    code = update.message.text.strip().upper()
    
    # Проверить уникальность
    db = get_db()
    existing = db.query(PromoCode).filter(PromoCode.code == code).first()
    if existing:
        await update.message.reply_text("❌ Этот промокод уже существует!")
        return CREATE_PROMO_CODE
    
    context.user_data['promo_code'] = code
    
    await update.message.reply_text(
        f"✅ Код: {code}\n\n"
        f"Сколько бесплатных проверок дать?\n"
        f"(введите число, например: 100)"
    )
    return PROMO_SEARCHES


async def save_promo_searches(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение количества проверок"""
    try:
        searches = int(update.message.text)
        if searches <= 0:
            await update.message.reply_text("❌ Введите положительное число")
            return PROMO_SEARCHES
    except ValueError:
        await update.message.reply_text("❌ Введите число")
        return PROMO_SEARCHES
    
    context.user_data['searches'] = searches
    
    await update.message.reply_text(
        f"Сколько раз максимально можно использовать?\n"
        f"(введите число, или 0 для неограниченного использования)"
    )
    return PROMO_USAGE_LIMIT


async def save_promo_usage_limit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение лимита использований"""
    try:
        max_usage = int(update.message.text)
        if max_usage < 0:
            await update.message.reply_text("❌ Введите положительное число или 0")
            return PROMO_USAGE_LIMIT
    except ValueError:
        await update.message.reply_text("❌ Введите число")
        return PROMO_USAGE_LIMIT
    
    # Создание промокода
    db = get_db()
    new_promo = PromoCode(
        code=context.user_data['promo_code'],
        searches_count=context.user_data['searches'],
        max_usage=max_usage if max_usage > 0 else None,
        created_by=update.effective_user.id,
        is_active=True,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    db.add(new_promo)
    db.commit()
    
    response = (
        f"✅ *Промокод создан!*\n\n"
        f"*Код:* {new_promo.code}\n"
        f"*Проверок:* {new_promo.searches_count}\n"
        f"*Макс использований:* {'Неограниченно' if new_promo.max_usage is None else new_promo.max_usage}\n"
        f"*Действителен до:* {new_promo.expires_at.strftime('%d.%m.%Y')}\n"
    )
    
    await update.message.reply_text(response, parse_mode='Markdown')
    return ConversationHandler.END


async def promo_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Статистика промокодов"""
    if not await check_admin(update.effective_user.id):
        await update.message.reply_text("❌ Доступ запрещён")
        return
    
    db = get_db()
    promos = db.query(PromoCode).all()
    
    if not promos:
        await update.message.reply_text("📊 Нет промокодов")
        return
    
    stats_text = "📊 *Статистика промокодов:*\n\n"
    
    for promo in promos:
        status = "✅" if promo.is_active else "❌"
        remaining = ""
        if promo.max_usage:
            remaining = f" ({promo.usage_count}/{promo.max_usage})"
        
        stats_text += (
            f"{status} *{promo.code}*{remaining}\n"
            f"  Проверок: {promo.searches_count}\n"
            f"  Использовано: {promo.usage_count}\n"
            f"  Истекает: {promo.expires_at.strftime('%d.%m.%Y') if promo.expires_at else 'Никогда'}\n\n"
        )
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')


async def user_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Статистика пользователей"""
    if not await check_admin(update.effective_user.id):
        await update.message.reply_text("❌ Доступ запрещён")
        return
    
    db = get_db()
    users = db.query(User).all()
    
    total_searches = sum(u.total_searches for u in users)
    premium_users = sum(1 for u in users if u.has_premium)
    
    stats_text = (
        f"📈 *Статистика пользователей:*\n\n"
        f"👥 Всего пользователей: {len(users)}\n"
        f"⭐ Премиум пользователей: {premium_users}\n"
        f"🔍 Всего поисков: {total_searches}\n"
    )
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')


async def cancel_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена операции админа"""
    await update.message.reply_text("❌ Операция отменена")
    return ConversationHandler.END
