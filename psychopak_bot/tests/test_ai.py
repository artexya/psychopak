"""
Тесты для AI клиентов
"""
import pytest
from unittest.mock import AsyncMock, patch
import httpx

from ai.qwen_client import QwenClient
from ai.image_generator import ImageGenerator


@pytest.fixture
def qwen_client():
    """Фикстура для Qwen клиента"""
    return QwenClient()


@pytest.fixture
def image_generator():
    """Фикстура для генератора изображений"""
    return ImageGenerator()


@pytest.mark.asyncio
async def test_qwen_generate_response(qwen_client):
    """Тест генерации ответа Qwen"""
    # Мок HTTP ответа
    mock_response = {
        "output": {
            "choices": [
                {
                    "message": {
                        "content": "Это тестовый ответ от Qwen AI"
                    }
                }
            ]
        }
    }
    
    with patch.object(qwen_client.client, 'post') as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response
        
        response = await qwen_client.generate_response("Тестовый промпт")
        
        assert response == "Это тестовый ответ от Qwen AI"
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_qwen_generate_psychology_advice(qwen_client):
    """Тест генерации психологического совета"""
    mock_response = {
        "output": {
            "choices": [
                {
                    "message": {
                        "content": "Это психологический совет"
                    }
                }
            ]
        }
    }
    
    with patch.object(qwen_client.client, 'post') as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response
        
        response = await qwen_client.generate_psychology_advice(
            "У меня стресс",
            {"location": {"city": "Москва"}}
        )
        
        assert "психологический совет" in response
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_qwen_error_handling(qwen_client):
    """Тест обработки ошибок Qwen"""
    with patch.object(qwen_client.client, 'post') as mock_post:
        mock_post.return_value.status_code = 500
        mock_post.return_value.text = "Internal Server Error"
        
        response = await qwen_client.generate_response("Тестовый промпт")
        
        assert "ошибка" in response.lower() or "error" in response.lower()


@pytest.mark.asyncio
async def test_image_generator_generate_image(image_generator):
    """Тест генерации изображения"""
    mock_response = {
        "data": [
            {
                "url": "https://example.com/image.jpg"
            }
        ]
    }
    
    with patch.object(image_generator.client, 'post') as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response
        
        image_url = await image_generator.generate_image("Тестовый промпт")
        
        assert image_url == "https://example.com/image.jpg"
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_image_generator_psychology_image(image_generator):
    """Тест генерации психологического изображения"""
    mock_response = {
        "data": [
            {
                "url": "https://example.com/psychology_image.jpg"
            }
        ]
    }
    
    with patch.object(image_generator.client, 'post') as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response
        
        image_url = await image_generator.generate_psychology_image(
            "У меня стресс",
            {"location": {"city": "Москва"}}
        )
        
        assert image_url == "https://example.com/psychology_image.jpg"
        mock_post.assert_called_once()


def test_analyze_message_for_image_type(image_generator):
    """Тест анализа сообщения для определения типа изображения"""
    # Тест разных типов сообщений
    assert image_generator._analyze_message_for_image_type("У меня стресс") == "calming"
    assert image_generator._analyze_message_for_image_type("Нужна мотивация") == "motivational"
    assert image_generator._analyze_message_for_image_type("Проблемы в отношениях") == "warm"
    assert image_generator._analyze_message_for_image_type("Работа не клеится") == "professional"
    assert image_generator._analyze_message_for_image_type("Хочу на природу") == "nature"
    assert image_generator._analyze_message_for_image_type("Как дела?") == "general"


def test_enhance_prompt(image_generator):
    """Тест улучшения промпта"""
    prompt = "Мотивация"
    enhanced = image_generator._enhance_prompt(prompt, "artistic")
    
    assert "Мотивация" in enhanced
    assert "artistic style" in enhanced
    assert "high resolution" in enhanced


def test_get_weather_emoji():
    """Тест получения эмодзи для погоды"""
    from utils.weather_api import get_weather_emoji
    
    assert get_weather_emoji("Clear") == "☀️"
    assert get_weather_emoji("Rain") == "🌧️"
    assert get_weather_emoji("Clouds") == "☁️"
    assert get_weather_emoji("Snow") == "❄️"
    assert get_weather_emoji("Unknown") == "🌤️"


def test_get_temperature_description():
    """Тест описания температуры"""
    from utils.weather_api import WeatherAPI
    
    api = WeatherAPI()
    
    assert "очень холодно" in api.get_temperature_description(-25)
    assert "холодно" in api.get_temperature_description(-15)
    assert "прохладно" in api.get_temperature_description(-5)
    assert "свежо" in api.get_temperature_description(5)
    assert "умеренно" in api.get_temperature_description(15)
    assert "тепло" in api.get_temperature_description(25)
    assert "жарко" in api.get_temperature_description(32)
    assert "очень жарко" in api.get_temperature_description(40)