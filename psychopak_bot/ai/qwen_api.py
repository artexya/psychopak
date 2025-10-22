"""
Интеграция с Qwen AI API
"""

import logging
import aiohttp
from typing import Optional
from config import QWEN_API_KEY, QWEN_API_URL

logger = logging.getLogger(__name__)


class QwenAI:
    """
    Класс для взаимодействия с Qwen AI API
    """
    
    def __init__(self):
        self.api_key = QWEN_API_KEY
        self.api_url = QWEN_API_URL
        
        if not self.api_key:
            logger.warning("⚠️  QWEN_API_KEY не установлен!")
    
    async def generate_response(
        self,
        prompt: str,
        context: Optional[str] = None,
        tone: str = "friendly",
        max_tokens: int = 1000
    ) -> str:
        """
        Генерация ответа от Qwen AI
        
        Args:
            prompt: Запрос пользователя
            context: Дополнительный контекст (геолокация, история и т.д.)
            tone: Тон ответа (friendly/serious/humorous)
            max_tokens: Максимальная длина ответа
        
        Returns:
            Текст ответа от AI
        """
        
        if not self.api_key:
            return (
                "⚠️ AI функция недоступна. Пожалуйста, настройте QWEN_API_KEY в файле .env\n\n"
                "Вы можете получить ключ на: https://dashscope.aliyun.com/"
            )
        
        system_prompt = self._build_system_prompt(tone)
        full_prompt = self._build_full_prompt(prompt, context)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": "qwen-turbo",  # Или другая модель Qwen
            "input": {
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ]
            },
            "parameters": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": max_tokens,
            }
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        logger.info("✅ Ответ от Qwen AI получен")
                        
                        # Парсинг ответа (формат может отличаться)
                        # Адаптируйте под реальный формат API
                        try:
                            ai_response = data['output']['text']
                            return ai_response
                        except KeyError:
                            logger.error(f"Неожиданный формат ответа: {data}")
                            return "Извините, получен некорректный ответ от AI."
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка API ({response.status}): {error_text}")
                        return f"😔 Извините, произошла ошибка при обращении к AI (код {response.status})."
        
        except aiohttp.ClientError as e:
            logger.error(f"Ошибка соединения с Qwen API: {e}")
            return "😔 Не удалось связаться с AI. Проверьте подключение к интернету."
        
        except Exception as e:
            logger.error(f"Неожиданная ошибка в Qwen API: {e}", exc_info=True)
            return "😔 Произошла непредвиденная ошибка. Пожалуйста, попробуйте позже."
    
    def _build_system_prompt(self, tone: str) -> str:
        """
        Построение системного промпта в зависимости от тона
        """
        base_prompt = (
            "Ты — профессиональный психолог-консультант с многолетним опытом. "
            "Твоя задача — давать развёрнутые, эмпатичные и действительно полезные советы. "
            "Используй научно обоснованные методы психологии, но объясняй простым и понятным языком. "
            "Будь поддерживающим и вселяй надежду. "
            "Если вопрос требует профессионального вмешательства, порекомендуй обратиться к специалисту. "
        )
        
        tone_prompts = {
            "friendly": (
                "Общайся дружелюбно и тепло, как хороший друг. "
                "Используй эмодзи умеренно для создания позитивной атмосферы."
            ),
            "serious": (
                "Будь серьёзным и профессиональным. "
                "Избегай излишней эмоциональности, фокусируйся на фактах и методах."
            ),
            "humorous": (
                "Добавляй лёгкий, мягкий юмор там, где это уместно, "
                "но всегда оставайся профессиональным и тактичным. "
                "Юмор не должен обесценивать проблему пользователя."
            )
        }
        
        return base_prompt + tone_prompts.get(tone, tone_prompts["friendly"])
    
    def _build_full_prompt(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Построение полного промпта с контекстом
        """
        full_prompt = ""
        
        if context:
            full_prompt += f"Контекст:\n{context}\n\n"
        
        full_prompt += f"Вопрос пользователя:\n{prompt}"
        
        return full_prompt
    
    async def analyze_mood(self, text: str) -> dict:
        """
        Анализ настроения пользователя по тексту
        
        Returns:
            dict: {"mood": "positive/neutral/negative", "score": 0.0-1.0}
        """
        # TODO: Реализовать анализ настроения через Qwen
        return {"mood": "neutral", "score": 0.5}
    
    async def generate_motivation(self) -> str:
        """
        Генерация мотивационной цитаты
        """
        prompt = "Создай короткую мотивационную цитату на русском языке (2-3 предложения) на тему саморазвития или преодоления трудностей."
        
        return await self.generate_response(
            prompt=prompt,
            tone="friendly",
            max_tokens=200
        )
    
    async def generate_advice(self, topic: Optional[str] = None) -> str:
        """
        Генерация психологического совета дня
        """
        base_prompt = "Дай один практический психологический совет на день"
        
        if topic:
            prompt = f"{base_prompt} на тему: {topic}"
        else:
            prompt = f"{base_prompt} (выбери актуальную тему сам)"
        
        return await self.generate_response(
            prompt=prompt,
            tone="friendly",
            max_tokens=400
        )
