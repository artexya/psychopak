"""
Обработчики для администратора
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from loguru import logger

from config import settings, EMOJIS
from database.database import get_db_session, DatabaseUtils
from utils.middleware import AdminMiddleware

router = Router()

# Применение middleware для администраторов
admin_middleware = AdminMiddleware(settings.ADMIN_IDS)
router.message.middleware(admin_middleware)
router.callback_query.middleware(admin_middleware)


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Главная команда администратора"""
    try:
        admin_text = f"""
{EMOJIS['settings']} <b>Панель администратора</b>

<b>Доступные команды:</b>
/stats - Статистика бота
/users - Информация о пользователях
/conversations - История диалогов
/metrics - Системные метрики
/broadcast - Рассылка сообщений
/ban - Заблокировать пользователя
/unban - Разблокировать пользователя

<b>Быстрые действия:</b>
• Просмотр статистики
• Управление пользователями
• Мониторинг системы
• Рассылка уведомлений
"""
        
        await message.answer(admin_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /admin: {e}")
        await message.answer("Ошибка выполнения команды администратора")


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Статистика бота"""
    try:
        async for session in get_db_session():
            # Получение статистики пользователей
            total_users = await session.execute(
                "SELECT COUNT(*) FROM users"
            )
            total_users_count = total_users.scalar()
            
            # Получение статистики диалогов
            total_conversations = await session.execute(
                "SELECT COUNT(*) FROM conversations"
            )
            total_conversations_count = total_conversations.scalar()
            
            # Получение активных пользователей за последние 24 часа
            active_users = await session.execute(
                "SELECT COUNT(DISTINCT user_id) FROM conversations WHERE created_at > NOW() - INTERVAL '24 hours'"
            )
            active_users_count = active_users.scalar()
            
            # Получение статистики по дням
            daily_stats = await session.execute(
                """
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as conversations
                FROM conversations 
                WHERE created_at > NOW() - INTERVAL '7 days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
                """
            )
            daily_stats_data = daily_stats.fetchall()
        
        # Формирование отчета
        stats_text = f"""
{EMOJIS['star']} <b>Статистика бота</b>

<b>Общая статистика:</b>
• Всего пользователей: {total_users_count}
• Всего диалогов: {total_conversations_count}
• Активных за 24ч: {active_users_count}

<b>Активность по дням (последние 7 дней):</b>
"""
        
        for row in daily_stats_data:
            date_str = row[0].strftime('%d.%m.%Y')
            conversations = row[1]
            stats_text += f"• {date_str}: {conversations} диалогов\n"
        
        await message.answer(stats_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /stats: {e}")
        await message.answer("Ошибка получения статистики")


@router.message(Command("users"))
async def cmd_users(message: Message):
    """Информация о пользователях"""
    try:
        async for session in get_db_session():
            # Получение последних пользователей
            recent_users = await session.execute(
                """
                SELECT 
                    telegram_id,
                    username,
                    first_name,
                    created_at,
                    is_active
                FROM users 
                ORDER BY created_at DESC 
                LIMIT 10
                """
            )
            users_data = recent_users.fetchall()
        
        users_text = f"""
{EMOJIS['star']} <b>Последние пользователи</b>

"""
        
        for user in users_data:
            telegram_id, username, first_name, created_at, is_active = user
            status = "✅" if is_active else "❌"
            username_str = f"@{username}" if username else "Без username"
            name_str = first_name or "Без имени"
            date_str = created_at.strftime('%d.%m.%Y %H:%M')
            
            users_text += f"{status} <b>{name_str}</b> ({username_str})\n"
            users_text += f"   ID: {telegram_id} | {date_str}\n\n"
        
        await message.answer(users_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /users: {e}")
        await message.answer("Ошибка получения информации о пользователях")


@router.message(Command("conversations"))
async def cmd_conversations(message: Message):
    """История диалогов"""
    try:
        async for session in get_db_session():
            # Получение последних диалогов
            recent_conversations = await session.execute(
                """
                SELECT 
                    c.user_message,
                    c.bot_response,
                    c.created_at,
                    u.username,
                    u.first_name
                FROM conversations c
                JOIN users u ON c.user_id = u.id
                ORDER BY c.created_at DESC
                LIMIT 5
                """
            )
            conversations_data = recent_conversations.fetchall()
        
        conversations_text = f"""
{EMOJIS['star']} <b>Последние диалоги</b>

"""
        
        for conv in conversations_data:
            user_message, bot_response, created_at, username, first_name = conv
            username_str = f"@{username}" if username else "Без username"
            name_str = first_name or "Без имени"
            date_str = created_at.strftime('%d.%m.%Y %H:%M')
            
            # Обрезка длинных сообщений
            user_msg_short = user_message[:50] + "..." if len(user_message) > 50 else user_message
            bot_msg_short = bot_response[:50] + "..." if len(bot_response) > 50 else bot_response
            
            conversations_text += f"<b>{name_str}</b> ({username_str}) - {date_str}\n"
            conversations_text += f"<b>Вопрос:</b> {user_msg_short}\n"
            conversations_text += f"<b>Ответ:</b> {bot_msg_short}\n\n"
        
        await message.answer(conversations_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /conversations: {e}")
        await message.answer("Ошибка получения истории диалогов")


@router.message(Command("metrics"))
async def cmd_metrics(message: Message):
    """Системные метрики"""
    try:
        async for session in get_db_session():
            # Получение метрик производительности
            avg_processing_time = await session.execute(
                "SELECT AVG(processing_time) FROM conversations WHERE processing_time IS NOT NULL"
            )
            avg_time = avg_processing_time.scalar() or 0
            
            # Получение метрик использования AI
            ai_usage = await session.execute(
                "SELECT COUNT(*) FROM ai_responses WHERE created_at > NOW() - INTERVAL '24 hours'"
            )
            ai_requests_24h = ai_usage.scalar()
            
            # Получение метрик генерации изображений
            image_usage = await session.execute(
                "SELECT COUNT(*) FROM generated_images WHERE created_at > NOW() - INTERVAL '24 hours'"
            )
            images_24h = image_usage.scalar()
        
        metrics_text = f"""
{EMOJIS['star']} <b>Системные метрики</b>

<b>Производительность:</b>
• Среднее время обработки: {avg_time:.2f}с
• AI запросов за 24ч: {ai_requests_24h}
• Изображений за 24ч: {images_24h}

<b>Система:</b>
• Статус: ✅ Работает
• Время работы: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
• Версия: 1.0.0
"""
        
        await message.answer(metrics_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /metrics: {e}")
        await message.answer("Ошибка получения метрик")


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message):
    """Рассылка сообщений"""
    try:
        # Извлечение текста сообщения для рассылки
        broadcast_text = message.text.replace("/broadcast", "").strip()
        
        if not broadcast_text:
            await message.answer(
                "Использование: /broadcast <текст сообщения>\n\n"
                "Пример: /broadcast Привет! Это тестовая рассылка."
            )
            return
        
        async for session in get_db_session():
            # Получение всех активных пользователей
            active_users = await session.execute(
                "SELECT telegram_id FROM users WHERE is_active = true"
            )
            users = active_users.fetchall()
        
        # Отправка сообщения всем пользователям
        sent_count = 0
        failed_count = 0
        
        for user in users:
            try:
                await message.bot.send_message(
                    chat_id=user[0],
                    text=broadcast_text,
                    parse_mode="HTML"
                )
                sent_count += 1
                await asyncio.sleep(0.1)  # Задержка между отправками
            except Exception as e:
                logger.error(f"Ошибка отправки сообщения пользователю {user[0]}: {e}")
                failed_count += 1
        
        # Отчет о рассылке
        report_text = f"""
{EMOJIS['star']} <b>Рассылка завершена</b>

<b>Результат:</b>
• Отправлено: {sent_count}
• Ошибок: {failed_count}
• Всего получателей: {len(users)}

<b>Сообщение:</b>
{broadcast_text}
"""
        
        await message.answer(report_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /broadcast: {e}")
        await message.answer("Ошибка выполнения рассылки")


@router.message(Command("ban"))
async def cmd_ban(message: Message):
    """Блокировка пользователя"""
    try:
        # Извлечение ID пользователя из команды
        command_parts = message.text.split()
        if len(command_parts) < 2:
            await message.answer(
                "Использование: /ban <telegram_id>\n\n"
                "Пример: /ban 123456789"
            )
            return
        
        try:
            user_id = int(command_parts[1])
        except ValueError:
            await message.answer("Неверный формат ID пользователя")
            return
        
        async for session in get_db_session():
            # Блокировка пользователя
            await session.execute(
                "UPDATE users SET is_active = false WHERE telegram_id = :user_id",
                {"user_id": user_id}
            )
            await session.commit()
        
        await message.answer(f"Пользователь {user_id} заблокирован")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /ban: {e}")
        await message.answer("Ошибка блокировки пользователя")


@router.message(Command("unban"))
async def cmd_unban(message: Message):
    """Разблокировка пользователя"""
    try:
        # Извлечение ID пользователя из команды
        command_parts = message.text.split()
        if len(command_parts) < 2:
            await message.answer(
                "Использование: /unban <telegram_id>\n\n"
                "Пример: /unban 123456789"
            )
            return
        
        try:
            user_id = int(command_parts[1])
        except ValueError:
            await message.answer("Неверный формат ID пользователя")
            return
        
        async for session in get_db_session():
            # Разблокировка пользователя
            await session.execute(
                "UPDATE users SET is_active = true WHERE telegram_id = :user_id",
                {"user_id": user_id}
            )
            await session.commit()
        
        await message.answer(f"Пользователь {user_id} разблокирован")
        
    except Exception as e:
        logger.error(f"Ошибка в команде /unban: {e}")
        await message.answer("Ошибка разблокировки пользователя")