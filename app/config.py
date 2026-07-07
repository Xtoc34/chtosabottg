import os
from dotenv import load_dotenv

load_dotenv()

# Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
ADMIN_IDS = list(map(int, os.getenv('ADMIN_IDS', '').split(',')))

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bot_database.db')

# Payment Configuration
PRICE_PER_SEARCH = int(os.getenv('PRICE_PER_SEARCH', '15'))  # 15 звезд за 1 поиск
PRICE_MONTHLY_SUBSCRIPTION = int(os.getenv('PRICE_MONTHLY_SUBSCRIPTION', '1000'))  # 1000 звезд/месяц

# Bot Settings
BOT_NAME = "Active Eye Bot"
BOT_VERSION = "1.0.0"

# Free searches from promo code
FREE_PROMO_SEARCHES = 100

