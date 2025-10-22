"""
Конфигурация для телеграм-бота Psychopak
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Telegram Bot
    BOT_TOKEN: str = Field(..., description="Токен Telegram бота")
    WEBHOOK_URL: Optional[str] = Field(None, description="URL для webhook")
    WEBHOOK_PATH: str = Field("/webhook", description="Путь для webhook")
    
    # База данных
    DATABASE_URL: str = Field(
        default="postgresql://user:password@localhost:5432/psychopak_bot",
        description="URL подключения к PostgreSQL"
    )
    DATABASE_URL_SQLITE: str = Field(
        default="sqlite:///./psychopak_bot.db",
        description="URL для SQLite (для разработки)"
    )
    
    # AI APIs
    QWEN_API_KEY: str = Field(..., description="API ключ для Qwen")
    QWEN_API_URL: str = Field(
        default="https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
        description="URL API Qwen"
    )
    
    # DALL-E для генерации изображений
    OPENAI_API_KEY: Optional[str] = Field(None, description="API ключ OpenAI для DALL-E")
    
    # Погода API
    WEATHER_API_KEY: str = Field(..., description="API ключ для погоды")
    WEATHER_API_URL: str = Field(
        default="http://api.openweathermap.org/data/2.5/weather",
        description="URL API погоды"
    )
    
    # Настройки бота
    ADMIN_IDS: list[int] = Field(default=[], description="ID администраторов")
    MAX_MESSAGE_LENGTH: int = Field(default=4096, description="Максимальная длина сообщения")
    RATE_LIMIT_PER_MINUTE: int = Field(default=10, description="Лимит запросов в минуту")
    
    # Настройки AI
    AI_MODEL: str = Field(default="qwen-turbo", description="Модель AI")
    AI_MAX_TOKENS: int = Field(default=2000, description="Максимальное количество токенов")
    AI_TEMPERATURE: float = Field(default=0.7, description="Температура для AI")
    
    # Настройки изображений
    IMAGE_SIZE: str = Field(default="1024x1024", description="Размер генерируемых изображений")
    IMAGE_QUALITY: str = Field(default="standard", description="Качество изображений")
    
    # Логирование
    LOG_LEVEL: str = Field(default="INFO", description="Уровень логирования")
    LOG_FILE: str = Field(default="psychopak_bot.log", description="Файл логов")
    
    # Кэширование
    CACHE_TTL: int = Field(default=3600, description="Время жизни кэша в секундах")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Создаем экземпляр настроек
settings = Settings()

# Цветовая палитра для UI
COLORS = {
    "neon_blue": "#00F5FF",
    "ultra_orange": "#FF6F00", 
    "ultra_violet": "#9D00FF",
    "dark_bg": "#0A0A0A",
    "light_bg": "#1A1A1A",
    "text_primary": "#FFFFFF",
    "text_secondary": "#CCCCCC"
}

# Эмодзи для интерфейса
EMOJIS = {
    "brain": "🧠",
    "heart": "❤️",
    "lightbulb": "💡",
    "location": "📍",
    "weather": "🌤️",
    "settings": "⚙️",
    "help": "❓",
    "back": "⬅️",
    "next": "➡️",
    "check": "✅",
    "cross": "❌",
    "star": "⭐",
    "fire": "🔥",
    "rainbow": "🌈",
    "moon": "🌙",
    "sun": "☀️"
}

# Тексты сообщений
MESSAGES = {
    "welcome": (
        f"{EMOJIS['brain']} <b>Добро пожаловать в Psychopak Bot!</b>\n\n"
        f"Я ваш персональный психолог на основе ИИ. "
        f"Готов помочь с мотивацией, советами и поддержкой.\n\n"
        f"💡 <i>Поделитесь, что вас тревожит, или отправьте геолокацию для персонализированного совета</i>"
    ),
    "help": (
        f"{EMOJIS['help']} <b>Доступные команды:</b>\n\n"
        f"/start - Начать работу с ботом\n"
        f"/help - Показать эту справку\n"
        f"/location - Отправить геолокацию\n"
        f"/settings - Настройки\n"
        f"/history - История запросов\n"
        f"/clear - Очистить историю\n\n"
        f"Просто напишите мне сообщение, и я дам психологический совет!"
    ),
    "location_request": (
        f"{EMOJIS['location']} <b>Отправьте вашу геолокацию</b>\n\n"
        f"Это поможет мне дать более персонализированные советы с учетом:\n"
        f"• Погодных условий\n"
        f"• Сезонности\n"
        f"• Культурных особенностей региона"
    ),
    "processing": f"{EMOJIS['brain']} Обрабатываю ваш запрос...",
    "error": f"{EMOJIS['cross']} Произошла ошибка. Попробуйте позже.",
    "rate_limit": f"{EMOJIS['cross']} Слишком много запросов. Подождите минуту."
}