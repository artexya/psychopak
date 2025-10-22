"""
Клиент для работы с Qwen AI API
"""
import asyncio
import json
import time
from typing import Optional, Dict, Any
import httpx
from loguru import logger

from config import settings


class QwenClient:
    """Клиент для работы с Qwen AI API"""
    
    def __init__(self):
        self.api_key = settings.QWEN_API_KEY
        self.api_url = settings.QWEN_API_URL
        self.model = settings.AI_MODEL
        self.max_tokens = settings.AI_MAX_TOKENS
        self.temperature = settings.AI_TEMPERATURE
        
        # HTTP клиент
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
        )
    
    async def generate_response(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> str:
        """Генерация ответа с помощью Qwen AI"""
        try:
            start_time = time.time()
            
            # Параметры запроса
            request_data = {
                "model": self.model,
                "input": {
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                },
                "parameters": {
                    "max_tokens": max_tokens or self.max_tokens,
                    "temperature": temperature or self.temperature,
                    "top_p": 0.8,
                    "repetition_penalty": 1.1
                }
            }
            
            # Отправка запроса
            response = await self.client.post(
                self.api_url,
                json=request_data
            )
            
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                
                # Извлечение ответа
                if "output" in result and "choices" in result["output"]:
                    choices = result["output"]["choices"]
                    if choices and len(choices) > 0:
                        content = choices[0]["message"]["content"]
                        
                        logger.info(f"Qwen ответ получен за {processing_time:.2f}с")
                        return self._clean_response(content)
                
                logger.error(f"Неожиданный формат ответа Qwen: {result}")
                return self._get_fallback_response()
            
            else:
                logger.error(f"Ошибка API Qwen: {response.status_code} - {response.text}")
                return self._get_fallback_response()
        
        except httpx.TimeoutException:
            logger.error("Таймаут при обращении к Qwen API")
            return self._get_fallback_response()
        
        except Exception as e:
            logger.error(f"Ошибка при обращении к Qwen API: {e}")
            return self._get_fallback_response()
    
    async def generate_psychology_advice(
        self,
        user_message: str,
        context: Dict[str, Any] = None
    ) -> str:
        """Генерация психологического совета с учетом контекста"""
        try:
            # Специализированный промпт для психологических советов
            prompt = self._build_psychology_prompt(user_message, context or {})
            
            response = await self.generate_response(
                prompt=prompt,
                temperature=0.7,  # Более консервативная температура для психологических советов
                max_tokens=800
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Ошибка генерации психологического совета: {e}")
            return self._get_fallback_response()
    
    async def generate_motivational_message(
        self,
        user_message: str,
        context: Dict[str, Any] = None
    ) -> str:
        """Генерация мотивационного сообщения"""
        try:
            prompt = self._build_motivation_prompt(user_message, context or {})
            
            response = await self.generate_response(
                prompt=prompt,
                temperature=0.8,  # Более креативная температура для мотивации
                max_tokens=600
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Ошибка генерации мотивационного сообщения: {e}")
            return self._get_fallback_response()
    
    def _build_psychology_prompt(self, user_message: str, context: Dict[str, Any]) -> str:
        """Построение промпта для психологических советов"""
        base_prompt = f"""
Ты - опытный психолог-консультант с 15-летним стажем. Твоя задача - дать профессиональный, 
поддерживающий и практичный психологический совет.

Сообщение пользователя: {user_message}
"""
        
        # Добавление контекста
        if context.get("location"):
            location = context["location"]
            base_prompt += f"\nМестоположение: {location.get('city', 'неизвестно')}, {location.get('country', 'неизвестно')}"
        
        if context.get("weather"):
            weather = context["weather"]
            base_prompt += f"\nПогода: {weather.get('description', 'неизвестно')}, {weather.get('temp', 'неизвестно')}°C"
        
        if context.get("preferences"):
            prefs = context["preferences"]
            tone = prefs.get("ai_tone", "friendly")
            base_prompt += f"\nПредпочтительный тон: {tone}"
        
        base_prompt += """

Требования к ответу:
1. Будь эмпатичным и понимающим
2. Используй профессиональные психологические техники
3. Давай конкретные, практические советы
4. Адаптируй совет под контекст (погода, местоположение, время года)
5. Будь поддерживающим, но честным
6. Используй эмодзи для эмоциональности
7. Длина: 200-500 слов
8. Пиши на русском языке

Ответ:
"""
        
        return base_prompt
    
    def _build_motivation_prompt(self, user_message: str, context: Dict[str, Any]) -> str:
        """Построение промпта для мотивационных сообщений"""
        base_prompt = f"""
Ты - мотивационный коуч и психолог. Твоя задача - вдохновить и мотивировать пользователя.

Сообщение пользователя: {user_message}
"""
        
        # Добавление контекста
        if context.get("location"):
            location = context["location"]
            base_prompt += f"\nМестоположение: {location.get('city', 'неизвестно')}"
        
        if context.get("weather"):
            weather = context["weather"]
            base_prompt += f"\nПогода: {weather.get('description', 'неизвестно')}"
        
        base_prompt += """

Требования к ответу:
1. Будь вдохновляющим и позитивным
2. Используй метафоры и образы
3. Давай конкретные шаги к действию
4. Адаптируй под контекст (погода, сезон)
5. Используй эмодзи и восклицательные знаки
6. Длина: 150-400 слов
7. Пиши на русском языке

Ответ:
"""
        
        return base_prompt
    
    def _clean_response(self, response: str) -> str:
        """Очистка ответа от лишних символов"""
        if not response:
            return self._get_fallback_response()
        
        # Удаление лишних пробелов и переносов
        response = response.strip()
        
        # Удаление возможных артефактов API
        if response.startswith("Ответ:"):
            response = response[6:].strip()
        
        if response.startswith("```"):
            response = response[3:].strip()
        
        if response.endswith("```"):
            response = response[:-3].strip()
        
        return response
    
    def _get_fallback_response(self) -> str:
        """Резервный ответ при ошибках"""
        fallback_responses = [
            "Извините, в данный момент у меня технические трудности. Попробуйте еще раз через несколько минут.",
            "К сожалению, произошла ошибка при обработке вашего запроса. Пожалуйста, попробуйте еще раз.",
            "Сейчас у меня проблемы с подключением к AI-сервису. Попробуйте позже.",
            "Извините за неудобства. Техническая поддержка уже работает над решением проблемы."
        ]
        
        import random
        return random.choice(fallback_responses)
    
    async def close(self):
        """Закрытие HTTP клиента"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()