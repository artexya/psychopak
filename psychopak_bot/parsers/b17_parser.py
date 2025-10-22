"""
Парсинг статей с сайта b17.ru (психологический портал)
"""

import logging
import aiohttp
from bs4 import BeautifulSoup
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


async def parse_b17_articles(
    topic: str = "психология",
    limit: int = 5
) -> List[Dict[str, str]]:
    """
    Парсинг статей с b17.ru
    
    Args:
        topic: Тема для поиска
        limit: Максимальное количество статей
    
    Returns:
        Список словарей с информацией о статьях
        [{"title": "...", "link": "...", "preview": "..."}, ...]
    """
    
    url = f"https://www.b17.ru/article/?search={topic}"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                headers={'User-Agent': 'Mozilla/5.0'},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status != 200:
                    logger.error(f"Ошибка доступа к b17.ru: {response.status}")
                    return []
                
                html = await response.text()
                soup = BeautifulSoup(html, 'lxml')
                
                articles = []
                
                # TODO: Адаптировать селекторы под реальную структуру сайта
                # Это примерная структура, нужно проверить на реальном сайте
                
                article_elements = soup.select('.article-item')[:limit]
                
                for article in article_elements:
                    try:
                        title_elem = article.select_one('.article-title')
                        link_elem = article.select_one('a')
                        preview_elem = article.select_one('.article-preview')
                        
                        if title_elem and link_elem:
                            title = title_elem.text.strip()
                            link = link_elem.get('href', '')
                            preview = preview_elem.text.strip() if preview_elem else ""
                            
                            # Добавляем полный URL если нужно
                            if link and not link.startswith('http'):
                                link = f"https://www.b17.ru{link}"
                            
                            articles.append({
                                "title": title,
                                "link": link,
                                "preview": preview
                            })
                    
                    except Exception as e:
                        logger.warning(f"Ошибка парсинга отдельной статьи: {e}")
                        continue
                
                logger.info(f"Спарсено {len(articles)} статей с b17.ru")
                return articles
    
    except aiohttp.ClientError as e:
        logger.error(f"Ошибка соединения с b17.ru: {e}")
        return []
    
    except Exception as e:
        logger.error(f"Неожиданная ошибка при парсинге b17.ru: {e}", exc_info=True)
        return []


async def get_article_content(url: str) -> Optional[str]:
    """
    Получение полного содержания статьи с b17.ru
    
    Args:
        url: URL статьи
    
    Returns:
        Текст статьи или None
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                headers={'User-Agent': 'Mozilla/5.0'},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status != 200:
                    return None
                
                html = await response.text()
                soup = BeautifulSoup(html, 'lxml')
                
                # TODO: Адаптировать селектор под структуру страницы статьи
                content_elem = soup.select_one('.article-content')
                
                if content_elem:
                    # Очистка от лишних тегов
                    for tag in content_elem.find_all(['script', 'style', 'iframe']):
                        tag.decompose()
                    
                    return content_elem.get_text(separator='\n', strip=True)
                
                return None
    
    except Exception as e:
        logger.error(f"Ошибка получения контента статьи: {e}")
        return None


def format_articles_message(articles: List[Dict[str, str]]) -> str:
    """
    Форматирование списка статей для отправки пользователю
    
    Args:
        articles: Список статей
    
    Returns:
        Отформатированное сообщение
    """
    if not articles:
        return "😔 К сожалению, статьи по этой теме не найдены."
    
    message = "📰 <b>Статьи с b17.ru:</b>\n\n"
    
    for i, article in enumerate(articles, 1):
        title = article.get('title', 'Без названия')
        link = article.get('link', '')
        preview = article.get('preview', '')
        
        message += f"{i}. <b>{title}</b>\n"
        
        if preview:
            # Обрезаем превью до 100 символов
            preview_short = preview[:100] + "..." if len(preview) > 100 else preview
            message += f"   <i>{preview_short}</i>\n"
        
        if link:
            message += f"   🔗 <a href='{link}'>Читать далее</a>\n"
        
        message += "\n"
    
    return message


# Дополнительные источники для будущего расширения

async def parse_psychologies_ru() -> List[Dict[str, str]]:
    """
    Парсинг статей с psychologies.ru
    """
    # TODO: Реализовать парсинг psychologies.ru
    pass


async def parse_psychologos_ru() -> List[Dict[str, str]]:
    """
    Парсинг статей с psychologos.ru
    """
    # TODO: Реализовать парсинг psychologos.ru
    pass
