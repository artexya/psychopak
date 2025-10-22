"""
Генерация изображений с помощью AI
"""

import logging
import aiohttp
import base64
from typing import Optional
from config import IMAGE_API_KEY, IMAGE_API_URL, ENABLE_IMAGE_GENERATION

logger = logging.getLogger(__name__)


class ImageGenerator:
    """
    Класс для генерации изображений
    Поддержка Stable Diffusion, Kandinsky и других API
    """
    
    def __init__(self):
        self.api_key = IMAGE_API_KEY
        self.api_url = IMAGE_API_URL
        self.enabled = ENABLE_IMAGE_GENERATION
        
        if self.enabled and not self.api_key:
            logger.warning("⚠️  IMAGE_API_KEY не установлен, генерация изображений отключена")
            self.enabled = False
    
    async def generate_image(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 512,
    ) -> Optional[bytes]:
        """
        Генерация изображения по текстовому описанию
        
        Args:
            prompt: Описание изображения
            negative_prompt: Что НЕ должно быть на изображении
            width: Ширина изображения
            height: Высота изображения
        
        Returns:
            Байты изображения или None при ошибке
        """
        
        if not self.enabled:
            logger.warning("Генерация изображений отключена")
            return None
        
        # Добавляем стиль бота к промпту
        enhanced_prompt = self._enhance_prompt(prompt)
        default_negative = "blurry, low quality, distorted, ugly, bad anatomy"
        full_negative = f"{negative_prompt}, {default_negative}" if negative_prompt else default_negative
        
        # Пример для Stable Diffusion API
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "text_prompts": [
                {
                    "text": enhanced_prompt,
                    "weight": 1
                },
                {
                    "text": full_negative,
                    "weight": -1
                }
            ],
            "cfg_scale": 7,
            "height": height,
            "width": width,
            "samples": 1,
            "steps": 30,
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        logger.info("✅ Изображение сгенерировано")
                        
                        # Парсинг ответа (формат зависит от API)
                        # Пример для Stable Diffusion:
                        try:
                            base64_image = data['artifacts'][0]['base64']
                            image_bytes = base64.b64decode(base64_image)
                            return image_bytes
                        except KeyError:
                            logger.error(f"Неожиданный формат ответа: {data}")
                            return None
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка API генерации изображений ({response.status}): {error_text}")
                        return None
        
        except Exception as e:
            logger.error(f"Ошибка при генерации изображения: {e}", exc_info=True)
            return None
    
    def _enhance_prompt(self, prompt: str) -> str:
        """
        Улучшение промпта с учётом стиля бота
        """
        # Добавляем неоновые цвета и современный стиль
        style_additions = (
            "neon colors, ultra violet #9D00FF, neon blue #00F5FF, "
            "ultra orange #FF6F00, modern art, digital art, high quality, "
            "detailed, professional"
        )
        
        return f"{prompt}, {style_additions}"
    
    async def generate_motivation_image(self, text: str) -> Optional[bytes]:
        """
        Генерация мотивационного изображения
        """
        prompt = (
            f"Motivational poster with text '{text[:100]}', "
            f"inspiring, uplifting, positive energy, gradient background"
        )
        
        return await self.generate_image(prompt)
    
    async def generate_mood_image(self, mood: str) -> Optional[bytes]:
        """
        Генерация изображения в зависимости от настроения
        
        Args:
            mood: positive, neutral, negative
        """
        mood_prompts = {
            "positive": "Joyful abstract art, bright colors, happiness, energy, sunshine",
            "neutral": "Calm abstract art, balanced colors, serenity, meditation, peace",
            "negative": "Calming abstract art, soothing colors, comfort, hope, gentle light"
        }
        
        prompt = mood_prompts.get(mood, mood_prompts["neutral"])
        
        return await self.generate_image(prompt)


# Альтернативные бесплатные генераторы (заглушки)

class KandinskyGenerator:
    """
    Интеграция с Kandinsky (Russian AI)
    """
    # TODO: Реализовать через API Kandinsky
    pass


class LocalStableDiffusion:
    """
    Локальная генерация через Stable Diffusion (требует GPU)
    """
    # TODO: Реализовать через diffusers library
    pass
