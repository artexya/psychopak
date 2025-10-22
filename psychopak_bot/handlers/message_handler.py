"""
Обработчик текстовых сообщений
"""
import asyncio
import time
from typing import Optional
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from loguru import logger

from config import MESSAGES, EMOJIS, settings
from keyboards.main_menu import get_conversation_keyboard, get_rating_keyboard
from database.database import get_db_session, DatabaseUtils
from ai.qwen_client import QwenClient
from ai.image_generator import ImageGenerator
from utils.location_utils import get_location_info
from utils.weather_api import get_weather_info

router = Router()

# Инициализация AI клиентов
qwen_client = QwenClient()
image_generator = ImageGenerator()


@router.message(F.text)
async def handle_text_message(message: Message, state: FSMContext):
    """Обработчик текстовых сообщений"""
    try:
        user_id = message.from_user.id
        user_message = message.text
        
        logger.info(f"Получено сообщение от пользователя {user_id}: {user_message[:100]}...")
        
        # Проверка состояния
        current_state = await state.get_state()
        if current_state != "waiting_for_message":
            await state.set_state("waiting_for_message")
        
        # Отправка сообщения о обработке
        processing_msg = await message.answer(
            f"{MESSAGES['processing']}",
            parse_mode="HTML"
        )
        
        start_time = time.time()
        
        # Получение контекста пользователя
        user_context = await get_user_context(user_id)
        
        # Генерация ответа с помощью Qwen
        ai_response = await generate_ai_response(
            user_message, 
            user_context
        )
        
        processing_time = time.time() - start_time
        
        # Генерация изображения (опционально)
        image_url = None
        if should_generate_image(user_message):
            try:
                image_url = await image_generator.generate_image(
                    prompt=user_message,
                    style="psychological, motivational, colorful"
                )
            except Exception as e:
                logger.warning(f"Ошибка генерации изображения: {e}")
        
        # Сохранение диалога в базу данных
        async for session in get_db_session():
            conversation = await DatabaseUtils.save_conversation(
                session,
                user_id=user_id,
                user_message=user_message,
                bot_response=ai_response,
                processing_time=processing_time,
                context_data=user_context
            )
        
        # Удаление сообщения о обработке
        await processing_msg.delete()
        
        # Отправка ответа
        if image_url:
            await message.answer_photo(
                photo=image_url,
                caption=ai_response,
                reply_markup=get_conversation_keyboard(),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                ai_response,
                reply_markup=get_conversation_keyboard(),
                parse_mode="HTML"
            )
        
        logger.info(f"Ответ отправлен пользователю {user_id} за {processing_time:.2f}с")
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике сообщений: {e}")
        await message.answer(
            f"{MESSAGES['error']}",
            parse_mode="HTML"
        )


async def get_user_context(user_id: int) -> dict:
    """Получение контекста пользователя"""
    context = {
        "user_id": user_id,
        "timestamp": time.time(),
        "location": None,
        "weather": None,
        "preferences": None
    }
    
    try:
        async for session in get_db_session():
            # Получение предпочтений пользователя
            preferences = await DatabaseUtils.get_user_preferences(session, user_id)
            if preferences:
                context["preferences"] = {
                    "ai_tone": preferences.ai_tone,
                    "ai_style": preferences.ai_style,
                    "max_response_length": preferences.max_response_length
                }
            
            # Получение последней геолокации
            locations = await DatabaseUtils.get_user_locations(session, user_id, limit=1)
            if locations:
                location = locations[0]
                context["location"] = {
                    "latitude": location.latitude,
                    "longitude": location.longitude,
                    "city": location.city,
                    "country": location.country,
                    "timezone": location.timezone
                }
                
                # Получение погоды для локации
                try:
                    weather = await get_weather_info(
                        location.latitude, 
                        location.longitude
                    )
                    context["weather"] = weather
                except Exception as e:
                    logger.warning(f"Ошибка получения погоды: {e}")
    
    except Exception as e:
        logger.error(f"Ошибка получения контекста пользователя: {e}")
    
    return context


async def generate_ai_response(user_message: str, context: dict) -> str:
    """Генерация ответа с помощью Qwen AI"""
    try:
        # Формирование промпта с учетом контекста
        prompt = build_prompt(user_message, context)
        
        # Получение ответа от Qwen
        response = await qwen_client.generate_response(
            prompt=prompt,
            max_tokens=settings.AI_MAX_TOKENS,
            temperature=settings.AI_TEMPERATURE
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Ошибка генерации AI ответа: {e}")
        return f"{EMOJIS['cross']} Извините, произошла ошибка при генерации ответа. Попробуйте еще раз."


def build_prompt(user_message: str, context: dict) -> str:
    """Построение промпта для AI с учетом контекста"""
    base_prompt = f"""
Ты - профессиональный психолог-консультант с опытом работы более 10 лет. 
Твоя задача - дать полезный, поддерживающий и конструктивный совет.

Сообщение пользователя: {user_message}
"""
    
    # Добавление контекста о местоположении
    if context.get("location"):
        location = context["location"]
        base_prompt += f"\nМестоположение пользователя: {location.get('city', 'неизвестно')}, {location.get('country', 'неизвестно')}"
    
    # Добавление информации о погоде
    if context.get("weather"):
        weather = context["weather"]
        base_prompt += f"\nПогодные условия: {weather.get('description', 'неизвестно')}, температура {weather.get('temp', 'неизвестно')}°C"
    
    # Добавление предпочтений пользователя
    if context.get("preferences"):
        prefs = context["preferences"]
        tone = prefs.get("ai_tone", "friendly")
        style = prefs.get("ai_style", "balanced")
        
        tone_descriptions = {
            "friendly": "дружелюбный и теплый",
            "serious": "серьезный и профессиональный", 
            "humorous": "легкий и с юмором"
        }
        
        style_descriptions = {
            "balanced": "сбалансированный",
            "detailed": "подробный и детальный",
            "concise": "краткий и по делу"
        }
        
        base_prompt += f"\nСтиль ответа: {tone_descriptions.get(tone, 'дружелюбный')}, {style_descriptions.get(style, 'сбалансированный')}"
    
    base_prompt += """
    
Требования к ответу:
1. Будь эмпатичным и понимающим
2. Давай практические советы
3. Используй психологические техники
4. Адаптируй совет под контекст (погода, местоположение, время года)
5. Будь поддерживающим, но честным
6. Используй эмодзи для эмоциональности
7. Длина ответа: 200-500 слов
8. Пиши на русском языке

Ответ:
"""
    
    return base_prompt


def should_generate_image(message: str) -> bool:
    """Определение необходимости генерации изображения"""
    # Ключевые слова, при которых стоит генерировать изображение
    image_keywords = [
        "мотивация", "вдохновение", "цель", "мечта", "успех",
        "стресс", "тревога", "депрессия", "грусть",
        "любовь", "отношения", "семья", "дружба",
        "работа", "карьера", "учеба", "развитие"
    ]
    
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in image_keywords)


@router.callback_query(F.data == "rate_response")
async def callback_rate_response(callback: CallbackQuery):
    """Обработчик оценки ответа"""
    try:
        await callback.answer()
        
        await callback.message.edit_text(
            f"{EMOJIS['star']} <b>Оцените качество ответа</b>\n\n"
            f"Ваша оценка поможет улучшить работу бота.",
            reply_markup=get_rating_keyboard(),
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике оценки: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )


@router.callback_query(F.data.startswith("rate_"))
async def callback_rating(callback: CallbackQuery):
    """Обработчик выбора оценки"""
    try:
        await callback.answer()
        
        rating = int(callback.data.split("_")[1])
        
        # TODO: Сохранение оценки в базу данных
        await callback.message.edit_text(
            f"{EMOJIS['check']} <b>Спасибо за оценку!</b>\n\n"
            f"Вы поставили {rating} звезд. Ваше мнение очень важно для нас.",
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка в обработчике оценки: {e}")
        await callback.answer(
            f"{EMOJIS['cross']} Произошла ошибка",
            show_alert=True
        )