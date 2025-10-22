"""
Точка входа для Telegram-бота psychopak_bot
"""

import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN, LOG_LEVEL
from database.db import init_db
from utils.logger import setup_logger


async def main():
    """Основная функция запуска бота"""
    
    # Настройка логирования
    setup_logger(LOG_LEVEL)
    logger = logging.getLogger(__name__)
    
    logger.info("🚀 Запуск psychopak_bot...")
    
    try:
        # Инициализация базы данных
        logger.info("📦 Инициализация базы данных...")
        await init_db()
        logger.info("✅ База данных готова")
        
        # Создание бота с настройками по умолчанию
        bot = Bot(
            token=BOT_TOKEN,
            default=DefaultBotProperties(
                parse_mode=ParseMode.HTML
            )
        )
        
        # Создание диспетчера
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        
        # Импорт и регистрация обработчиков
        logger.info("🔧 Регистрация обработчиков...")
        
        try:
            from handlers import start, help_handler, settings, admin, location_handler, message_handler
            
            # Порядок важен! message_handler должен быть последним
            dp.include_router(start.router)
            dp.include_router(help_handler.router)
            dp.include_router(settings.router)
            dp.include_router(admin.router)
            dp.include_router(location_handler.router)
            dp.include_router(message_handler.router)
            
            logger.info("✅ Обработчики зарегистрированы")
        except ImportError as e:
            logger.warning(f"⚠️  Некоторые обработчики не найдены: {e}")
            logger.info("Продолжаем с доступными обработчиками...")
        
        # Информация о боте
        bot_info = await bot.get_me()
        logger.info(f"🤖 Бот запущен: @{bot_info.username}")
        logger.info(f"👤 Имя: {bot_info.first_name}")
        logger.info(f"🆔 ID: {bot_info.id}")
        
        # Запуск polling
        logger.info("🔄 Начинаю polling...")
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )
        
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Закрытие сессии бота
        try:
            await bot.session.close()
            logger.info("👋 Бот остановлен")
        except:
            pass


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Фатальная ошибка: {e}")
        sys.exit(1)
