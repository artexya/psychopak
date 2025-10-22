"""
Утилиты для работы с геолокацией
"""
import asyncio
from typing import Optional, Dict, Any
import httpx
from loguru import logger

from config import settings


class LocationUtils:
    """Утилиты для работы с геолокацией"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_location_info(
        self, 
        latitude: float, 
        longitude: float
    ) -> Dict[str, Any]:
        """Получение информации о местоположении по координатам"""
        try:
            # Используем Nominatim API (OpenStreetMap) для получения информации о местоположении
            url = "https://nominatim.openstreetmap.org/reverse"
            params = {
                "lat": latitude,
                "lon": longitude,
                "format": "json",
                "addressdetails": 1,
                "accept-language": "ru,en"
            }
            
            response = await self.client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                # Извлечение информации о местоположении
                address = data.get("address", {})
                
                location_info = {
                    "country": address.get("country", ""),
                    "country_code": address.get("country_code", ""),
                    "city": address.get("city") or address.get("town") or address.get("village", ""),
                    "region": address.get("state") or address.get("region", ""),
                    "postcode": address.get("postcode", ""),
                    "display_name": data.get("display_name", ""),
                    "timezone": self._get_timezone_from_coords(latitude, longitude)
                }
                
                logger.info(f"Информация о местоположении получена: {location_info.get('city', 'неизвестно')}")
                return location_info
            
            else:
                logger.error(f"Ошибка получения информации о местоположении: {response.status_code}")
                return self._get_default_location_info()
        
        except Exception as e:
            logger.error(f"Ошибка при получении информации о местоположении: {e}")
            return self._get_default_location_info()
    
    def _get_timezone_from_coords(self, latitude: float, longitude: float) -> str:
        """Получение часового пояса по координатам (упрощенная версия)"""
        # Упрощенная логика определения часового пояса
        # В реальном проекте лучше использовать специализированную библиотеку
        
        if 35 <= latitude <= 70 and 20 <= longitude <= 180:  # Россия
            if longitude < 40:
                return "Europe/Moscow"
            elif longitude < 60:
                return "Asia/Yekaterinburg"
            elif longitude < 100:
                return "Asia/Novosibirsk"
            elif longitude < 120:
                return "Asia/Krasnoyarsk"
            elif longitude < 140:
                return "Asia/Irkutsk"
            elif longitude < 160:
                return "Asia/Yakutsk"
            else:
                return "Asia/Vladivostok"
        elif 40 <= latitude <= 70 and -10 <= longitude <= 40:  # Европа
            return "Europe/London"
        elif 25 <= latitude <= 50 and -125 <= longitude <= -65:  # США
            return "America/New_York"
        else:
            return "UTC"
    
    def _get_default_location_info(self) -> Dict[str, Any]:
        """Информация о местоположении по умолчанию"""
        return {
            "country": "Неизвестно",
            "country_code": "",
            "city": "Неизвестно",
            "region": "",
            "postcode": "",
            "display_name": "Неизвестное местоположение",
            "timezone": "UTC"
        }
    
    async def get_city_by_coords(
        self, 
        latitude: float, 
        longitude: float
    ) -> Optional[str]:
        """Получение названия города по координатам"""
        try:
            location_info = await self.get_location_info(latitude, longitude)
            return location_info.get("city")
        except Exception as e:
            logger.error(f"Ошибка получения города: {e}")
            return None
    
    async def get_country_by_coords(
        self, 
        latitude: float, 
        longitude: float
    ) -> Optional[str]:
        """Получение названия страны по координатам"""
        try:
            location_info = await self.get_location_info(latitude, longitude)
            return location_info.get("country")
        except Exception as e:
            logger.error(f"Ошибка получения страны: {e}")
            return None
    
    def format_location_string(self, location_info: Dict[str, Any]) -> str:
        """Форматирование информации о местоположении в строку"""
        parts = []
        
        if location_info.get("city"):
            parts.append(location_info["city"])
        
        if location_info.get("region"):
            parts.append(location_info["region"])
        
        if location_info.get("country"):
            parts.append(location_info["country"])
        
        return ", ".join(parts) if parts else "Неизвестное местоположение"
    
    async def close(self):
        """Закрытие HTTP клиента"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Глобальный экземпляр
location_utils = LocationUtils()


# Функции для удобства использования
async def get_location_info(latitude: float, longitude: float) -> Dict[str, Any]:
    """Получение информации о местоположении"""
    async with LocationUtils() as utils:
        return await utils.get_location_info(latitude, longitude)


async def get_city_by_coords(latitude: float, longitude: float) -> Optional[str]:
    """Получение города по координатам"""
    async with LocationUtils() as utils:
        return await utils.get_city_by_coords(latitude, longitude)


async def get_country_by_coords(latitude: float, longitude: float) -> Optional[str]:
    """Получение страны по координатам"""
    async with LocationUtils() as utils:
        return await utils.get_country_by_coords(latitude, longitude)