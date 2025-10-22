"""
Главное меню и клавиатуры бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import EMOJIS


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню бота"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['brain']} Начать диалог",
                    callback_data="start_conversation"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['location']} Поделиться локацией",
                    callback_data="share_location"
                ),
                InlineKeyboardButton(
                    text=f"{EMOJIS['settings']} Настройки",
                    callback_data="settings"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['help']} Помощь",
                    callback_data="get_help"
                ),
                InlineKeyboardButton(
                    text=f"{EMOJIS['star']} История",
                    callback_data="view_history"
                )
            ]
        ]
    )
    return keyboard


def get_conversation_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура во время диалога"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['back']} Главное меню",
                    callback_data="main_menu"
                ),
                InlineKeyboardButton(
                    text=f"{EMOJIS['star']} Оценить ответ",
                    callback_data="rate_response"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['fire']} Новый вопрос",
                    callback_data="start_conversation"
                )
            ]
        ]
    )
    return keyboard


def get_rating_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для оценки ответа"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="1⭐", callback_data="rate_1"),
                InlineKeyboardButton(text="2⭐", callback_data="rate_2"),
                InlineKeyboardButton(text="3⭐", callback_data="rate_3"),
                InlineKeyboardButton(text="4⭐", callback_data="rate_4"),
                InlineKeyboardButton(text="5⭐", callback_data="rate_5")
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['back']} Назад",
                    callback_data="main_menu"
                )
            ]
        ]
    )
    return keyboard


def get_history_keyboard(page: int = 0, has_next: bool = False) -> InlineKeyboardMarkup:
    """Клавиатура для истории диалогов"""
    keyboard_buttons = []
    
    if page > 0:
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"{EMOJIS['back']} Предыдущая",
                callback_data=f"history_page_{page-1}"
            )
        ])
    
    if has_next:
        if keyboard_buttons:
            keyboard_buttons[0].append(
                InlineKeyboardButton(
                    text=f"Следующая {EMOJIS['next']}",
                    callback_data=f"history_page_{page+1}"
                )
            )
        else:
            keyboard_buttons.append([
                InlineKeyboardButton(
                    text=f"Следующая {EMOJIS['next']}",
                    callback_data=f"history_page_{page+1}"
                )
            ])
    
    keyboard_buttons.append([
        InlineKeyboardButton(
            text=f"{EMOJIS['back']} Главное меню",
            callback_data="main_menu"
        ),
        InlineKeyboardButton(
            text=f"{EMOJIS['cross']} Очистить",
            callback_data="clear_history"
        )
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)


def get_location_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для геолокации"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['location']} Отправить геолокацию",
                    callback_data="send_location"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['back']} Главное меню",
                    callback_data="main_menu"
                )
            ]
        ]
    )
    return keyboard


def get_ai_tone_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора тона ИИ"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['heart']} Дружелюбный",
                    callback_data="tone_friendly"
                ),
                InlineKeyboardButton(
                    text=f"{EMOJIS['brain']} Серьезный",
                    callback_data="tone_serious"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['rainbow']} Юмористический",
                    callback_data="tone_humorous"
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['back']} Назад",
                    callback_data="settings"
                )
            ]
        ]
    )
    return keyboard


def get_confirmation_keyboard(action: str) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения действия"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{EMOJIS['check']} Да",
                    callback_data=f"confirm_{action}"
                ),
                InlineKeyboardButton(
                    text=f"{EMOJIS['cross']} Нет",
                    callback_data="cancel_action"
                )
            ]
        ]
    )
    return keyboard