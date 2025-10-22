# 🏗️ Архитектура Psychopak Bot

## 📋 Обзор системы

Psychopak Bot - это многослойная система, построенная на микросервисной архитектуре с использованием современных технологий Python и AI.

## 🔧 Технологический стек

### Backend
- **Python 3.9+** - основной язык программирования
- **aiogram 3.x** - асинхронный фреймворк для Telegram Bot API
- **asyncio** - асинхронное программирование
- **aiohttp** - асинхронный HTTP клиент

### База данных
- **PostgreSQL** - основная база данных (продакшн)
- **SQLite** - база данных для разработки
- **SQLAlchemy** - ORM для работы с БД
- **Alembic** - миграции базы данных

### AI и внешние сервисы
- **Qwen API** - генерация психологических советов
- **OpenAI DALL-E** - генерация изображений
- **OpenWeatherMap API** - получение погодных данных
- **Nominatim API** - геокодирование

### Инфраструктура
- **Docker** - контейнеризация
- **Docker Compose** - оркестрация контейнеров
- **Redis** - кэширование (опционально)
- **Nginx** - reverse proxy (опционально)

## 🏛️ Архитектурные слои

### 1. Presentation Layer (Слой представления)
```
Telegram Bot API ↔ Handlers ↔ Keyboards
```

**Компоненты:**
- `handlers/start.py` - обработка команды /start
- `handlers/message_handler.py` - обработка текстовых сообщений
- `handlers/location_handler.py` - обработка геолокации
- `handlers/admin.py` - административные функции
- `keyboards/` - клавиатуры и интерфейс

### 2. Business Logic Layer (Слой бизнес-логики)
```
Handlers ↔ AI Services ↔ Utils ↔ Database
```

**Компоненты:**
- `ai/qwen_client.py` - клиент для Qwen AI
- `ai/image_generator.py` - генерация изображений
- `utils/location_utils.py` - работа с геолокацией
- `utils/weather_api.py` - получение погодных данных
- `utils/middleware.py` - middleware для обработки запросов

### 3. Data Access Layer (Слой доступа к данным)
```
Database Models ↔ Database Utils ↔ PostgreSQL/SQLite
```

**Компоненты:**
- `database/models.py` - модели данных
- `database/database.py` - подключение к БД
- `database/migrations/` - миграции

### 4. External Services Layer (Слой внешних сервисов)
```
AI Services ↔ External APIs
```

**Сервисы:**
- Qwen AI API
- OpenAI DALL-E API
- OpenWeatherMap API
- Nominatim API

## 🔄 Поток данных

### 1. Обработка сообщения пользователя
```
Пользователь → Telegram API → Message Handler → Qwen Client → AI API → Ответ → Пользователь
```

### 2. Обработка геолокации
```
Пользователь → Telegram API → Location Handler → Location Utils → Weather API → Персонализированный ответ
```

### 3. Генерация изображения
```
Message Handler → Image Generator → OpenAI API → Изображение → Пользователь
```

### 4. Административные функции
```
Админ → Telegram API → Admin Handler → Database Utils → Статистика/Управление
```

## 🗄️ Модель данных

### Основные таблицы

#### Users (Пользователи)
```sql
- id (PK)
- telegram_id (UNIQUE)
- username
- first_name
- last_name
- language_code
- is_active
- created_at
- updated_at
```

#### Conversations (Диалоги)
```sql
- id (PK)
- user_id (FK)
- session_id
- user_message
- bot_response
- processing_time
- tokens_used
- ai_model
- user_rating
- created_at
```

#### UserPreferences (Предпочтения)
```sql
- id (PK)
- user_id (FK)
- ai_tone
- ai_style
- max_response_length
- daily_notifications
- share_location
- preferred_topics
```

#### UserLocations (Геолокация)
```sql
- id (PK)
- user_id (FK)
- latitude
- longitude
- city
- country
- weather_data
- created_at
```

## 🔧 Middleware и обработка ошибок

### Middleware цепочка
1. **RateLimitMiddleware** - ограничение частоты запросов
2. **LoggingMiddleware** - логирование запросов
3. **AdminMiddleware** - проверка прав администратора
4. **ErrorHandlingMiddleware** - обработка ошибок
5. **MetricsMiddleware** - сбор метрик

### Обработка ошибок
- Глобальный обработчик исключений
- Логирование всех ошибок
- Graceful degradation при недоступности сервисов
- Fallback ответы для пользователей

## 🚀 Масштабирование

### Горизонтальное масштабирование
- Несколько экземпляров бота за load balancer
- Shared Redis для кэширования
- Database replication
- Stateless архитектура

### Вертикальное масштабирование
- Увеличение ресурсов сервера
- Оптимизация запросов к БД
- Кэширование частых запросов
- Асинхронная обработка

## 🔒 Безопасность

### Аутентификация и авторизация
- Проверка Telegram ID
- Ограничение доступа к админ-функциям
- Rate limiting для предотвращения спама

### Защита данных
- Шифрование чувствительных данных
- Безопасное хранение API ключей
- Валидация входных данных
- SQL injection protection через ORM

### Конфиденциальность
- Анонимное хранение данных
- Возможность удаления истории
- Соответствие GDPR
- Минимизация сбора данных

## 📊 Мониторинг и логирование

### Метрики
- Количество пользователей
- Количество диалогов
- Время отклика
- Использование AI API
- Ошибки и исключения

### Логирование
- Структурированные логи (JSON)
- Различные уровни логирования
- Ротация логов
- Централизованное логирование

### Алерты
- Мониторинг доступности сервисов
- Уведомления об ошибках
- Мониторинг производительности
- Отслеживание использования ресурсов

## 🔄 CI/CD и развертывание

### Контейнеризация
- Docker для изоляции
- Docker Compose для оркестрации
- Multi-stage builds для оптимизации
- Health checks для мониторинга

### Развертывание
- Автоматическое развертывание
- Blue-green deployment
- Rollback при ошибках
- Database migrations

### Тестирование
- Unit тесты для бизнес-логики
- Integration тесты для API
- End-to-end тесты для пользовательских сценариев
- Performance тесты

## 🎯 Принципы архитектуры

### SOLID принципы
- **S** - Single Responsibility
- **O** - Open/Closed
- **L** - Liskov Substitution
- **I** - Interface Segregation
- **D** - Dependency Inversion

### Clean Architecture
- Разделение слоев
- Независимость от фреймворков
- Тестируемость
- Независимость от UI

### Microservices
- Независимые сервисы
- Loose coupling
- High cohesion
- Fault tolerance

---

**Архитектура спроектирована для масштабируемости, надежности и простоты сопровождения! 🚀**