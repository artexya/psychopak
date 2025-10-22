"""
Обработчик команды /start
"""

import logging
from aiogram import Router, types
from aiogram.filters import Command, CommandStart
from sqlalchemy import select
from database.db import async_session_maker
from database.models import User, Preference
from utils.keyboards import main_menu_keyboard

logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def cmd_start(message: types.Message):
    """
    Обработчик команды /start
    Приветствие и регистрация нового пользователя
    """
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name or "Пользователь"
    last_name = message.from_user.last_name
    
    logger.info(f"Команда /start от пользователя {user_id} (@{username})")
    
    # Работа с базой данных
    async with async_session_maker() as session:
        try:
            # Проверяем, существует ли пользователь
            user = await session.get(User, user_id)
            
            if not user:
                # Создаём нового пользователя
                user = User(
                    user_id=user_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                )
                session.add(user)
                
                # Создаём настройки по умолчанию
                preference = Preference(
                    user_id=user_id,
                    tone='friendly',
                    notifications_enabled=False,
                )
                session.add(preference)
                
                await session.commit()
                logger.info(f"Создан новый пользователь: {user_id}")
                
                welcome_text = (
                    f"🌟 <b>Привет, {first_name}!</b> 🌟\n\n"
                    f"Я — <b>psychopak_bot</b>, твой персональный психологический помощник "
                    f"на базе искусственного интеллекта.\n\n"
                    f"<b>Я могу помочь тебе с:</b>\n"
                    f"💭 Психологическими вопросами и советами\n"
                    f"🎯 Мотивацией и вдохновением\n"
                    f"💡 Идеями для саморазвития\n"
                    f"📊 Тестами на настроение и стресс\n"
                    f"📍 Персонализированными советами (с учётом погоды и региона)\n\n"
                    f"<b>Как пользоваться:</b>\n"
                    f"• Просто напиши свой вопрос или используй кнопки меню\n"
                    f"• Нажми /help для списка всех команд\n"
                    f"• Используй /settings для настройки тона ответов\n\n"
                    f"🔐 <i>Все твои данные конфиденциальны и защищены.</i>\n\n"
                    f"Готов помочь! Что тебя беспокоит? 😊"
                )
            else:
                # Пользователь уже существует
                logger.info(f"Возвращение пользователя: {user_id}")
                welcome_text = (
                    f"С возвращением, <b>{first_name}</b>! 👋\n\n"
                    f"Рад снова тебя видеть! Чем могу помочь сегодня? 😊\n\n"
                    f"Используй /help, если забыл мои возможности."
                )
            
            await message.answer(
                welcome_text,
                reply_markup=main_menu_keyboard(),
            )
            
        except Exception as e:
            logger.error(f"Ошибка в обработчике /start: {e}", exc_info=True)
            await message.answer(
                "😔 Произошла ошибка при запуске бота. Пожалуйста, попробуйте позже или обратитесь к администратору."
            )


@router.message(Command("menu"))
async def cmd_menu(message: types.Message):
    """
    Показать главное меню
    """
    await message.answer(
        "📱 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=main_menu_keyboard(),
    )
