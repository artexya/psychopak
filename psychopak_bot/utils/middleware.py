"""
Middleware для бота
"""
import time
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from loguru import logger

from config import settings


class RateLimitMiddleware(BaseMiddleware):
    """Middleware для ограничения частоты запросов"""
    
    def __init__(self):
        self.user_requests = {}  # {user_id: [timestamps]}
        self.rate_limit = settings.RATE_LIMIT_PER_MINUTE
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        current_time = time.time()
        
        # Очистка старых запросов (старше минуты)
        if user_id in self.user_requests:
            self.user_requests[user_id] = [
                timestamp for timestamp in self.user_requests[user_id]
                if current_time - timestamp < 60
            ]
        else:
            self.user_requests[user_id] = []
        
        # Проверка лимита
        if len(self.user_requests[user_id]) >= self.rate_limit:
            logger.warning(f"Превышен лимит запросов для пользователя {user_id}")
            await event.answer(
                "Слишком много запросов. Подождите минуту перед следующим сообщением.",
                show_alert=True
            )
            return
        
        # Добавление текущего запроса
        self.user_requests[user_id].append(current_time)
        
        # Выполнение обработчика
        return await handler(event, data)


class LoggingMiddleware(BaseMiddleware):
    """Middleware для логирования"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        username = event.from_user.username or "Unknown"
        
        # Логирование входящего сообщения
        if hasattr(event, 'text') and event.text:
            logger.info(f"Сообщение от {username} ({user_id}): {event.text[:100]}...")
        elif hasattr(event, 'location') and event.location:
            logger.info(f"Геолокация от {username} ({user_id}): {event.location.latitude}, {event.location.longitude}")
        
        # Выполнение обработчика
        start_time = time.time()
        result = await handler(event, data)
        processing_time = time.time() - start_time
        
        # Логирование времени обработки
        logger.info(f"Обработка сообщения от {username} ({user_id}) заняла {processing_time:.2f}с")
        
        return result


class AdminMiddleware(BaseMiddleware):
    """Middleware для проверки прав администратора"""
    
    def __init__(self, admin_ids: list[int]):
        self.admin_ids = admin_ids
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        
        # Проверка прав администратора
        if user_id not in self.admin_ids:
            await event.answer(
                "У вас нет прав для выполнения этой команды.",
                show_alert=True
            )
            return
        
        # Выполнение обработчика
        return await handler(event, data)


class DatabaseMiddleware(BaseMiddleware):
    """Middleware для работы с базой данных"""
    
    def __init__(self, db_session_getter):
        self.db_session_getter = db_session_getter
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        # Добавление сессии базы данных в контекст
        async for session in self.db_session_getter():
            data["db_session"] = session
            return await handler(event, data)


class ErrorHandlingMiddleware(BaseMiddleware):
    """Middleware для обработки ошибок"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        try:
            return await handler(event, data)
        except Exception as e:
            logger.error(f"Ошибка в обработчике: {e}")
            
            # Отправка сообщения об ошибке пользователю
            if hasattr(event, 'answer'):
                await event.answer(
                    "Произошла ошибка при обработке вашего запроса. Попробуйте позже.",
                    show_alert=True
                )
            
            # Пропуск ошибки дальше для логирования
            raise


class MetricsMiddleware(BaseMiddleware):
    """Middleware для сбора метрик"""
    
    def __init__(self):
        self.metrics = {
            "total_messages": 0,
            "total_errors": 0,
            "average_processing_time": 0,
            "user_activity": {}
        }
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        start_time = time.time()
        
        # Обновление метрик
        self.metrics["total_messages"] += 1
        
        if user_id not in self.metrics["user_activity"]:
            self.metrics["user_activity"][user_id] = 0
        self.metrics["user_activity"][user_id] += 1
        
        try:
            result = await handler(event, data)
            processing_time = time.time() - start_time
            
            # Обновление среднего времени обработки
            total_messages = self.metrics["total_messages"]
            current_avg = self.metrics["average_processing_time"]
            self.metrics["average_processing_time"] = (
                (current_avg * (total_messages - 1) + processing_time) / total_messages
            )
            
            return result
        
        except Exception as e:
            self.metrics["total_errors"] += 1
            raise
    
    def get_metrics(self) -> Dict[str, Any]:
        """Получение собранных метрик"""
        return self.metrics.copy()
    
    def reset_metrics(self):
        """Сброс метрик"""
        self.metrics = {
            "total_messages": 0,
            "total_errors": 0,
            "average_processing_time": 0,
            "user_activity": {}
        }