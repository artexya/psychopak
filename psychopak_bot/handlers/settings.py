"""
Обработчик настроек пользователя
"""

import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from utils.keyboards import settings_keyboard, tone_selection_keyboard

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("settings"))
async def cmd_settings(message: types.Message):
    """
    Показать меню настроек
    """
    await message.answer(
        "⚙️ <b>Настройки</b>\n\nВыберите параметр для настройки:",
        reply_markup=settings_keyboard()
    )


@router.callback_query(F.data.startswith("settings:"))
async def handle_settings_callback(callback: types.CallbackQuery):
    """
    Обработка нажатий на кнопки настроек
    """
    action = callback.data.split(":")[1]
    
    if action == "tone":
        await callback.message.edit_text(
            "🎭 <b>Выбор тона ответов</b>\n\n"
            "Выберите, как я буду общаться с вами:",
            reply_markup=tone_selection_keyboard()
        )
    
    elif action == "notifications":
        await callback.message.edit_text(
            "🔔 <b>Уведомления</b>\n\n"
            "Функция уведомлений находится в разработке.\n"
            "Скоро вы сможете настроить ежедневные мотивационные сообщения!",
            reply_markup=settings_keyboard()
        )
    
    elif action == "location":
        await callback.message.edit_text(
            "📍 <b>Геолокация</b>\n\n"
            "Отправьте мне свою геолокацию, чтобы я мог давать "
            "советы с учётом вашего региона и погоды.\n\n"
            "Используйте кнопку 'Отправить местоположение' в меню или команду /location",
            reply_markup=settings_keyboard()
        )
    
    elif action == "history":
        await callback.message.edit_text(
            "📜 <b>История запросов</b>\n\n"
            "Здесь будет отображаться ваша история обращений.\n"
            "Функция в разработке.",
            reply_markup=settings_keyboard()
        )
    
    elif action == "clear_history":
        from utils.keyboards import confirm_keyboard
        await callback.message.edit_text(
            "🗑 <b>Очистка истории</b>\n\n"
            "Вы уверены, что хотите удалить всю историю запросов?\n"
            "Это действие необратимо!",
            reply_markup=confirm_keyboard("clear_history")
        )
    
    await callback.answer()


@router.callback_query(F.data.startswith("tone:"))
async def handle_tone_selection(callback: types.CallbackQuery):
    """
    Обработка выбора тона ответов
    """
    tone = callback.data.split(":")[1]
    
    tone_names = {
        "friendly": "Дружелюбный 😌",
        "serious": "Серьёзный 🎓",
        "humorous": "Юмористический 😄"
    }
    
    # TODO: Сохранить выбранный тон в базу данных
    
    await callback.message.edit_text(
        f"✅ Тон ответов изменён на: <b>{tone_names.get(tone)}</b>\n\n"
        f"Теперь я буду общаться с вами в этом стиле!",
        reply_markup=settings_keyboard()
    )
    await callback.answer(f"Тон изменён на {tone_names.get(tone)}")


@router.callback_query(F.data == "back_to_settings")
async def back_to_settings(callback: types.CallbackQuery):
    """
    Возврат к меню настроек
    """
    await callback.message.edit_text(
        "⚙️ <b>Настройки</b>\n\nВыберите параметр для настройки:",
        reply_markup=settings_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: types.CallbackQuery):
    """
    Возврат к главному меню
    """
    from utils.keyboards import main_menu_keyboard
    await callback.message.delete()
    await callback.message.answer(
        "📱 Главное меню",
        reply_markup=main_menu_keyboard()
    )
    await callback.answer()
