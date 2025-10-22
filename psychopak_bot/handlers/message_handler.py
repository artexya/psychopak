"""
Обработчик текстовых сообщений
"""

import logging
from aiogram import Router, types, F
from aiogram.types import Message

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text & ~F.text.startswith('/'))
async def handle_text_message(message: Message):
    """
    Обработчик всех текстовых сообщений (не команд)
    """
    user_id = message.from_user.id
    user_text = message.text
    
    logger.info(f"Сообщение от {user_id}: {user_text[:50]}...")
    
    # Обработка кнопок меню
    if user_text == "💭 Задать вопрос":
        await message.answer(
            "💬 Я готов выслушать! Напишите ваш вопрос или проблему, "
            "и я постараюсь помочь."
        )
        return
    
    elif user_text == "🎯 Мотивация":
        await message.answer(
            "🌟 <b>Мотивация дня:</b>\n\n"
            "«Не важно, как медленно ты идёшь, главное — не останавливайся.»\n\n"
            "<i>— Конфуций</i>"
        )
        return
    
    elif user_text == "💡 Совет дня":
        await message.answer(
            "💡 <b>Совет дня:</b>\n\n"
            "Начните утро с 5 минут медитации или глубокого дыхания. "
            "Это поможет вам быть более сосредоточенным и спокойным в течение дня.\n\n"
            "🧘 Попробуйте прямо сейчас: сделайте 5 глубоких вдохов и выдохов."
        )
        return
    
    elif user_text == "📊 Тест настроения":
        await message.answer(
            "📊 <b>Тест настроения</b>\n\n"
            "Эта функция находится в разработке. Скоро вы сможете проходить "
            "детальные тесты на определение настроения и уровня стресса!\n\n"
            "А пока расскажите, как вы себя чувствуете?"
        )
        return
    
    elif user_text == "📜 История":
        await message.answer(
            "📜 <b>История запросов</b>\n\n"
            "Эта функция находится в разработке. Скоро вы сможете просматривать "
            "историю всех ваших обращений!\n\n"
            "Используйте команду /history для доступа к этой функции."
        )
        return
    
    elif user_text == "⚙️ Настройки":
        from utils.keyboards import settings_keyboard
        await message.answer(
            "⚙️ <b>Настройки</b>\n\nВыберите параметр для настройки:",
            reply_markup=settings_keyboard()
        )
        return
    
    elif user_text == "❓ Помощь":
        await message.answer(
            "❓ <b>Помощь</b>\n\nИспользуйте /help для просмотра всех доступных команд."
        )
        return
    
    # Обычное сообщение - отправляем в AI (будет реализовано позже)
    await message.answer(
        "🤔 Я думаю над вашим вопросом...\n\n"
        "⚠️ <i>Функция AI-ответов находится в разработке. "
        "Пожалуйста, убедитесь, что в файле config.py указан QWEN_API_KEY.</i>\n\n"
        "А пока могу предложить:\n"
        "• /motivation — Мотивация\n"
        "• /advice — Совет дня\n"
        "• /help — Все команды"
    )
    
    # TODO: Интеграция с Qwen AI для генерации ответа
    # TODO: Сохранение в базу данных
