"""
Парсинг русской Википедии
"""

import logging
import wikipedia
from typing import Optional, List

logger = logging.getLogger(__name__)

# Установка русского языка
wikipedia.set_lang("ru")


async def search_wikipedia(
    query: str,
    sentences: int = 3,
    auto_suggest: bool = True
) -> Optional[str]:
    """
    Поиск информации в русской Википедии
    
    Args:
        query: Поисковый запрос
        sentences: Количество предложений для возврата
        auto_suggest: Использовать автоподстановку
    
    Returns:
        Краткое содержание статьи или None
    """
    try:
        summary = wikipedia.summary(
            query,
            sentences=sentences,
            auto_suggest=auto_suggest
        )
        
        formatted_summary = (
            f"📚 <b>Из Википедии:</b>\n\n"
            f"{summary}\n\n"
            f"<i>Источник: Русская Википедия</i>"
        )
        
        logger.info(f"Найдена статья в Википедии: {query}")
        return formatted_summary
    
    except wikipedia.exceptions.DisambiguationError as e:
        # Если несколько вариантов, берём первый
        try:
            summary = wikipedia.summary(e.options[0], sentences=sentences)
            formatted_summary = (
                f"📚 <b>Из Википедии ({e.options[0]}):</b>\n\n"
                f"{summary}\n\n"
                f"<i>Другие варианты: {', '.join(e.options[1:4])}</i>"
            )
            logger.info(f"Найдено несколько вариантов, выбран: {e.options[0]}")
            return formatted_summary
        except Exception as inner_e:
            logger.error(f"Ошибка при обработке вариантов: {inner_e}")
            return None
    
    except wikipedia.exceptions.PageError:
        logger.warning(f"Страница не найдена в Википедии: {query}")
        return None
    
    except Exception as e:
        logger.error(f"Ошибка при поиске в Википедии: {e}", exc_info=True)
        return None


async def get_wikipedia_page(title: str) -> Optional[str]:
    """
    Получение полного текста статьи Википедии
    
    Args:
        title: Название статьи
    
    Returns:
        Полный текст статьи или None
    """
    try:
        page = wikipedia.page(title)
        return page.content
    except Exception as e:
        logger.error(f"Ошибка получения страницы Википедии: {e}")
        return None


async def search_wikipedia_titles(query: str, results: int = 5) -> List[str]:
    """
    Поиск заголовков статей в Википедии
    
    Args:
        query: Поисковый запрос
        results: Количество результатов
    
    Returns:
        Список заголовков статей
    """
    try:
        titles = wikipedia.search(query, results=results)
        logger.info(f"Найдено {len(titles)} статей по запросу: {query}")
        return titles
    except Exception as e:
        logger.error(f"Ошибка поиска заголовков: {e}")
        return []


async def get_random_psychology_article() -> Optional[str]:
    """
    Получение случайной статьи по психологии
    
    Returns:
        Краткое содержание случайной статьи
    """
    psychology_topics = [
        "Психология",
        "Когнитивная психология",
        "Эмоции",
        "Мотивация",
        "Стресс",
        "Депрессия",
        "Тревожность",
        "Самооценка",
        "Медитация",
        "Осознанность",
    ]
    
    import random
    topic = random.choice(psychology_topics)
    
    return await search_wikipedia(topic, sentences=2)
