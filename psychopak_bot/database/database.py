"""
Подключение к базе данных и инициализация
"""
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from loguru import logger

from config import settings
from database.models import Base


class DatabaseManager:
    """Менеджер базы данных"""
    
    def __init__(self):
        self.engine = None
        self.session_factory = None
    
    async def init_database(self) -> None:
        """Инициализация подключения к базе данных"""
        try:
            # Создание движка
            self.engine = create_async_engine(
                settings.DATABASE_URL,
                echo=settings.LOG_LEVEL == "DEBUG",
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            
            # Создание фабрики сессий
            self.session_factory = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            logger.info("Подключение к базе данных установлено")
            
        except Exception as e:
            logger.error(f"Ошибка подключения к базе данных: {e}")
            raise
    
    async def create_tables(self) -> None:
        """Создание таблиц в базе данных"""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Таблицы базы данных созданы")
        except Exception as e:
            logger.error(f"Ошибка создания таблиц: {e}")
            raise
    
    async def close_database(self) -> None:
        """Закрытие подключения к базе данных"""
        if self.engine:
            await self.engine.dispose()
            logger.info("Подключение к базе данных закрыто")
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Получение сессии базы данных"""
        if not self.session_factory:
            raise RuntimeError("База данных не инициализирована")
        
        async with self.session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                logger.error(f"Ошибка в сессии базы данных: {e}")
                raise
            finally:
                await session.close()


# Глобальный экземпляр менеджера
db_manager = DatabaseManager()


async def init_db() -> None:
    """Инициализация базы данных"""
    await db_manager.init_database()
    await db_manager.create_tables()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Получение сессии базы данных для dependency injection"""
    async for session in db_manager.get_session():
        yield session


async def close_db() -> None:
    """Закрытие подключения к базе данных"""
    await db_manager.close_database()


# Утилиты для работы с базой данных
class DatabaseUtils:
    """Утилиты для работы с базой данных"""
    
    @staticmethod
    async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int):
        """Получение пользователя по Telegram ID"""
        from database.models import User
        
        result = await session.execute(
            session.query(User).filter(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_user(session: AsyncSession, telegram_id: int, **kwargs):
        """Создание нового пользователя"""
        from database.models import User, UserPreferences
        
        # Создание пользователя
        user = User(telegram_id=telegram_id, **kwargs)
        session.add(user)
        await session.flush()  # Получаем ID пользователя
        
        # Создание предпочтений по умолчанию
        preferences = UserPreferences(user_id=user.id)
        session.add(preferences)
        
        await session.commit()
        return user
    
    @staticmethod
    async def get_user_preferences(session: AsyncSession, user_id: int):
        """Получение предпочтений пользователя"""
        from database.models import UserPreferences
        
        result = await session.execute(
            session.query(UserPreferences).filter(UserPreferences.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def save_conversation(
        session: AsyncSession,
        user_id: int,
        user_message: str,
        bot_response: str = None,
        **kwargs
    ):
        """Сохранение диалога"""
        from database.models import Conversation
        import uuid
        
        conversation = Conversation(
            user_id=user_id,
            session_id=str(uuid.uuid4()),
            user_message=user_message,
            bot_response=bot_response,
            **kwargs
        )
        
        session.add(conversation)
        await session.commit()
        return conversation
    
    @staticmethod
    async def get_user_conversations(
        session: AsyncSession,
        user_id: int,
        limit: int = 10,
        offset: int = 0
    ):
        """Получение истории диалогов пользователя"""
        from database.models import Conversation
        
        result = await session.execute(
            session.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()
    
    @staticmethod
    async def save_user_location(
        session: AsyncSession,
        user_id: int,
        latitude: float,
        longitude: float,
        **kwargs
    ):
        """Сохранение геолокации пользователя"""
        from database.models import UserLocation
        
        location = UserLocation(
            user_id=user_id,
            latitude=latitude,
            longitude=longitude,
            **kwargs
        )
        
        session.add(location)
        await session.commit()
        return location
    
    @staticmethod
    async def get_user_locations(
        session: AsyncSession,
        user_id: int,
        limit: int = 5
    ):
        """Получение последних геолокаций пользователя"""
        from database.models import UserLocation
        
        result = await session.execute(
            session.query(UserLocation)
            .filter(UserLocation.user_id == user_id)
            .order_by(UserLocation.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def update_user_preferences(
        session: AsyncSession,
        user_id: int,
        **updates
    ):
        """Обновление предпочтений пользователя"""
        from database.models import UserPreferences
        
        result = await session.execute(
            session.query(UserPreferences).filter(UserPreferences.user_id == user_id)
        )
        preferences = result.scalar_one_or_none()
        
        if preferences:
            for key, value in updates.items():
                if hasattr(preferences, key):
                    setattr(preferences, key, value)
            
            await session.commit()
            return preferences
        
        return None
    
    @staticmethod
    async def get_system_metrics(
        session: AsyncSession,
        metric_name: str = None,
        limit: int = 100
    ):
        """Получение системных метрик"""
        from database.models import SystemMetrics
        
        query = session.query(SystemMetrics)
        
        if metric_name:
            query = query.filter(SystemMetrics.metric_name == metric_name)
        
        result = await session.execute(
            query.order_by(SystemMetrics.recorded_at.desc()).limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def save_system_metric(
        session: AsyncSession,
        metric_name: str,
        metric_value: float,
        metric_unit: str = None,
        context: dict = None
    ):
        """Сохранение системной метрики"""
        from database.models import SystemMetrics
        
        metric = SystemMetrics(
            metric_name=metric_name,
            metric_value=metric_value,
            metric_unit=metric_unit,
            context=context
        )
        
        session.add(metric)
        await session.commit()
        return metric