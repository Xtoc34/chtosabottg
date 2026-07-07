"""Обработчики для работы с контактами"""
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from app.utils.keyboards import contacts_keyboard, main_keyboard
from app.database.database import get_db
from app.database.models import Contact
import json

# Состояния конверсации
ADD_CONTACT, CONTACT_NAME, CONTACT_PHONE, CONTACT_EMAIL, CONTACT_SOCIAL = range(5)


async def contacts_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Меню управления контактами"""
    await update.message.reply_text(
        "💾 *Управление контактами*\n\n"
        "Что вы хотите сделать?",
        parse_mode='Markdown',
        reply_markup=contacts_keyboard()
    )


async def add_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало добавления контакта"""
    await update.message.reply_text(
        "➕ *Добавление нового контакта*\n\n"
        "Введите имя контакта:"
    )
    return CONTACT_NAME


async def save_contact_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение имени контакта"""
    context.user_data['contact_name'] = update.message.text
    await update.message.reply_text(
        "Введите номер телефона (опционально):\n"
        "(нажмите /skip для пропуска)"
    )
    return CONTACT_PHONE


async def save_contact_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение номера телефона"""
    phone = update.message.text
    if phone != '/skip':
        context.user_data['contact_phone'] = phone
    
    await update.message.reply_text(
        "Введите email (опционально):\n"
        "(нажмите /skip для пропуска)"
    )
    return CONTACT_EMAIL


async def save_contact_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение email"""
    email = update.message.text
    if email != '/skip':
        context.user_data['contact_email'] = email
    
    await update.message.reply_text(
        "Введите ссылки на соцсети (опционально):\n"
        "Формат: Instagram: @username, TikTok: @username\n"
        "(нажмите /skip для пропуска)"
    )
    return CONTACT_SOCIAL


async def save_contact_social(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение соцсетей и завершение добавления"""
    social = update.message.text
    
    # Сохранение в БД
    db = get_db()
    contact = Contact(
        user_id=update.effective_user.id,
        name=context.user_data.get('contact_name'),
        phone=context.user_data.get('contact_phone'),
        email=context.user_data.get('contact_email'),
        social_links=social if social != '/skip' else None
    )
    db.add(contact)
    db.commit()
    
    response_text = (
        f"✅ *Контакт добавлен!*\n\n"
        f"*Имя:* {contact.name}\n"
    )
    if contact.phone:
        response_text += f"*Телефон:* {contact.phone}\n"
    if contact.email:
        response_text += f"*Email:* {contact.email}\n"
    
    await update.message.reply_text(
        response_text,
        parse_mode='Markdown',
        reply_markup=main_keyboard()
    )
    
    return ConversationHandler.END


async def list_contacts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Список сохранённых контактов"""
    db = get_db()
    contacts = db.query(Contact).filter(
        Contact.user_id == update.effective_user.id
    ).all()
    
    if not contacts:
        await update.message.reply_text(
            "📋 У вас пока нет сохранённых контактов.\n"
            "Добавьте первый контакт командой ➕ *Добавить контакт*",
            parse_mode='Markdown'
        )
        return
    
    response_text = "📋 *Ваши контакты:*\n\n"
    for i, contact in enumerate(contacts, 1):
        response_text += f"{i}. *{contact.name}*"
        if contact.phone:
            response_text += f" | 📱 {contact.phone}"
        response_text += "\n"
    
    await update.message.reply_text(response_text, parse_mode='Markdown')


async def cancel_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена добавления контакта"""
    await update.message.reply_text(
        "❌ Добавление контакта отменено",
        reply_markup=main_keyboard()
    )
    return ConversationHandler.END
