"""
Обработчики команд администратора
"""

import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from config import ADMIN_IDS
from utils.keyboards import admin_keyboard

logger = logging.getLogger(__name__)
router = Router()


def is_admin(user_id: int) -> bool:
    """Проверка, является ли пользователь администратором"""
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    """
    Админ-панель
    """
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет доступа к админ-панели.")
        logger.warning(f"Попытка доступа к админ-панели от {message.from_user.id}")
        return
    
    await message.answer(
        "🔐 <b>Админ-панель</b>\n\nВыберите действие:",
        reply_markup=admin_keyboard()
    )
    logger.info(f"Админ-панель открыта пользователем {message.from_user.id}")


@router.callback_query(F.data.startswith("admin:"))
async def handle_admin_callback(callback: types.CallbackQuery):
    """
    Обработка нажатий кнопок админ-панели
    """
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Доступ запрещён", show_alert=True)
        return
    
    action = callback.data.split(":")[1]
    
    if action == "stats":
        # TODO: Получить статистику из БД
        stats_text = (
            "📊 <b>Статистика бота</b>\n\n"
            "👥 Всего пользователей: <code>0</code>\n"
            "💬 Всего сообщений: <code>0</code>\n"
            "📅 Сегодня активных: <code>0</code>\n"
            "⏱ Среднее время ответа: <code>N/A</code>\n\n"
            "<i>Данные будут доступны после интеграции с БД</i>"
        )
        await callback.message.edit_text(
            stats_text,
            reply_markup=admin_keyboard()
        )
    
    elif action == "add_news":
        await callback.message.edit_text(
            "📰 <b>Добавление новости</b>\n\n"
            "Функция находится в разработке.\n"
            "Скоро вы сможете добавлять новости и статьи через веб-интерфейс!",
            reply_markup=admin_keyboard()
        )
    
    elif action == "broadcast":
        await callback.message.edit_text(
            "📢 <b>Рассылка сообщений</b>\n\n"
            "⚠️ Функция находится в разработке.\n"
            "Будьте осторожны с массовыми рассылками!",
            reply_markup=admin_keyboard()
        )
    
    elif action == "users":
        await callback.message.edit_text(
            "👥 <b>Управление пользователями</b>\n\n"
            "Функция находится в разработке.\n"
            "Здесь будет список всех пользователей и возможность их модерации.",
            reply_markup=admin_keyboard()
        )
    
    elif action == "close":
        await callback.message.delete()
        await callback.answer("Админ-панель закрыта")
        return
    
    await callback.answer()


@router.message(Command("stats"))
async def cmd_stats(message: types.Message):
    """
    Быстрый доступ к статистике
    """
    if not is_admin(message.from_user.id):
        return
    
    # TODO: Реальная статистика из БД
    await message.answer(
        "📊 <b>Краткая статистика</b>\n\n"
        "👥 Пользователей: 0\n"
        "💬 Сообщений: 0\n"
        "📅 Активных сегодня: 0"
    )
