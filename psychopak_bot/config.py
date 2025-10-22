"""
Конфигурация Telegram-бота psychopak_bot
"""

from os import getenv
from typing import List
from dotenv import load_dotenv

# Загрузка переменных окружения из .env файла
load_dotenv()


# ============================================
# BOT CONFIGURATION
# ============================================

BOT_TOKEN: str = getenv('BOT_TOKEN', '')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не установлен в .env файле!")

# Список ID администраторов
ADMIN_IDS_STR: str = getenv('ADMIN_IDS', '')
ADMIN_IDS: List[int] = [int(id_) for id_ in ADMIN_IDS_STR.split(',') if id_.strip()]


# ============================================
# AI CONFIGURATION
# ============================================

# Qwen AI
QWEN_API_KEY: str = getenv('QWEN_API_KEY', '')
QWEN_API_URL: str = getenv(
    'QWEN_API_URL',
    'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
)

# Image Generation
IMAGE_API_KEY: str = getenv('IMAGE_API_KEY', '')
IMAGE_API_URL: str = getenv(
    'IMAGE_API_URL',
    'https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image'
)


# ============================================
# DATABASE CONFIGURATION
# ============================================

DATABASE_URL: str = getenv(
    'DATABASE_URL',
    'sqlite+aiosqlite:///./psychopak.db'  # По умолчанию SQLite для разработки
)


# ============================================
# EXTERNAL APIs
# ============================================

WEATHER_API_KEY: str = getenv('WEATHER_API_KEY', '')
YANDEX_GEOCODER_KEY: str = getenv('YANDEX_GEOCODER_KEY', '')


# ============================================
# ADMIN PANEL
# ============================================

ADMIN_PANEL_PORT: int = int(getenv('ADMIN_PANEL_PORT', '8000'))
ADMIN_PANEL_HOST: str = getenv('ADMIN_PANEL_HOST', '0.0.0.0')
SECRET_KEY: str = getenv('SECRET_KEY', 'change-this-secret-key-in-production')


# ============================================
# APPLICATION SETTINGS
# ============================================

# Уровень логирования
LOG_LEVEL: str = getenv('LOG_LEVEL', 'INFO')

# Максимальная длина истории разговоров
MAX_HISTORY_LENGTH: int = int(getenv('MAX_HISTORY_LENGTH', '50'))

# Rate limiting
RATE_LIMIT_REQUESTS: int = int(getenv('RATE_LIMIT_REQUESTS', '20'))
RATE_LIMIT_PERIOD: int = int(getenv('RATE_LIMIT_PERIOD', '60'))

# Timezone
TIMEZONE: str = getenv('TIMEZONE', 'Europe/Moscow')


# ============================================
# FEATURE FLAGS
# ============================================

ENABLE_IMAGE_GENERATION: bool = getenv('ENABLE_IMAGE_GENERATION', 'True').lower() == 'true'
ENABLE_SCHEDULED_NOTIFICATIONS: bool = getenv('ENABLE_SCHEDULED_NOTIFICATIONS', 'True').lower() == 'true'
ENABLE_EXTERNAL_PARSING: bool = getenv('ENABLE_EXTERNAL_PARSING', 'True').lower() == 'true'
DEBUG: bool = getenv('DEBUG', 'False').lower() == 'true'


# ============================================
# VALIDATION
# ============================================

def validate_config():
    """Проверка обязательных конфигураций"""
    errors = []
    
    if not BOT_TOKEN:
        errors.append("BOT_TOKEN не установлен")
    
    if not ADMIN_IDS:
        errors.append("ADMIN_IDS не установлены")
    
    if ENABLE_IMAGE_GENERATION and not IMAGE_API_KEY:
        print("⚠️  Предупреждение: IMAGE_API_KEY не установлен, генерация изображений будет отключена")
    
    if errors:
        raise ValueError(f"Ошибки конфигурации: {', '.join(errors)}")
    
    print("✅ Конфигурация валидна")


# Автоматическая валидация при импорте
if __name__ != '__main__':
    validate_config()
