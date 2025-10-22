"""
Генератор изображений для бота
"""
import asyncio
import time
from typing import Optional, Dict, Any
import httpx
from loguru import logger

from config import settings


class ImageGenerator:
    """Генератор изображений с помощью различных AI сервисов"""
    
    def __init__(self):
        self.openai_api_key = settings.OPENAI_API_KEY
        self.image_size = settings.IMAGE_SIZE
        self.image_quality = settings.IMAGE_QUALITY
        
        # HTTP клиент
        self.client = httpx.AsyncClient(
            timeout=60.0,
            headers={
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }
        )
    
    async def generate_image(
        self,
        prompt: str,
        style: str = "realistic",
        size: str = None,
        quality: str = None
    ) -> Optional[str]:
        """Генерация изображения с помощью DALL-E"""
        try:
            if not self.openai_api_key:
                logger.warning("OpenAI API ключ не настроен, пропускаем генерацию изображения")
                return None
            
            start_time = time.time()
            
            # Подготовка промпта
            enhanced_prompt = self._enhance_prompt(prompt, style)
            
            # Параметры запроса
            request_data = {
                "model": "dall-e-3",
                "prompt": enhanced_prompt,
                "n": 1,
                "size": size or self.image_size,
                "quality": quality or self.image_quality,
                "style": "vivid" if style == "artistic" else "natural"
            }
            
            # Отправка запроса
            response = await self.client.post(
                "https://api.openai.com/v1/images/generations",
                json=request_data
            )
            
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                
                if "data" in result and len(result["data"]) > 0:
                    image_url = result["data"][0]["url"]
                    logger.info(f"Изображение сгенерировано за {processing_time:.2f}с")
                    return image_url
                
                logger.error(f"Неожиданный формат ответа DALL-E: {result}")
                return None
            
            else:
                logger.error(f"Ошибка API DALL-E: {response.status_code} - {response.text}")
                return None
        
        except httpx.TimeoutException:
            logger.error("Таймаут при генерации изображения")
            return None
        
        except Exception as e:
            logger.error(f"Ошибка при генерации изображения: {e}")
            return None
    
    async def generate_psychology_image(
        self,
        user_message: str,
        context: Dict[str, Any] = None
    ) -> Optional[str]:
        """Генерация изображения для психологического контента"""
        try:
            # Анализ сообщения для определения типа изображения
            image_type = self._analyze_message_for_image_type(user_message)
            
            # Построение промпта
            prompt = self._build_psychology_image_prompt(user_message, image_type, context or {})
            
            # Генерация изображения
            return await self.generate_image(
                prompt=prompt,
                style="artistic",
                size="1024x1024",
                quality="standard"
            )
        
        except Exception as e:
            logger.error(f"Ошибка генерации психологического изображения: {e}")
            return None
    
    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """Улучшение промпта для генерации изображения"""
        # Базовые улучшения
        enhanced = prompt.strip()
        
        # Добавление стилистических указаний
        if style == "artistic":
            enhanced += ", artistic style, colorful, emotional"
        elif style == "realistic":
            enhanced += ", realistic, high quality, detailed"
        elif style == "minimalist":
            enhanced += ", minimalist, clean, simple"
        
        # Добавление технических параметров
        enhanced += ", high resolution, professional photography"
        
        # Ограничение длины промпта (DALL-E имеет лимит)
        if len(enhanced) > 1000:
            enhanced = enhanced[:1000]
        
        return enhanced
    
    def _analyze_message_for_image_type(self, message: str) -> str:
        """Анализ сообщения для определения типа изображения"""
        message_lower = message.lower()
        
        # Ключевые слова для разных типов изображений
        if any(word in message_lower for word in ["стресс", "тревога", "депрессия", "грусть", "печаль"]):
            return "calming"  # Успокаивающие изображения
        elif any(word in message_lower for word in ["мотивация", "цель", "успех", "достижение", "победа"]):
            return "motivational"  # Мотивационные изображения
        elif any(word in message_lower for word in ["любовь", "отношения", "семья", "дружба", "близость"]):
            return "warm"  # Теплые изображения
        elif any(word in message_lower for word in ["работа", "карьера", "учеба", "развитие", "навыки"]):
            return "professional"  # Профессиональные изображения
        elif any(word in message_lower for word in ["природа", "прогулка", "отдых", "спокойствие"]):
            return "nature"  # Природные изображения
        else:
            return "general"  # Общие изображения
    
    def _build_psychology_image_prompt(
        self, 
        user_message: str, 
        image_type: str, 
        context: Dict[str, Any]
    ) -> str:
        """Построение промпта для психологического изображения"""
        base_prompts = {
            "calming": "calming, peaceful scene, soft colors, gentle lighting, serene atmosphere",
            "motivational": "inspiring, uplifting scene, bright colors, dynamic composition, success theme",
            "warm": "warm, cozy scene, soft lighting, intimate atmosphere, connection theme",
            "professional": "professional, clean scene, modern setting, achievement theme, business environment",
            "nature": "beautiful nature scene, natural lighting, outdoor setting, peaceful environment",
            "general": "positive, uplifting scene, balanced composition, emotional depth"
        }
        
        base_prompt = base_prompts.get(image_type, base_prompts["general"])
        
        # Добавление контекста местоположения
        if context.get("location"):
            location = context["location"]
            city = location.get("city", "")
            if city:
                base_prompt += f", {city} cityscape"
        
        # Добавление контекста погоды
        if context.get("weather"):
            weather = context["weather"]
            weather_desc = weather.get("description", "").lower()
            if "sunny" in weather_desc or "солнце" in weather_desc:
                base_prompt += ", sunny weather, bright lighting"
            elif "rain" in weather_desc or "дождь" in weather_desc:
                base_prompt += ", rainy weather, moody atmosphere"
            elif "cloudy" in weather_desc or "облачно" in weather_desc:
                base_prompt += ", cloudy weather, soft lighting"
        
        # Добавление психологических элементов
        base_prompt += ", psychological theme, emotional depth, human connection"
        
        return base_prompt
    
    async def generate_motivational_quote_image(
        self,
        quote: str,
        style: str = "modern"
    ) -> Optional[str]:
        """Генерация изображения с мотивационной цитатой"""
        try:
            prompt = f"motivational quote image, text: '{quote}', {style} design, inspirational, typography, beautiful colors"
            
            return await self.generate_image(
                prompt=prompt,
                style="artistic",
                size="1024x1024",
                quality="standard"
            )
        
        except Exception as e:
            logger.error(f"Ошибка генерации изображения с цитатой: {e}")
            return None
    
    async def close(self):
        """Закрытие HTTP клиента"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()