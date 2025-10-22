"""
API для получения информации о погоде
"""
import asyncio
from typing import Optional, Dict, Any
import httpx
from loguru import logger

from config import settings


class WeatherAPI:
    """API для работы с погодными данными"""
    
    def __init__(self):
        self.api_key = settings.WEATHER_API_KEY
        self.api_url = settings.WEATHER_API_URL
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_weather_info(
        self, 
        latitude: float, 
        longitude: float
    ) -> Dict[str, Any]:
        """Получение информации о погоде по координатам"""
        try:
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.api_key,
                "units": "metric",
                "lang": "ru"
            }
            
            response = await self.client.get(self.api_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                # Извлечение погодных данных
                weather_info = {
                    "temp": round(data["main"]["temp"]),
                    "feels_like": round(data["main"]["feels_like"]),
                    "humidity": data["main"]["humidity"],
                    "pressure": data["main"]["pressure"],
                    "description": data["weather"][0]["description"],
                    "main": data["weather"][0]["main"],
                    "wind_speed": data.get("wind", {}).get("speed", 0),
                    "cloudiness": data.get("clouds", {}).get("all", 0),
                    "visibility": data.get("visibility", 0),
                    "city": data.get("name", "Неизвестно"),
                    "country": data.get("sys", {}).get("country", ""),
                    "sunrise": data.get("sys", {}).get("sunrise"),
                    "sunset": data.get("sys", {}).get("sunset")
                }
                
                logger.info(f"Погодные данные получены для {weather_info['city']}: {weather_info['temp']}°C")
                return weather_info
            
            else:
                logger.error(f"Ошибка получения погоды: {response.status_code}")
                return self._get_default_weather_info()
        
        except Exception as e:
            logger.error(f"Ошибка при получении погоды: {e}")
            return self._get_default_weather_info()
    
    def _get_default_weather_info(self) -> Dict[str, Any]:
        """Погодные данные по умолчанию"""
        return {
            "temp": 20,
            "feels_like": 20,
            "humidity": 50,
            "pressure": 1013,
            "description": "неизвестно",
            "main": "Clear",
            "wind_speed": 0,
            "cloudiness": 0,
            "visibility": 10000,
            "city": "Неизвестно",
            "country": "",
            "sunrise": None,
            "sunset": None
        }
    
    def get_weather_emoji(self, weather_main: str) -> str:
        """Получение эмодзи для погодных условий"""
        weather_emojis = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧️",
            "Drizzle": "🌦️",
            "Thunderstorm": "⛈️",
            "Snow": "❄️",
            "Mist": "🌫️",
            "Fog": "🌫️",
            "Haze": "🌫️",
            "Dust": "🌪️",
            "Sand": "🌪️",
            "Ash": "🌋",
            "Squall": "💨",
            "Tornado": "🌪️"
        }
        
        return weather_emojis.get(weather_main, "🌤️")
    
    def get_temperature_description(self, temp: int) -> str:
        """Получение описания температуры"""
        if temp < -20:
            return "очень холодно"
        elif temp < -10:
            return "холодно"
        elif temp < 0:
            return "прохладно"
        elif temp < 10:
            return "свежо"
        elif temp < 20:
            return "умеренно"
        elif temp < 30:
            return "тепло"
        elif temp < 35:
            return "жарко"
        else:
            return "очень жарко"
    
    def get_weather_advice(self, weather_info: Dict[str, Any]) -> str:
        """Получение совета на основе погодных условий"""
        temp = weather_info.get("temp", 20)
        description = weather_info.get("description", "").lower()
        main = weather_info.get("main", "")
        
        advice = ""
        
        # Советы на основе температуры
        if temp < 0:
            advice += "❄️ В такую холодную погоду важно заботиться о своем эмоциональном тепле. "
            advice += "Проводите время с близкими, пейте горячие напитки и не забывайте о физической активности.\n"
        elif temp > 30:
            advice += "☀️ В жаркую погоду важно сохранять спокойствие и не перегреваться эмоционально. "
            advice += "Пейте больше воды, избегайте стрессовых ситуаций и найдите прохладное место для отдыха.\n"
        
        # Советы на основе погодных условий
        if main == "Rain":
            advice += "🌧️ Дождливая погода может влиять на настроение. "
            advice += "Используйте это время для саморефлексии, чтения или медитации. "
            advice += "Помните, что после дождя всегда появляется радуга!\n"
        elif main == "Clear":
            advice += "☀️ Солнечная погода - отличное время для новых начинаний! "
            advice += "Выйдите на прогулку, займитесь спортом или просто насладитесь природой.\n"
        elif main == "Clouds":
            advice += "☁️ Облачная погода создает спокойную атмосферу. "
            advice += "Это идеальное время для планирования и размышлений о будущем.\n"
        
        return advice.strip()
    
    def format_weather_string(self, weather_info: Dict[str, Any]) -> str:
        """Форматирование погодной информации в строку"""
        temp = weather_info.get("temp", 0)
        description = weather_info.get("description", "неизвестно")
        emoji = self.get_weather_emoji(weather_info.get("main", ""))
        
        return f"{emoji} {description.capitalize()}, {temp}°C"
    
    async def close(self):
        """Закрытие HTTP клиента"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Глобальный экземпляр
weather_api = WeatherAPI()


# Функции для удобства использования
async def get_weather_info(latitude: float, longitude: float) -> Dict[str, Any]:
    """Получение информации о погоде"""
    async with WeatherAPI() as api:
        return await api.get_weather_info(latitude, longitude)


def get_weather_emoji(weather_main: str) -> str:
    """Получение эмодзи для погоды"""
    return weather_api.get_weather_emoji(weather_main)


def get_weather_advice(weather_info: Dict[str, Any]) -> str:
    """Получение совета на основе погоды"""
    return weather_api.get_weather_advice(weather_info)