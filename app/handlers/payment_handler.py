"""Обработчики платежей и промокодов"""
from telegram import Update, LabeledPrice
from telegram.ext import ContextTypes, ConversationHandler
from app.database.database import get_db
from app.database.models import User, PromoCode, PromoCodeUsage, Subscription, Payment
from app.utils.keyboards import main_keyboard
from app.config import PRICE_PER_SEARCH, PRICE_MONTHLY_SUBSCRIPTION
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

PROMO_INPUT = 0


async def check_balance(user_id: int) -> dict:
    """Проверить баланс пользователя"""
    db = get_db()
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        return {'free_searches': 0, 'has_premium': False, 'premium_until': None}
    
    # Проверить, не истекла ли подписка
    if user.has_premium and user.premium_until:
        if user.premium_until < datetime.utcnow():
            user.has_premium = False
            user.premium_until = None
            db.commit()
    
    return {
        'free_searches': user.free_searches,
        'has_premium': user.has_premium,
        'premium_until': user.premium_until,
        'total_searches': user.total_searches
    }


async def deduct_search(user_id: int) -> bool:
    """Списать один поиск. Возвращает True если успешно"""
    db = get_db()
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        return False
    
    # Если есть премиум - просто списываем поиск
    if user.has_premium:
        user.total_searches += 1
        db.commit()
        return True
    
    # Если есть бесплатные проверки - списываем одну
    if user.free_searches > 0:
        user.free_searches -= 1
        user.total_searches += 1
        db.commit()
        return True
    
    return False


async def add_promo_code(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик для добавления промокода"""
    await update.message.reply_text(
        "🎟️ *Активировать промокод*\n\n"
        "Введите код промокода:\n"
        "(нажмите /cancel для отмены)"
    )
    return PROMO_INPUT


async def apply_promo_code(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Применить промокод"""
    code = update.message.text.strip().upper()
    user_id = update.effective_user.id
    
    db = get_db()
    
    # Проверить существует ли промокод
    promo = db.query(PromoCode).filter(PromoCode.code == code).first()
    
    if not promo:
        await update.message.reply_text(
            "❌ *Промокод не найден!*\n\n"
            "Проверьте правильность кода.",
            parse_mode='Markdown'
        )
        return PROMO_INPUT
    
    # Проверить активность
    if not promo.is_active:
        await update.message.reply_text(
            "❌ *Промокод неактивен*",
            parse_mode='Markdown'
        )
        return PROMO_INPUT
    
    # Проверить срок действия
    if promo.expires_at and promo.expires_at < datetime.utcnow():
        await update.message.reply_text(
            "⏰ *Промокод истёк*",
            parse_mode='Markdown'
        )
        return PROMO_INPUT
    
    # Проверить лимит использований
    if promo.max_usage and promo.usage_count >= promo.max_usage:
        await update.message.reply_text(
            "📛 *Промокод исчерпан*\n"
            "Осталось активаций: 0",
            parse_mode='Markdown'
        )
        return PROMO_INPUT
    
    # Проверить, не использовал ли уже этот пользователь этот код
    existing_usage = db.query(PromoCodeUsage).filter(
        PromoCodeUsage.user_id == user_id,
        PromoCodeUsage.code == code
    ).first()
    
    if existing_usage:
        await update.message.reply_text(
            "⚠️ *Вы уже использовали этот промокод!*",
            parse_mode='Markdown'
        )
        return PROMO_INPUT
    
    # Получить или создать пользователя
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        return PROMO_INPUT
    
    # Применить промокод
    user.free_searches += promo.searches_count
    promo.usage_count += 1
    
    # Записать использование
    usage = PromoCodeUsage(
        user_id=user_id,
        promo_code_id=promo.id,
        code=code,
        searches_received=promo.searches_count
    )
    
    db.add(usage)
    db.commit()
    
    await update.message.reply_text(
        f"✅ *Промокод активирован!*\n\n"
        f"🎁 Вы получили: **{promo.searches_count} бесплатных проверок**\n"
        f"📊 Ваш баланс: {user.free_searches} проверок",
        parse_mode='Markdown',
        reply_markup=main_keyboard()
    )
    
    return ConversationHandler.END


async def show_balance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать баланс пользователя"""
    balance = await check_balance(update.effective_user.id)
    
    balance_text = "💰 *Ваш баланс:*\n\n"
    
    if balance['has_premium']:
        balance_text += (
            f"⭐ *Премиум подписка активна!*\n"
            f"Действительна до: {balance['premium_until'].strftime('%d.%m.%Y')}\n"
            f"Поиски: *НЕОГРАНИЧЕННО*\n"
        )
    else:
        balance_text += (
            f"🎟️ Бесплатные проверки: **{balance['free_searches']}**\n"
        )
    
    balance_text += (
        f"\n📊 Всего выполнено поисков: {balance['total_searches']}\n\n"
        f"*💵 Цены:*\n"
        f"• Один поиск: {PRICE_PER_SEARCH} звезд ⭐\n"
        f"• Подписка на месяц: {PRICE_MONTHLY_SUBSCRIPTION} звезд ⭐"
    )
    
    await update.message.reply_text(balance_text, parse_mode='Markdown')


async def buy_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Купить подписку через Telegram Stars"""
    title = "Премиум подписка Active Eye"
    description = f"Неограниченные поиски на месяц"
    payload = f"subscription_monthly"
    currency = "XTR"  # Telegram Stars
    price = PRICE_MONTHLY_SUBSCRIPTION
    
    prices = [LabeledPrice("Премиум на месяц", price * 100)]  # в центах
    
    await update.message.reply_invoice(
        title=title,
        description=description,
        payload=payload,
        provider_token="",  # Не нужен для Stars
        currency=currency,
        prices=prices,
        allow_user_chats=True,
        allow_bot_chats=False
    )


async def buy_single_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Купить один поиск через Telegram Stars"""
    title = "Один поиск в Active Eye"
    description = "Выполнить один поиск информации"
    payload = "search_single"
    currency = "XTR"
    price = PRICE_PER_SEARCH
    
    prices = [LabeledPrice("Один поиск", price * 100)]
    
    await update.message.reply_invoice(
        title=title,
        description=description,
        payload=payload,
        provider_token="",
        currency=currency,
        prices=prices,
        allow_user_chats=True,
        allow_bot_chats=False
    )


async def pre_checkout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик перед платежом"""
    query = update.pre_checkout_query
    
    # Всегда ответить что платёж ок
    await query.answer(ok=True)


async def successful_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик успешного платежа"""
    payment = update.message.successful_payment
    user_id = update.effective_user.id
    
    db = get_db()
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        return
    
    # Определить тип платежа
    if payment.invoice_payload == "subscription_monthly":
        # Подписка на месяц
        user.has_premium = True
        user.premium_until = datetime.utcnow() + timedelta(days=30)
        message = (
            f"✅ *Спасибо за покупку!*\n\n"
            f"⭐ Вы купили: Премиум на месяц\n"
            f"Действительна до: {user.premium_until.strftime('%d.%m.%Y %H:%M')}\n"
            f"Поиски: НЕОГРАНИЧЕННО"
        )
    elif payment.invoice_payload == "search_single":
        # Один поиск
        user.free_searches += 1
        message = (
            f"✅ *Спасибо за покупку!*\n\n"
            f"🎟️ Вы купили: 1 поиск\n"
            f"Ваш баланс: {user.free_searches} бесплатных проверок"
        )
    else:
        message = "✅ Платёж успешен!"
    
    # Записать платёж в БД
    payment_record = Payment(
        user_id=user_id,
        amount_stars=payment.total_amount // 100,
        payment_type=payment.invoice_payload,
        status='completed',
        telegram_payment_id=payment.telegram_payment_charge_id,
        description=f"Платёж: {payment.invoice_payload}",
        completed_at=datetime.utcnow()
    )
    
    db.add(payment_record)
    db.commit()
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def cancel_promo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена ввода промокода"""
    await update.message.reply_text(
        "❌ Ввод промокода отменён",
        reply_markup=main_keyboard()
    )
    return ConversationHandler.END
