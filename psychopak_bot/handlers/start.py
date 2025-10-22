"""
Обработчик команды /start
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from loguru import logger

from config import MESSAGES, EMOJIS
from keyboards.main_menu import get_main_menu_keyboard
from database.database import get_db_session, DatabaseUtils

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    try:
        user_id = message.from_user.id
        username = message.from_user.username
        first_name = message.from_user.first_name
        last_name = message.from_user.last_name
        language_code = message.from_user.language_code
        
        logger.info(f"Пользователь {user_id} ({username}) запустил бота")
        
        # Получение или создание пользователя в базе данных
        async for session in get_db_session():
            user = await DatabaseUtils.get_user_by_telegram_id(session, user_id)
            
            if not user:
                # Создание нового пользователя
                user = await DatabaseUtils.create_user(
                    session,
                    telegram_id=user_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    language_code=language_code,
                    is_bot=message.from_user.is_bot,
                    is_premium=getattr(message.from_user, 'is_premium', False)
                )
                logger.info(f"Создан новый пользователь: {user_id}")
            else:
                # Обновление информации о существующем пользователе
                user.username = username
                user.first_name = first_name
                user.last_name = last_name
                user.language_code = language_code
                user.is_premium = getattr(message.from_user, 'is_premium', False)
                await session.commit()
                logger.info(f"Обновлена информация о пользователе: {user_id}")
        
        # Отправка приветственного сообщения
        welcome_text = MESSAGES["welcome"]
        keyboard = get_main_menu_keyboard()
        
        await message.answer(
            welcome_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
        # Очистка состояния
        await state.clear()
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике /start: {e}")
        await message.answer(
            f"{EMOJIS['cross']} Произошла ошибка. Попробуйте позже.",
            parse_mode="HTML"
        )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    try:
        help_text = MESSAGES["help"]
        keyboard = get_main_menu_keyboard()
        
        await message.answer(
            help_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике /help: {e}")
        await message.answer(
            f"{EMOJIS['cross']} Произошла ошибка. Попробуйте позже.",
            parse_mode="HTML"
        )


@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery, state: FSMContext):
    """Обработчик возврата в главное меню"""
    try:
        await callback.answer()
        
        # Очистка состояния
        await state.clear()
        
        # Отправка главного меню
        welcome_text = MESSAGES["welcome"]
        keyboard = get_main_menu_keyboard()
        
        await callback.message.edit_text(
            welcome_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике главного меню: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data == "get_help")
async def callback_get_help(callback: CallbackQuery):
    """Обработчик кнопки помощи"""
    try:
        await callback.answer()
        
        help_text = MESSAGES["help"]
        keyboard = get_main_menu_keyboard()
        
        await callback.message.edit_text(
            help_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике помощи: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data == "start_conversation")
async def callback_start_conversation(callback: CallbackQuery, state: FSMContext):
    """Обработчик начала диалога"""
    try:
        await callback.answer()
        
        # Установка состояния ожидания сообщения
        await state.set_state("waiting_for_message")
        
        await callback.message.edit_text(
            f"{EMOJIS['brain']} <b>Напишите мне, что вас беспокоит</b>\n\n"
            f"Я готов выслушать и дать психологический совет. "
            f"Можете описать вашу ситуацию, чувства или задать вопрос.",
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике начала диалога: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data == "share_location")
async def callback_share_location(callback: CallbackQuery, state: FSMContext):
    """Обработчик запроса геолокации"""
    try:
        await callback.answer()
        
        # Установка состояния ожидания геолокации
        await state.set_state("waiting_for_location")
        
        location_text = MESSAGES["location_request"]
        keyboard = get_main_menu_keyboard()
        
        await callback.message.edit_text(
            location_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике геолокации: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data == "settings")
async def callback_settings(callback: CallbackQuery):
    """Обработчик настроек"""
    try:
        await callback.answer()
        
        # TODO: Реализовать настройки пользователя
        await callback.message.edit_text(
            f"{EMOJIS['settings']} <b>Настройки</b>\n\n"
            f"Функция настроек будет добавлена в следующих обновлениях.",
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике настроек: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )