# ⚡ Быстрый старт Psychopak Bot

## 🎯 За 5 минут до работающего бота

### 1. Получение токенов (2 минуты)

#### Telegram Bot Token
1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Введите имя бота: `Psychopak Bot`
4. Введите username: `psychopak_bot`
5. Скопируйте полученный токен

#### Qwen API Key
1. Перейдите на [DashScope](https://dashscope.aliyuncs.com/)
2. Зарегистрируйтесь или войдите
3. Создайте новый API ключ
4. Скопируйте ключ

#### Weather API Key
1. Перейдите на [OpenWeatherMap](https://openweathermap.org/api)
2. Зарегистрируйтесь
3. Получите бесплатный API ключ
4. Скопируйте ключ

### 2. Настройка проекта (1 минута)

```bash
# Клонирование проекта
git clone <repository-url>
cd psychopak_bot

# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Конфигурация (1 минута)

```bash
# Создание файла конфигурации
cp .env.example .env

# Редактирование конфигурации
nano .env  # или любой другой редактор
```

**Минимальная конфигурация .env:**
```env
BOT_TOKEN=your_telegram_bot_token_here
QWEN_API_KEY=your_qwen_api_key_here
WEATHER_API_KEY=your_weather_api_key_here
DATABASE_URL_SQLITE=sqlite:///./psychopak_bot.db
ADMIN_IDS=your_telegram_id_here
```

### 4. Запуск (1 минута)

```bash
# Запуск бота
python run.py
```

**Готово! 🎉** Ваш бот работает!

## 🧪 Тестирование

### Проверка работы бота
1. Откройте Telegram
2. Найдите вашего бота по username
3. Отправьте `/start`
4. Напишите любое сообщение
5. Получите психологический совет!

### Тестовые команды
- `/start` - приветствие
- `/help` - справка
- `/location` - запрос геолокации
- Отправьте геолокацию для персонализированных советов

## 🔧 Базовая настройка

### Добавление администраторов
```env
ADMIN_IDS=123456789,987654321,555666777
```

### Настройка лимитов
```env
RATE_LIMIT_PER_MINUTE=10
AI_MAX_TOKENS=2000
```

### Включение генерации изображений
```env
OPENAI_API_KEY=your_openai_api_key_here
```

## 🚀 Деплой в продакшн

### С Docker (рекомендуется)
```bash
# Запуск с Docker Compose
docker-compose up -d

# Проверка статуса
docker-compose ps
```

### На VPS
```bash
# Установка зависимостей
sudo apt update
sudo apt install python3 python3-pip postgresql

# Настройка базы данных
sudo -u postgres createdb psychopak_bot
sudo -u postgres createuser psychopak_user

# Запуск бота
python run.py
```

## 📊 Мониторинг

### Просмотр логов
```bash
tail -f psychopak_bot.log
```

### Админ-команды в боте
- `/admin` - панель администратора
- `/stats` - статистика
- `/users` - пользователи
- `/broadcast` - рассылка

## 🆘 Решение проблем

### Бот не отвечает
1. Проверьте токен в .env
2. Убедитесь, что бот запущен
3. Проверьте логи на ошибки

### Ошибки API
1. Проверьте API ключи
2. Убедитесь в наличии интернета
3. Проверьте лимиты API

### Проблемы с базой данных
1. Проверьте DATABASE_URL
2. Убедитесь, что база доступна
3. Проверьте права доступа

## 🎉 Готово!

Ваш психологический бот готов к работе! 

**Следующие шаги:**
1. Настройте webhook для продакшна
2. Добавьте мониторинг
3. Настройте резервное копирование
4. Пригласите пользователей!

**Удачи! 🚀**