from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """Модель пользователя бота"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, unique=True, index=True)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    
    # Финансовая система
    free_searches = Column(Integer, default=0)  # Бесплатные проверки
    has_premium = Column(Boolean, default=False)  # Подписка
    premium_until = Column(DateTime, nullable=True)  # До какого числа премиум
    total_searches = Column(Integer, default=0)  # Всего выполнено поисков
    
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<User {self.username or self.user_id}>"


class SearchResult(Base):
    """Модель результата поиска"""
    __tablename__ = 'search_results'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, index=True)
    query = Column(String(255))  # Юзернейм или номер телефона
    
    # Найденная информация
    username = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    
    # История
    username_history = Column(Text)  # JSON со списком старых юзернеймов
    phone_history = Column(Text, nullable=True)  # JSON со списком номеров
    
    # Социальные сети
    instagram = Column(String(255), nullable=True)
    tiktok = Column(String(255), nullable=True)
    telegram_username = Column(String(255), nullable=True)
    twitter = Column(String(255), nullable=True)
    
    # Публичные группы/каналы где пользователь
    public_channels = Column(Text)  # JSON список публичных групп
    
    # Геолокация (если доступна)
    location = Column(String(255), nullable=True)
    country = Column(String(100), nullable=True)
    
    search_type = Column(String(50))  # 'username', 'phone', 'person'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SearchResult {self.username or self.phone}>"


class Contact(Base):
    """Модель контакта"""
    __tablename__ = 'contacts'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, index=True)
    name = Column(String(255))
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)
    social_links = Column(Text)  # JSON с ссылками на соцсети
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Contact {self.name}>"


class TelegramGroup(Base):
    """Модель группы Telegram"""
    __tablename__ = 'telegram_groups'
    
    id = Column(Integer, primary_key=True)
    group_id = Column(BigInteger, unique=True, index=True)
    group_name = Column(String(255))
    members_count = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    is_subscribed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<TelegramGroup {self.group_name}>"


class PromoCode(Base):
    """Модель промокода"""
    __tablename__ = 'promo_codes'
    
    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, index=True)
    searches_count = Column(Integer, default=100)  # Количество проверок
    usage_count = Column(Integer, default=0)  # Сколько раз использовано
    max_usage = Column(Integer, nullable=True)  # Максимум использований (None = неограниченно)
    created_by = Column(BigInteger)  # Кто создал (админ)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)  # Когда истекает промокод
    
    def __repr__(self):
        return f"<PromoCode {self.code}>"


class PromoCodeUsage(Base):
    """Модель использования промокода"""
    __tablename__ = 'promo_code_usage'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, index=True)
    promo_code_id = Column(Integer)
    code = Column(String(50))
    searches_received = Column(Integer)
    used_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<PromoCodeUsage {self.user_id}: {self.code}>"


class Subscription(Base):
    """Модель подписки"""
    __tablename__ = 'subscriptions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, unique=True, index=True)
    is_active = Column(Boolean, default=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    auto_renew = Column(Boolean, default=True)
    plan_type = Column(String(50), default='monthly')  # 'monthly', 'yearly'
    
    def __repr__(self):
        return f"<Subscription {self.user_id}>"


class Payment(Base):
    """Модель платежа"""
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, index=True)
    amount_stars = Column(Integer)  # Сумма в звёздах
    payment_type = Column(String(50))  # 'search' (один поиск) или 'subscription'
    status = Column(String(50), default='pending')  # 'pending', 'completed', 'cancelled'
    telegram_payment_id = Column(String(255), nullable=True)  # ID платежа от Telegram
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Payment {self.user_id}: {self.amount_stars} stars>"

