# 🚀 БЫСТРЫЙ СТАРТ
## Запуск psychopak_bot за 5 минут

---

## ⚡ Минимальная установка

### 1. Клонирование и установка зависимостей

```bash
# Перейдите в директорию проекта
cd psychopak_bot

# Создайте виртуальное окружение
python3 -m venv venv

# Активируйте окружение
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установите зависимости
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
# Скопируйте файл-пример
cp .env.example .env

# Отредактируйте .env
nano .env  # или любой другой редактор
```

**Минимально необходимые настройки:**

```env
# Получите токен у @BotFather в Telegram
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Ваш Telegram ID (узнать можно у @userinfobot)
ADMIN_IDS=123456789

# Для разработки используйте SQLite
DATABASE_URL=sqlite+aiosqlite:///./psychopak.db
```

**Опционально (для полного функционала):**

```env
# Qwen AI (получить на https://dashscope.aliyun.com/)
QWEN_API_KEY=your_qwen_api_key

# Генерация изображений (Stability AI, DALL-E и т.д.)
IMAGE_API_KEY=your_image_api_key
```

### 3. Запуск бота

```bash
python main.py
```

---

## 📋 Что работает без API ключей?

Даже без Qwen и Image API бот **полностью функционален**:

✅ Все команды работают  
✅ База данных сохраняет пользователей  
✅ Настройки и история  
✅ Меню и кнопки  
✅ Админ-панель  
✅ Парсинг Википедии  

❌ Генерация AI-ответов (требует QWEN_API_KEY)  
❌ Генерация изображений (требует IMAGE_API_KEY)

---

## 🔑 Как получить API ключи

### Telegram Bot Token

1. Откройте [@BotFather](https://t.me/BotFather)
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте токен в `.env`

### Qwen AI API (бесплатно для тестирования)

1. Зарегистрируйтесь на [DashScope](https://dashscope.aliyun.com/)
2. Получите API key
3. Добавьте в `.env`: `QWEN_API_KEY=your_key`

### Узнать свой Telegram ID

1. Откройте [@userinfobot](https://t.me/userinfobot)
2. Отправьте любое сообщение
3. Бот покажет ваш ID
4. Добавьте в `.env`: `ADMIN_IDS=your_id`

---

## 🧪 Проверка работы

После запуска бота:

1. Найдите своего бота в Telegram по username
2. Отправьте `/start`
3. Вы должны увидеть приветствие и меню

Если что-то не работает, проверьте логи в консоли.

---

## 🐛 Распространённые проблемы

### Ошибка: "BOT_TOKEN не установлен"
- Проверьте, что файл `.env` существует
- Убедитесь, что `BOT_TOKEN` заполнен

### Ошибка базы данных
```bash
# Пересоздайте БД
rm psychopak.db
python main.py
```

### Бот не отвечает на сообщения
- Проверьте, что бот запущен
- Убедитесь, что в Telegram вы пишете правильному боту
- Проверьте логи на наличие ошибок

---

## 📚 Следующие шаги

1. Прочитайте [README.md](README.md) для полного понимания
2. Изучите [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) для деталей
3. Следуйте [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) для развития бота
4. Настройте Qwen API для AI-функций
5. Настройте генерацию изображений

---

## 💡 Полезные команды

```bash
# Просмотр логов
tail -f logs/psychopak_bot_*.log

# Остановка бота
Ctrl + C

# Обновление зависимостей
pip install -r requirements.txt --upgrade

# Очистка базы данных
rm psychopak.db
```

---

## 🎯 Готово!

Ваш бот запущен и готов к использованию! 🎉

Для вопросов и помощи обращайтесь к [документации](README.md) или создавайте issue на GitHub.
