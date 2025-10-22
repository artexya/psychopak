"""
Обработчик геолокации
"""
from aiogram import Router, F
from aiogram.types import Message, Location, CallbackQuery
from aiogram.fsm.context import FSMContext
from loguru import logger

from config import MESSAGES, EMOJIS
from keyboards.main_menu import get_conversation_keyboard
from database.database import get_db_session, DatabaseUtils
from utils.location_utils import get_location_info
from utils.weather_api import get_weather_info

router = Router()


@router.message(F.location)
async def handle_location(message: Message, state: FSMContext):
    """Обработчик геолокации"""
    try:
        user_id = message.from_user.id
        location = message.location
        
        logger.info(f"Получена геолокация от пользователя {user_id}: {location.latitude}, {location.longitude}")
        
        # Получение информации о местоположении
        location_info = await get_location_info(
            location.latitude, 
            location.longitude
        )
        
        # Получение информации о погоде
        weather_info = await get_weather_info(
            location.latitude, 
            location.longitude
        )
        
        # Сохранение геолокации в базу данных
        async for session in get_db_session():
            await DatabaseUtils.save_user_location(
                session,
                user_id=user_id,
                latitude=location.latitude,
                longitude=location.longitude,
                accuracy=location.horizontal_accuracy,
                country=location_info.get("country"),
                city=location_info.get("city"),
                region=location_info.get("region"),
                timezone=location_info.get("timezone"),
                weather_data=weather_info
            )
        
        # Формирование персонализированного сообщения
        personalized_message = build_personalized_message(location_info, weather_info)
        
        # Отправка ответа
        await message.answer(
            personalized_message,
            reply_markup=get_conversation_keyboard(),
            parse_mode="HTML"
        )
        
        # Установка состояния ожидания сообщения
        await state.set_state("waiting_for_message")
        
        logger.info(f"Геолокация обработана для пользователя {user_id}")
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике геолокации: {e}")
        await message.answer(
            f"{MESSAGES['error']}",
            parse_mode="HTML"
        )


def build_personalized_message(location_info: dict, weather_info: dict) -> str:
    """Построение персонализированного сообщения на основе геолокации"""
    city = location_info.get("city", "вашем городе")
    country = location_info.get("country", "")
    weather_desc = weather_info.get("description", "")
    temp = weather_info.get("temp", "")
    
    # Базовое сообщение
    message = f"{EMOJIS['location']} <b>Спасибо за геолокацию!</b>\n\n"
    
    # Информация о местоположении
    if city and country:
        message += f"📍 <b>Местоположение:</b> {city}, {country}\n"
    elif city:
        message += f"📍 <b>Город:</b> {city}\n"
    
    # Информация о погоде
    if weather_desc and temp:
        message += f"🌤️ <b>Погода:</b> {weather_desc}, {temp}°C\n\n"
    
    # Персонализированные советы на основе погоды
    weather_advice = get_weather_advice(weather_info)
    if weather_advice:
        message += f"💡 <b>Персональный совет:</b>\n{weather_advice}\n\n"
    
    # Сезонные советы
    seasonal_advice = get_seasonal_advice(weather_info)
    if seasonal_advice:
        message += f"🍂 <b>Сезонный совет:</b>\n{seasonal_advice}\n\n"
    
    message += f"{EMOJIS['brain']} Теперь я могу давать более точные советы с учетом вашего местоположения. Напишите, что вас беспокоит!"
    
    return message


def get_weather_advice(weather_info: dict) -> str:
    """Получение совета на основе погодных условий"""
    weather_desc = weather_info.get("description", "").lower()
    temp = weather_info.get("temp", 0)
    
    advice = ""
    
    # Советы на основе температуры
    if temp < 0:
        advice += "❄️ В такую холодную погоду важно заботиться о своем эмоциональном тепле. "
        advice += "Проводите время с близкими, пейте горячие напитки и не забывайте о физической активности.\n"
    elif temp > 25:
        advice += "☀️ В жаркую погоду важно сохранять спокойствие и не перегреваться эмоционально. "
        advice += "Пейте больше воды, избегайте стрессовых ситуаций и найдите прохладное место для отдыха.\n"
    
    # Советы на основе погодных условий
    if "дождь" in weather_desc or "rain" in weather_desc:
        advice += "🌧️ Дождливая погода может влиять на настроение. "
        advice += "Используйте это время для саморефлексии, чтения или медитации. "
        advice += "Помните, что после дождя всегда появляется радуга!\n"
    elif "солнце" in weather_desc or "sunny" in weather_desc:
        advice += "☀️ Солнечная погода - отличное время для новых начинаний! "
        advice += "Выйдите на прогулку, займитесь спортом или просто насладитесь природой.\n"
    elif "облачно" in weather_desc or "cloudy" in weather_desc:
        advice += "☁️ Облачная погода создает спокойную атмосферу. "
        advice += "Это идеальное время для планирования и размышлений о будущем.\n"
    
    return advice.strip()


def get_seasonal_advice(weather_info: dict) -> str:
    """Получение сезонного совета"""
    # Простая логика определения сезона по температуре
    temp = weather_info.get("temp", 0)
    
    if temp < 5:
        season = "зима"
        advice = "❄️ Зимой важно поддерживать внутреннее тепло. "
        advice += "Занимайтесь любимыми делами, общайтесь с друзьями и не забывайте о витаминах. "
        advice += "Это время для внутреннего роста и подготовки к новым возможностям."
    elif temp < 15:
        season = "весна/осень"
        advice = "🍂 В переходные сезоны важно адаптироваться к изменениям. "
        advice += "Будьте гибкими в своих планах, открытыми к новому и терпеливыми к себе. "
        advice += "Это время перемен и новых возможностей."
    else:
        season = "лето"
        advice = "☀️ Летом много энергии и возможностей. "
        advice += "Используйте это время для активного развития, новых знакомств и достижения целей. "
        advice += "Не забывайте отдыхать и наслаждаться моментом."
    
    return advice


@router.callback_query(F.data == "send_location")
async def callback_send_location(callback: CallbackQuery, state: FSMContext):
    """Обработчик кнопки отправки геолокации"""
    try:
        await callback.answer()
        
        # Установка состояния ожидания геолокации
        await state.set_state("waiting_for_location")
        
        await callback.message.edit_text(
            f"{EMOJIS['location']} <b>Отправьте вашу геолокацию</b>\n\n"
            f"Нажмите на кнопку 📍 в меню ввода сообщения и выберите 'Отправить геолокацию'",
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике отправки геолокации: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data == "view_history")
async def callback_view_history(callback: CallbackQuery):
    """Обработчик просмотра истории"""
    try:
        await callback.answer()
        
        user_id = callback.from_user.id
        
        # Получение истории диалогов
        async for session in get_db_session():
            conversations = await DatabaseUtils.get_user_conversations(
                session, user_id, limit=5
            )
        
        if not conversations:
            await callback.message.edit_text(
                f"{EMOJIS['star']} <b>История диалогов</b>\n\n"
                f"У вас пока нет сохраненных диалогов.",
                parse_mode="HTML"
            )
            return
        
        # Формирование текста истории
        history_text = f"{EMOJIS['star']} <b>Последние диалоги:</b>\n\n"
        
        for i, conv in enumerate(conversations, 1):
            user_msg = conv.user_message[:50] + "..." if len(conv.user_message) > 50 else conv.user_message
            history_text += f"{i}. <b>Вы:</b> {user_msg}\n"
            
            if conv.bot_response:
                bot_msg = conv.bot_response[:50] + "..." if len(conv.bot_response) > 50 else conv.bot_response
                history_text += f"   <b>Бот:</b> {bot_msg}\n"
            
            history_text += f"   <i>{conv.created_at.strftime('%d.%m.%Y %H:%M')}</i>\n\n"
        
        await callback.message.edit_text(
            history_text,
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике истории: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )