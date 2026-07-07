# 📚 Инструкция по развертыванию на Render.com (БЕСПЛАТНО)

## ✅ Что будет в результате:
- Ваш бот работает 24/7 в облаке
- Бесплатный хостинг (для маленьких ботов)
- Автоматическое перезапускание при ошибках
- PostgreSQL база данных (бесплатно)

## 🚀 Пошаговая инструкция:

### 1. Создать аккаунт на Render
- Перейти на https://render.com
- Нажать "Sign Up"
- Выбрать "Sign up with GitHub" (проще всего)
- Авторизоваться через GitHub

### 2. Подготовить GitHub репозиторий
```bash
git init
git add .
git commit -m "Initial bot setup"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/chtosabot.git
git push -u origin main
```

### 3. Создать Web Service на Render
1. Войти в https://dashboard.render.com
2. Нажать "New+" → "Web Service"
3. Выбрать "Deploy an existing repository"
4. Выбрать ваш репозиторий `chtosabot`
5. Заполнить поля:

**Name:** active-eye-bot

**Environment:** Python 3

**Build Command:**
```bash
pip install -r requirements.txt
```

**Start Command:**
```bash
python main.py
```

### 4. Добавить переменные окружения (Environment)
Нажать "Advanced" и добавить:

```
TELEGRAM_BOT_TOKEN = your_bot_token_here
ADMIN_IDS = 123456789,987654321
DATABASE_URL = sqlite:///bot_database.db
PRICE_PER_SEARCH = 15
PRICE_MONTHLY_SUBSCRIPTION = 1000
```

### 5. Выбрать план
- Выбрать **Free** план (достаточно для бота)
- Нажать "Create Web Service"

### 6. Ждём развертывания
- Render будет собирать и запускать ваш бот
- Процесс займёт 2-5 минут
- Когда статус будет "Live" - всё работает! ✅

---

## 🔧 Альтернативы:

### Railway.app ($7/месяц, хорошее качество)
1. Перейти https://railway.app
2. "Create New Project" → "Deploy from GitHub"
3. Выбрать репозиторий
4. Добавить переменные окружения
5. Готово!

### PythonAnywhere (для Python специалистов)
1. https://www.pythonanywhere.com
2. "Upload a project"
3. Загрузить папку chtosabot
4. Создать WSGI приложение или консольное приложение
5. Запустить

---

## 🗄️ Если нужна нормальная БД вместо SQLite:

### Использовать PostgreSQL на Render (БЕСПЛАТНО):

1. На https://dashboard.render.com нажать "New+" → "PostgreSQL"
2. Скопировать Connection String
3. В Web Service добавить переменную:
```
DATABASE_URL = postgresql://user:password@hostname:5432/dbname
```

4. Обновить requirements.txt:
```bash
pip install psycopg2-binary
```

---

## 📱 Тестирование после развертывания

1. Найти вашего бота в Telegram: @YourBotName
2. Нажать /start
3. Проверить, что кнопки работают
4. Протестировать поиск

---

## 🔐 Безопасность

⚠️ ВАЖНО:
- Никогда не публикуйте TELEGRAM_BOT_TOKEN в GitHub!
- Используйте файл .env.example (без реальных значений)
- Добавьте в .gitignore файл:
```
.env
.env.local
bot_database.db
__pycache__/
*.pyc
```

---

## 🆘 Если что-то не работает:

1. **Проверить логи на Render:**
   - Открыть ваш Web Service
   - Перейти на вкладку "Logs"
   - Посмотреть ошибки

2. **Проверить токен:**
   - Убедитесь, что TELEGRAM_BOT_TOKEN правильный
   - Проверить у @BotFather: /token

3. **Перезапустить сервис:**
   - На странице Web Service нажать "Restart Service"

4. **Удалить и создать заново:**
   - Иногда помогает удалить сервис и создать новый

---

## 💾 Обновление бота на сервере

1. Внести изменения в код локально
2. Закоммитить и запушить в GitHub:
```bash
git add .
git commit -m "Updated bot features"
git push origin main
```

3. Render автоматически перестроит и запустит новую версию! ✨

---

Готово! Теперь ваш бот работает 24/7 в облаке! 🎉
