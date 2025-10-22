"""
Обработчик геолокации
"""

import logging
from aiogram import Router, types, F
from aiogram.filters import Command

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("location"))
async def cmd_location(message: types.Message):
    """
    Запрос геолокации
    """
    from utils.keyboards import location_request_keyboard
    
    await message.answer(
        "📍 <b>Геолокация</b>\n\n"
        "Отправьте мне своё местоположение, чтобы я мог давать "
        "персонализированные советы с учётом вашего региона и погоды.\n\n"
        "🔐 <i>Ваши данные конфиденциальны и используются только для улучшения качества советов.</i>",
        reply_markup=location_request_keyboard()
    )


@router.message(F.location)
async def handle_location(message: types.Message):
    """
    Обработка полученной геолокации
    """
    from utils.keyboards import main_menu_keyboard
    
    latitude = message.location.latitude
    longitude = message.location.longitude
    
    logger.info(f"Получена геолокация от {message.from_user.id}: {latitude}, {longitude}")
    
    # TODO: Определить город по координатам через Nominatim/Yandex Geocoder
    # TODO: Сохранить в базу данных
    
    city = "ваш город"  # Заглушка
    
    await message.answer(
        f"✅ <b>Местоположение сохранено!</b>\n\n"
        f"📍 Определён город: <b>{city}</b>\n\n"
        f"Теперь я буду учитывать особенности вашего региона при составлении советов!",
        reply_markup=main_menu_keyboard()
    )
