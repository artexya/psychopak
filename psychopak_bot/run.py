#!/usr/bin/env python3
"""
Скрипт для запуска телеграм-бота Psychopak
"""
import asyncio
import sys
import os
from pathlib import Path

# Добавление корневой директории в путь
sys.path.insert(0, str(Path(__file__).parent))

from main import main
from loguru import logger


if __name__ == "__main__":
    try:
        logger.info("Запуск бота Psychopak...")
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)