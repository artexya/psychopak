"""
Главный файл для запуска телеграм-бота Psychopak
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
from loguru import logger

from config import settings
from database.database import init_db
from handlers import start, message_handler, location_handler, admin
from utils.middleware import RateLimitMiddleware, LoggingMiddleware


async def create_bot() -> Bot:
    """Создание экземпляра бота"""
    return Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )


async def create_dispatcher() -> Dispatcher:
    """Создание диспетчера с регистрацией обработчиков"""
    dp = Dispatcher()
    
    # Регистрация middleware
    dp.message.middleware(RateLimitMiddleware())
    dp.message.middleware(LoggingMiddleware())
    
    # Регистрация обработчиков
    dp.include_router(start.router)
    dp.include_router(message_handler.router)
    dp.include_router(location_handler.router)
    dp.include_router(admin.router)
    
    return dp


async def on_startup(bot: Bot) -> None:
    """Действия при запуске бота"""
    logger.info("Запуск бота Psychopak...")
    
    # Инициализация базы данных
    await init_db()
    logger.info("База данных инициализирована")
    
    # Установка команд бота
    await bot.set_my_commands([
        ("start", "Начать работу с ботом"),
        ("help", "Показать справку"),
        ("location", "Отправить геолокацию"),
        ("settings", "Настройки"),
        ("history", "История запросов"),
        ("clear", "Очистить историю")
    ])
    
    logger.info("Бот успешно запущен!")


async def on_shutdown(bot: Bot) -> None:
    """Действия при остановке бота"""
    logger.info("Остановка бота...")
    await bot.session.close()


async def webhook_handler(request: web.Request) -> web.Response:
    """Обработчик webhook"""
    bot = request.app["bot"]
    dp = request.app["dp"]
    
    # Получение обновления
    update = await request.json()
    
    # Обработка обновления
    await dp.feed_update(bot, update)
    
    return web.Response(text="OK")


async def create_app() -> web.Application:
    """Создание веб-приложения для webhook"""
    app = web.Application()
    
    # Создание бота и диспетчера
    bot = await create_bot()
    dp = await create_dispatcher()
    
    # Настройка webhook
    if settings.WEBHOOK_URL:
        webhook_path = settings.WEBHOOK_PATH
        app.router.add_post(webhook_path, webhook_handler)
        
        # Установка webhook
        webhook_url = f"{settings.WEBHOOK_URL}{webhook_path}"
        await bot.set_webhook(url=webhook_url)
        logger.info(f"Webhook установлен: {webhook_url}")
    
    # Сохранение в контексте приложения
    app["bot"] = bot
    app["dp"] = dp
    
    # Настройка обработчиков запуска и остановки
    app.on_startup.append(lambda app: on_startup(app["bot"]))
    app.on_shutdown.append(lambda app: on_shutdown(app["bot"]))
    
    return app


async def main() -> None:
    """Главная функция"""
    # Настройка логирования
    logger.add(
        settings.LOG_FILE,
        level=settings.LOG_LEVEL,
        rotation="1 day",
        retention="30 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
    )
    
    logger.info("Инициализация бота Psychopak...")
    
    if settings.WEBHOOK_URL:
        # Запуск через webhook
        app = await create_app()
        setup_application(app, dp=app["dp"], bot=app["bot"])
        
        # Запуск веб-сервера
        runner = web.AppRunner(app)
        await runner.setup()
        
        site = web.TCPSite(runner, "0.0.0.0", 8080)
        await site.start()
        
        logger.info("Бот запущен через webhook на порту 8080")
        
        # Ожидание завершения
        try:
            await asyncio.Future()  # Бесконечное ожидание
        except KeyboardInterrupt:
            logger.info("Получен сигнал остановки")
        finally:
            await runner.cleanup()
    else:
        # Запуск через polling
        bot = await create_bot()
        dp = await create_dispatcher()
        
        # Настройка обработчиков
        dp.startup.register(on_startup)
        dp.shutdown.register(on_shutdown)
        
        logger.info("Бот запущен через polling")
        
        # Запуск polling
        await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise