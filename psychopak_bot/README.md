# 🧠 psychopak_bot

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![aiogram](https://img.shields.io/badge/aiogram-3.4.1-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

**psychopak_bot** — это интеллектуальный Telegram-бот психологической поддержки, работающий на базе искусственного интеллекта Qwen AI и проверенных информационных источников.

---

## 🌟 Возможности

### Основной функционал:
- 🤖 **AI-консультант** на базе Qwen — персонализированные психологические советы
- 🎨 **Генерация изображений** — визуализация мотивационных идей
- 📍 **Геолокация** — советы с учётом вашего региона и погоды
- 📚 **Информационные источники** — интеграция с Википедией и психологическими сайтами
- 💾 **История запросов** — сохранение и анализ ваших диалогов
- ⚙️ **Персонализация** — настройка тона ответов (серьёзный/дружелюбный/юмористический)

### Дополнительные фичи:
- 🔔 Ежедневные мотивационные уведомления
- 📊 Тесты на уровень стресса и настроения
- 👨‍💼 Админ-панель для управления контентом
- 🔐 Полная конфиденциальность данных

---

## 📦 Установка

### Требования:
- Python 3.10 или выше
- PostgreSQL 15+ (или SQLite для разработки)
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))
- Qwen AI API Key (регистрация на [DashScope](https://dashscope.aliyun.com/))

### Шаг 1: Клонирование репозитория

```bash
git clone https://github.com/yourusername/psychopak_bot.git
cd psychopak_bot
```

### Шаг 2: Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### Шаг 3: Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 4: Настройка переменных окружения

```bash
cp .env.example .env
nano .env  # Отредактируйте файл, добавив свои токены и ключи
```

**Обязательные переменные:**
- `BOT_TOKEN` — токен вашего Telegram-бота
- `QWEN_API_KEY` — ключ API Qwen
- `DATABASE_URL` — строка подключения к базе данных
- `ADMIN_IDS` — ваш Telegram ID для доступа к админке

### Шаг 5: Инициализация базы данных

#### Для PostgreSQL:

```bash
# Создайте базу данных
sudo -u postgres psql
CREATE DATABASE psychopak_db;
CREATE USER psychopak_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE psychopak_db TO psychopak_user;
\q

# Примените миграции
alembic upgrade head
```

#### Для SQLite (разработка):

```bash
# В .env установите:
# DATABASE_URL=sqlite+aiosqlite:///./psychopak.db

# Примените миграции
alembic upgrade head
```

### Шаг 6: Запуск бота

```bash
python main.py
```

---

## 🚀 Быстрый старт (Docker) — Скоро!

```bash
docker-compose up -d
```

---

## 📚 Использование

### Основные команды:

| Команда | Описание |
|---------|----------|
| `/start` | Начать работу с ботом |
| `/help` | Справка по всем командам |
| `/settings` | Настройки (тон ответов, уведомления) |
| `/history` | Просмотр истории запросов |
| `/clear_history` | Удалить всю историю |
| `/mood_test` | Пройти тест на настроение |
| `/motivation` | Получить мотивационную цитату |
| `/advice` | Психологический совет дня |
| `/location` | Установить геолокацию |

### Для администраторов:

| Команда | Описание |
|---------|----------|
| `/admin` | Открыть админ-панель |
| `/stats` | Статистика использования |
| `/add_news` | Добавить новость/статью |
| `/broadcast` | Рассылка сообщений всем пользователям |

---

## 🛠️ Структура проекта

```
psychopak_bot/
├── main.py                    # Точка входа приложения
├── config.py                  # Конфигурация
├── requirements.txt           # Зависимости
├── .env.example               # Пример переменных окружения
├── README.md                  # Документация
├── TECHNICAL_SPECIFICATION.md # Техническое задание
├── IMPLEMENTATION_PLAN.md     # План реализации
│
├── database/                  # База данных
│   ├── db.py                  # Подключение к БД
│   ├── models.py              # ORM модели
│   └── migrations/            # Alembic миграции
│
├── handlers/                  # Обработчики команд
│   ├── start.py               # Команда /start
│   ├── help.py                # Команда /help
│   ├── message_handler.py     # Обработка текстовых сообщений
│   ├── location_handler.py    # Обработка геолокации
│   ├── settings.py            # Настройки пользователя
│   └── admin.py               # Админ-команды
│
├── ai/                        # AI интеграция
│   ├── qwen_api.py            # Qwen AI API
│   └── image_generator.py     # Генерация изображений
│
├── parsers/                   # Парсеры внешних источников
│   ├── wikipedia_parser.py    # Википедия
│   └── b17_parser.py          # b17.ru
│
├── utils/                     # Утилиты
│   ├── logger.py              # Логирование
│   ├── validators.py          # Валидация данных
│   └── keyboards.py           # Клавиатуры Telegram
│
├── admin_panel/               # Админ-панель
│   ├── web_admin.py           # FastAPI приложение
│   └── templates/             # HTML шаблоны
│
└── tests/                     # Тесты
    ├── test_handlers.py
    └── test_ai.py
```

---

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest

# С покрытием кода
pytest --cov=.

# Конкретный тест
pytest tests/test_ai.py -v
```

---

## 🎨 Дизайн и цветовая палитра

Бот использует современную неоновую палитру:

- **Неоново-синий:** `#00F5FF` — основные акценты
- **Ультра-оранжевый:** `#FF6F00` — кнопки действий
- **Ультра-фиолетовый:** `#9D00FF` — специальные элементы

---

## 📊 Roadmap

### ✅ MVP (v0.1) — Базовый функционал
- [x] Базовая структура бота
- [x] Интеграция с Qwen AI
- [x] Сохранение истории
- [x] Основные команды
- [x] Документация

### 🔄 v1.0 — Расширенные возможности
- [ ] Генерация изображений
- [ ] Геолокация и персонализация
- [ ] Парсинг внешних источников
- [ ] Админ-панель
- [ ] Уведомления по расписанию

### 🚀 v2.0 — Продвинутые фичи
- [ ] Тесты на настроение/стресс
- [ ] Веб-версия бота
- [ ] Мультиязычная поддержка
- [ ] Интеграция с календарём
- [ ] Расширенная аналитика

---

## 🤝 Вклад в проект

Мы приветствуем вклад сообщества! Вот как вы можете помочь:

1. **Fork** репозиторий
2. Создайте **feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit** изменения (`git commit -m 'Add amazing feature'`)
4. **Push** в branch (`git push origin feature/amazing-feature`)
5. Откройте **Pull Request**

---

## 📝 Лицензия

Этот проект лицензирован под MIT License — подробности в файле [LICENSE](LICENSE).

---

## 🔐 Безопасность и конфиденциальность

- ✅ Все токены и ключи хранятся в `.env` файле (не коммитится в Git)
- ✅ Данные пользователей шифруются
- ✅ Геолокация запрашивается только с согласия пользователя
- ✅ Возможность полного удаления истории
- ✅ GDPR-совместимость

---

## 📞 Поддержка

Если у вас возникли вопросы или проблемы:

- 📧 **Email:** support@psychopak.bot
- 💬 **Telegram:** [@psychopak_support](https://t.me/psychopak_support)
- 🐛 **Issues:** [GitHub Issues](https://github.com/yourusername/psychopak_bot/issues)

---

## 📌 Полезные ссылки

- [Документация aiogram](https://docs.aiogram.dev/)
- [Qwen AI Documentation](https://dashscope.aliyun.com/docs)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

## 🙏 Благодарности

- **aiogram** — отличный асинхронный фреймворк для Telegram ботов
- **Qwen AI** — мощная языковая модель для генерации текста
- **PostgreSQL** — надёжная СУБД
- Сообщество Open Source за вдохновение и поддержку

---

<div align="center">

**Сделано с ❤️ и ☕**

[⭐ Star на GitHub](https://github.com/yourusername/psychopak_bot) • [🐛 Сообщить о баге](https://github.com/yourusername/psychopak_bot/issues) • [💡 Предложить идею](https://github.com/yourusername/psychopak_bot/discussions)

</div>
