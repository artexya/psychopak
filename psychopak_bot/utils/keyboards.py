"""
Клавиатуры для Telegram бота
"""

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """
    Основное меню бота
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💭 Задать вопрос"),
            ],
            [
                KeyboardButton(text="🎯 Мотивация"),
                KeyboardButton(text="💡 Совет дня"),
            ],
            [
                KeyboardButton(text="📊 Тест настроения"),
                KeyboardButton(text="📜 История"),
            ],
            [
                KeyboardButton(text="⚙️ Настройки"),
                KeyboardButton(text="❓ Помощь"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие или напишите вопрос..."
    )
    return keyboard


def settings_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура настроек
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎭 Тон ответов",
                    callback_data="settings:tone"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔔 Уведомления",
                    callback_data="settings:notifications"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📍 Геолокация",
                    callback_data="settings:location"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📜 Моя история",
                    callback_data="settings:history"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🗑 Очистить историю",
                    callback_data="settings:clear_history"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔙 Назад",
                    callback_data="back_to_menu"
                ),
            ],
        ]
    )
    return keyboard


def tone_selection_keyboard() -> InlineKeyboardMarkup:
    """
    Выбор тона ответов
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="😌 Дружелюбный",
                    callback_data="tone:friendly"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🎓 Серьёзный",
                    callback_data="tone:serious"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="😄 Юмористический",
                    callback_data="tone:humorous"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔙 Назад",
                    callback_data="back_to_settings"
                ),
            ],
        ]
    )
    return keyboard


def admin_keyboard() -> InlineKeyboardMarkup:
    """
    Админ-панель
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📊 Статистика",
                    callback_data="admin:stats"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📰 Добавить новость",
                    callback_data="admin:add_news"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📢 Рассылка",
                    callback_data="admin:broadcast"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="👥 Пользователи",
                    callback_data="admin:users"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔙 Закрыть",
                    callback_data="admin:close"
                ),
            ],
        ]
    )
    return keyboard


def confirm_keyboard(action: str) -> InlineKeyboardMarkup:
    """
    Клавиатура подтверждения действия
    
    Args:
        action: Действие для подтверждения
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Да",
                    callback_data=f"confirm:{action}:yes"
                ),
                InlineKeyboardButton(
                    text="❌ Нет",
                    callback_data=f"confirm:{action}:no"
                ),
            ],
        ]
    )
    return keyboard


def pagination_keyboard(
    page: int,
    total_pages: int,
    prefix: str = "page"
) -> InlineKeyboardMarkup:
    """
    Клавиатура пагинации
    
    Args:
        page: Текущая страница
        total_pages: Всего страниц
        prefix: Префикс для callback_data
    """
    buttons = []
    
    # Кнопка "Назад"
    if page > 1:
        buttons.append(
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"{prefix}:{page-1}"
            )
        )
    
    # Информация о странице
    buttons.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data="page:info"
        )
    )
    
    # Кнопка "Вперёд"
    if page < total_pages:
        buttons.append(
            InlineKeyboardButton(
                text="Вперёд ▶️",
                callback_data=f"{prefix}:{page+1}"
            )
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])
    return keyboard


def location_request_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура для запроса геолокации
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📍 Отправить местоположение",
                    request_location=True
                ),
            ],
            [
                KeyboardButton(text="❌ Отмена"),
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    return keyboard
