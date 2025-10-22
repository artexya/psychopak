"""
Тесты для обработчиков бота
"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from aiogram.types import Message, User, Chat, Location

from handlers.start import cmd_start
from handlers.message_handler import handle_text_message
from handlers.location_handler import handle_location


@pytest.fixture
def mock_message():
    """Мок сообщения для тестов"""
    user = User(
        id=123456789,
        is_bot=False,
        first_name="Test",
        username="testuser"
    )
    
    chat = Chat(
        id=123456789,
        type="private"
    )
    
    message = Message(
        message_id=1,
        date=1234567890,
        chat=chat,
        from_user=user,
        text="Test message"
    )
    
    return message


@pytest.fixture
def mock_location_message():
    """Мок сообщения с геолокацией"""
    user = User(
        id=123456789,
        is_bot=False,
        first_name="Test",
        username="testuser"
    )
    
    chat = Chat(
        id=123456789,
        type="private"
    )
    
    location = Location(
        latitude=55.7558,
        longitude=37.6176,
        horizontal_accuracy=10.0
    )
    
    message = Message(
        message_id=1,
        date=1234567890,
        chat=chat,
        from_user=user,
        location=location
    )
    
    return message


@pytest.mark.asyncio
async def test_cmd_start(mock_message):
    """Тест команды /start"""
    # Мок состояния
    state = AsyncMock()
    state.clear = AsyncMock()
    
    # Мок ответа
    mock_message.answer = AsyncMock()
    
    # Выполнение теста
    await cmd_start(mock_message, state)
    
    # Проверки
    assert mock_message.answer.called
    state.clear.assert_called_once()


@pytest.mark.asyncio
async def test_handle_text_message(mock_message):
    """Тест обработки текстового сообщения"""
    # Мок состояния
    state = AsyncMock()
    state.get_state = AsyncMock(return_value="waiting_for_message")
    state.set_state = AsyncMock()
    
    # Мок ответов
    mock_message.answer = AsyncMock()
    mock_message.answer.return_value.delete = AsyncMock()
    
    # Выполнение теста
    await handle_text_message(mock_message, state)
    
    # Проверки
    assert mock_message.answer.called


@pytest.mark.asyncio
async def test_handle_location(mock_location_message):
    """Тест обработки геолокации"""
    # Мок состояния
    state = AsyncMock()
    state.set_state = AsyncMock()
    
    # Мок ответа
    mock_location_message.answer = AsyncMock()
    
    # Выполнение теста
    await handle_location(mock_location_message, state)
    
    # Проверки
    assert mock_location_message.answer.called
    state.set_state.assert_called_once_with("waiting_for_message")


def test_build_personalized_message():
    """Тест построения персонализированного сообщения"""
    from handlers.location_handler import build_personalized_message
    
    location_info = {
        "city": "Москва",
        "country": "Россия"
    }
    
    weather_info = {
        "description": "ясно",
        "temp": 20
    }
    
    message = build_personalized_message(location_info, weather_info)
    
    assert "Москва" in message
    assert "Россия" in message
    assert "20°C" in message


def test_should_generate_image():
    """Тест определения необходимости генерации изображения"""
    from handlers.message_handler import should_generate_image
    
    # Сообщения, для которых нужно генерировать изображение
    assert should_generate_image("Мне нужна мотивация")
    assert should_generate_image("У меня стресс")
    assert should_generate_image("Проблемы в отношениях")
    
    # Сообщения, для которых не нужно генерировать изображение
    assert not should_generate_image("Как дела?")
    assert not should_generate_image("Спасибо")