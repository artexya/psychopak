# 🚀 Руководство по развертыванию Psychopak Bot

## 📋 Предварительные требования

### Системные требования
- **ОС**: Linux (Ubuntu 20.04+), macOS, Windows 10+
- **Python**: 3.9+
- **RAM**: Минимум 2GB, рекомендуется 4GB+
- **Диск**: 10GB+ свободного места
- **Сеть**: Стабильное интернет-соединение

### Необходимые сервисы
1. **Telegram Bot Token** - получите у [@BotFather](https://t.me/BotFather)
2. **Qwen API Key** - зарегистрируйтесь на [DashScope](https://dashscope.aliyuncs.com/)
3. **OpenWeatherMap API Key** - получите на [OpenWeatherMap](https://openweathermap.org/api)
4. **OpenAI API Key** (опционально) - для генерации изображений

## 🔧 Установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd psychopak_bot
```

### 2. Установка зависимостей
```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### 3. Настройка переменных окружения
```bash
# Копирование примера конфигурации
cp .env.example .env

# Редактирование конфигурации
nano .env
```

### 4. Настройка базы данных

#### PostgreSQL (рекомендуется)
```bash
# Установка PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Создание базы данных
sudo -u postgres psql
CREATE DATABASE psychopak_bot;
CREATE USER psychopak_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE psychopak_bot TO psychopak_user;
\q
```

#### SQLite (для разработки)
```bash
# SQLite будет создан автоматически
# Убедитесь, что DATABASE_URL в .env указывает на SQLite
```

## 🚀 Запуск

### Локальный запуск
```bash
# Активация виртуального окружения
source venv/bin/activate

# Запуск бота
python run.py
```

### Запуск с Docker
```bash
# Сборка и запуск
docker-compose up -d

# Просмотр логов
docker-compose logs -f bot
```

### Запуск в продакшене
```bash
# Использование скрипта деплоя
./deploy.sh
```

## 🔧 Конфигурация

### Основные настройки в .env
```env
# Telegram Bot
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321

# База данных
DATABASE_URL=postgresql://user:password@localhost:5432/psychopak_bot

# AI APIs
QWEN_API_KEY=your_qwen_api_key
OPENAI_API_KEY=your_openai_api_key

# Погода
WEATHER_API_KEY=your_weather_api_key

# Настройки бота
RATE_LIMIT_PER_MINUTE=10
AI_MAX_TOKENS=2000
LOG_LEVEL=INFO
```

### Настройка webhook (опционально)
```env
WEBHOOK_URL=https://yourdomain.com
WEBHOOK_PATH=/webhook
```

## 📊 Мониторинг

### Логи
```bash
# Просмотр логов
tail -f psychopak_bot.log

# Логи Docker
docker-compose logs -f bot
```

### Метрики
- Количество пользователей
- Количество диалогов
- Время отклика
- Использование AI API

### Админ-команды
- `/admin` - панель администратора
- `/stats` - статистика бота
- `/users` - информация о пользователях
- `/broadcast` - рассылка сообщений

## 🔒 Безопасность

### Рекомендации
1. **Используйте HTTPS** для webhook
2. **Ограничьте доступ** к админ-командам
3. **Регулярно обновляйте** зависимости
4. **Мониторьте логи** на предмет подозрительной активности
5. **Используйте сильные пароли** для базы данных

### Настройка файрвола
```bash
# Разрешение только необходимых портов
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw enable
```

## 🐛 Устранение неполадок

### Частые проблемы

#### 1. Ошибка подключения к базе данных
```bash
# Проверка статуса PostgreSQL
sudo systemctl status postgresql

# Проверка подключения
psql -h localhost -U psychopak_user -d psychopak_bot
```

#### 2. Ошибки API
```bash
# Проверка API ключей
curl -H "Authorization: Bearer YOUR_API_KEY" https://api.example.com/test
```

#### 3. Проблемы с Docker
```bash
# Очистка Docker
docker system prune -a

# Пересборка образов
docker-compose build --no-cache
```

### Логи и отладка
```bash
# Включение отладочного режима
export LOG_LEVEL=DEBUG

# Запуск с подробными логами
python run.py --debug
```

## 📈 Масштабирование

### Горизонтальное масштабирование
1. **Load Balancer** для распределения нагрузки
2. **Несколько экземпляров** бота
3. **Shared Redis** для кэширования
4. **Database replication** для высокой доступности

### Вертикальное масштабирование
1. **Увеличение RAM** для кэширования
2. **SSD диски** для быстрого доступа к БД
3. **Более мощный CPU** для AI обработки

## 🔄 Обновления

### Обновление кода
```bash
# Получение обновлений
git pull origin main

# Обновление зависимостей
pip install -r requirements.txt

# Перезапуск бота
docker-compose restart bot
```

### Миграции базы данных
```bash
# Применение миграций
alembic upgrade head
```

## 📞 Поддержка

### Контакты
- **GitHub Issues**: [Создать issue](https://github.com/your-repo/issues)
- **Email**: support@psychopak-bot.com
- **Telegram**: [@psychopak_support](https://t.me/psychopak_support)

### Полезные ссылки
- [Документация aiogram](https://docs.aiogram.dev/)
- [Документация Qwen API](https://help.aliyun.com/zh/dashscope/)
- [OpenWeatherMap API](https://openweathermap.org/api)

---

**Удачного развертывания! 🚀**