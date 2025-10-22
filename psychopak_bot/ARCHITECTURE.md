# 🏗️ АРХИТЕКТУРА ПРОЕКТА
## psychopak_bot

---

## 📐 Общая архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                      TELEGRAM USER                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    TELEGRAM BOT API                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      AIOGRAM 3.x                            │
│                     (Bot Framework)                         │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   HANDLERS   │  │   ROUTERS    │  │  MIDDLEWARE  │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                  │
       └─────────────────┼──────────────────┘
                         ▼
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   AI MODULE  │  │   DATABASE   │  │   PARSERS    │
│  (Qwen API)  │  │ (PostgreSQL) │  │  (Wikipedia) │
└──────────────┘  └──────────────┘  └──────────────┘
        │                 │                  │
        └─────────────────┼──────────────────┘
                          ▼
                ┌──────────────────┐
                │  RESPONSE BACK   │
                │   TO USER        │
                └──────────────────┘
```

---

## 🔧 Модульная структура

### 1. **main.py** - Точка входа
- Инициализация бота
- Настройка логирования
- Регистрация обработчиков
- Запуск polling

### 2. **config.py** - Конфигурация
- Загрузка переменных окружения
- Валидация настроек
- Feature flags

### 3. **handlers/** - Обработчики команд

```
handlers/
├── start.py           → /start, /menu
├── help_handler.py    → /help
├── message_handler.py → Текстовые сообщения
├── settings.py        → /settings, callbacks
├── location_handler.py→ Геолокация
└── admin.py          → Админ команды
```

**Принцип работы:**
1. Пользователь отправляет команду/сообщение
2. Роутер направляет в соответствующий handler
3. Handler обрабатывает запрос
4. Формируется ответ с клавиатурой
5. Данные сохраняются в БД (если нужно)

### 4. **database/** - База данных

```
database/
├── db.py      → Подключение, сессии
└── models.py  → ORM модели (User, Conversation, etc.)
```

**Модели:**
- `User` - Пользователи бота
- `Conversation` - История диалогов
- `Preference` - Настройки пользователей
- `AdminContent` - Контент от админов
- `UserStats` - Статистика (опционально)

**Связи:**
```
User (1) ──────── (N) Conversation
  │
  └──── (1:1) ───── Preference
```

### 5. **ai/** - Искусственный интеллект

```
ai/
├── qwen_api.py       → Генерация текста (Qwen)
└── image_generator.py→ Генерация изображений
```

**Workflow генерации ответа:**
```
User Message
    ↓
[Analyze Context]
    ↓
[Build Prompt with Tone]
    ↓
[Send to Qwen API]
    ↓
[Receive Response]
    ↓
[Format & Enhance]
    ↓
[Save to DB]
    ↓
Send to User
```

### 6. **parsers/** - Внешние источники

```
parsers/
├── wikipedia_parser.py → Поиск в Википедии
└── b17_parser.py       → Парсинг b17.ru
```

**Использование:**
- Дополнение AI-ответов проверенной информацией
- Рекомендации статей
- Образовательный контент

### 7. **utils/** - Утилиты

```
utils/
├── logger.py     → Настройка логирования (loguru)
├── keyboards.py  → Клавиатуры Telegram
└── validators.py → Валидация данных (будет добавлено)
```

### 8. **admin_panel/** - Админ-панель

```
admin_panel/
├── web_admin.py  → FastAPI приложение (опционально)
└── templates/    → HTML для веб-интерфейса
```

**Функционал:**
- Статистика использования
- Управление контентом
- Модерация
- Рассылки

---

## 🔄 Жизненный цикл запроса

### Пример: Пользователь задаёт вопрос

```
1. [USER] Отправляет: "Как справиться со стрессом?"
         ↓
2. [TELEGRAM API] Передаёт в бота
         ↓
3. [AIOGRAM] Dispatcher получает Update
         ↓
4. [ROUTER] Определяет: это текстовое сообщение
         ↓
5. [MESSAGE_HANDLER] Обрабатывает сообщение
         ↓
6. [DATABASE] Проверяет/создаёт пользователя
         ↓
7. [DATABASE] Получает настройки (tone, history)
         ↓
8. [AI MODULE] Формирует промпт с контекстом
         ↓
9. [QWEN API] Генерирует ответ
         ↓
10. [PARSERS] (Опционально) Ищет в Википедии
         ↓
11. [DATABASE] Сохраняет диалог
         ↓
12. [MESSAGE_HANDLER] Форматирует ответ
         ↓
13. [AIOGRAM] Отправляет ответ пользователю
         ↓
14. [USER] Получает развёрнутый совет
```

---

## 🗄️ Схема базы данных

```sql
┌─────────────────────────┐
│         users           │
├─────────────────────────┤
│ user_id (PK)            │◄─────┐
│ username                │      │
│ first_name              │      │
│ last_name               │      │
│ location                │      │
│ created_at              │      │
│ last_activity           │      │
│ is_blocked              │      │
└─────────────────────────┘      │
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        ▼
┌─────────────────┐  ┌──────────────────┐  ┌─────────────────────┐
│ conversations   │  │   preferences    │  │    user_stats       │
├─────────────────┤  ├──────────────────┤  ├─────────────────────┤
│ id (PK)         │  │ user_id (PK, FK) │  │ id (PK)             │
│ user_id (FK)    │  │ tone             │  │ user_id (FK)        │
│ message         │  │ notifications    │  │ total_messages      │
│ response        │  │ notification_time│  │ total_sessions      │
│ topic           │  │ language         │  │ avg_response_time   │
│ created_at      │  └──────────────────┘  │ last_test_score     │
└─────────────────┘                        └─────────────────────┘

┌──────────────────────┐
│   admin_content      │
├──────────────────────┤
│ id (PK)              │
│ content_type         │
│ title                │
│ content              │
│ created_by           │
│ created_at           │
│ updated_at           │
│ published            │
│ scheduled_at         │
└──────────────────────┘
```

---

## 🎨 Дизайн-система

### Цветовая палитра

```
NEON_BLUE    = #00F5FF  (основной акцент)
ULTRA_ORANGE = #FF6F00  (действия, кнопки)
ULTRA_VIOLET = #9D00FF  (специальные элементы)
```

### UI Компоненты

1. **Reply Keyboard** - Основное меню
2. **Inline Keyboard** - Настройки, callback actions
3. **Location Request** - Запрос геолокации
4. **Pagination** - Для длинных списков

### Tone Styles

- **Friendly** 😌 - Дружелюбный, тёплый, с эмодзи
- **Serious** 🎓 - Профессиональный, без лишних эмоций
- **Humorous** 😄 - С лёгким юмором, но тактичный

---

## 🔐 Безопасность

### Уровни защиты

1. **Environment Variables**
   - Все токены в `.env`
   - Не коммитятся в Git
   - Валидация при запуске

2. **Database**
   - Параметризованные запросы (SQLAlchemy ORM)
   - Защита от SQL Injection
   - Асинхронные операции

3. **User Input**
   - Валидация всех входных данных
   - Санитизация перед отправкой в AI
   - Rate limiting (будет добавлен)

4. **Admin Access**
   - Проверка `user_id` в `ADMIN_IDS`
   - Логирование всех админ-действий
   - Разделение прав

---

## ⚡ Производительность

### Асинхронность

Весь код асинхронный:
```python
async def handle_message(message):
    async with session:
        user = await get_user(...)
        response = await ai.generate(...)
        await save_conversation(...)
```

### Оптимизации

1. **Connection Pooling** - PostgreSQL
2. **Lazy Loading** - История подгружается порционно
3. **Caching** - Частые запросы кешируются (будет добавлено)
4. **Batch Processing** - Массовые операции оптимизированы

### Масштабирование

```
1 бот → 1 процесс → ~1000 пользователей
N ботов → Load Balancer → Горизонтальное масштабирование
```

---

## 📊 Мониторинг и логирование

### Логи (loguru)

```
logs/
├── psychopak_bot_2025-10-22.log  (все логи)
├── psychopak_bot_2025-10-23.log
├── errors_2025-10-22.log         (только ошибки)
└── errors_2025-10-23.log
```

### Уровни логирования

- **DEBUG** - Детальная информация для разработки
- **INFO** - Основные события (команды, новые пользователи)
- **WARNING** - Предупреждения
- **ERROR** - Ошибки обработки

### Метрики (будущее)

- Количество запросов/час
- Среднее время ответа
- Активные пользователи (DAU/MAU)
- Использование AI API

---

## 🚀 Деплой

### Development

```bash
python main.py
```

### Production

**Systemd сервис:**
```ini
[Service]
ExecStart=/path/to/venv/bin/python main.py
Restart=always
```

**Docker (будущее):**
```dockerfile
FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "main.py"]
```

---

## 🔄 Обновления и миграции

### Database Migrations (Alembic)

```bash
# Создание миграции
alembic revision --autogenerate -m "Description"

# Применение
alembic upgrade head

# Откат
alembic downgrade -1
```

### Обновление зависимостей

```bash
pip install -r requirements.txt --upgrade
pip freeze > requirements.txt
```

---

## 📚 Зависимости

### Core
- `aiogram 3.4.1` - Telegram Bot Framework
- `asyncpg` - PostgreSQL async driver
- `SQLAlchemy` - ORM

### AI & Parsing
- `aiohttp` - HTTP клиент для API
- `beautifulsoup4` - HTML парсинг
- `wikipedia` - Wikipedia API

### Utils
- `loguru` - Логирование
- `python-dotenv` - Environment variables
- `Pillow` - Работа с изображениями

### Optional
- `fastapi` - Админ-панель
- `APScheduler` - Планировщик задач

---

## 🎯 Roadmap архитектуры

### v0.1 (MVP) - Текущая версия
- ✅ Базовая структура
- ✅ Handlers и роутеры
- ✅ База данных
- ✅ AI интеграция (заготовка)

### v1.0
- [ ] Полная интеграция Qwen
- [ ] Генерация изображений
- [ ] Веб админ-панель
- [ ] Уведомления по расписанию

### v2.0
- [ ] Микросервисная архитектура
- [ ] Redis для кеширования
- [ ] WebSocket для real-time
- [ ] Kubernetes deployment
- [ ] Мультиязычность

---

**Дата создания:** 2025-10-22  
**Версия архитектуры:** 1.0
