"""
Подключение к базе данных и управление сессиями
"""

import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from config import DATABASE_URL
from .models import Base

logger = logging.getLogger(__name__)

# Создание асинхронного движка
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Изменить на True для debug SQL запросов
    poolclass=NullPool if 'sqlite' in DATABASE_URL else None,
)

# Фабрика сессий
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db():
    """
    Инициализация базы данных
    Создаёт все таблицы, определённые в models.py
    """
    try:
        async with engine.begin() as conn:
            # Создание всех таблиц
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ База данных инициализирована успешно")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации БД: {e}")
        raise


async def get_session() -> AsyncSession:
    """
    Получение сессии базы данных
    
    Использование:
        async with get_session() as session:
            # работа с БД
    """
    async with async_session_maker() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Ошибка сессии БД: {e}")
            raise
        finally:
            await session.close()


async def close_db():
    """Закрытие соединения с базой данных"""
    await engine.dispose()
    logger.info("🔒 Соединение с БД закрыто")
