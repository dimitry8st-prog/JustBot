"""Точка входа Telegram-бота LegalBot."""
from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv
from utils.logger import setup_logging

from bot.handlers.common import router as common_router
from bot.handlers.pdf_handler import router as pdf_router
from bot.health import start_health_server, stop_health_server

load_dotenv()

try:
    from config import (
        APP_VERSION,
        BOT_TOKEN,
        CHROMA_PATH,
        GIGACHAT_CREDENTIALS,
        LOG_LEVEL,
        POSTGRES_URL,
    )
except ImportError:
    import os

    APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
    CHROMA_PATH = os.getenv("CHROMA_PATH", "./db/chroma")
    POSTGRES_URL = os.getenv("POSTGRES_URL")

logger = logging.getLogger(__name__)


def _log_startup_config() -> None:
    """Пишет в лог версию и безопасный срез конфигурации (без секретов)."""
    logger.info(
        "legalbot_start version=%s gigachat_configured=%s chroma_path=%s log_level=%s",
        APP_VERSION,
        bool(GIGACHAT_CREDENTIALS),
        CHROMA_PATH,
        LOG_LEVEL,
    )
    if POSTGRES_URL:
        logger.warning(
            "POSTGRES_URL is set but no persistence layer is implemented; "
            "metadata/audit storage is not used in this version"
        )


async def _run_bot() -> None:
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN не задан. Укажите его в .env или переменной окружения.")
        sys.exit(1)

    await start_health_server()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(common_router)
    dp.include_router(pdf_router)

    logger.info("LegalBot polling started")
    try:
        await dp.start_polling(bot, handle_signals=True)
    finally:
        await stop_health_server()
        await bot.session.close()
        logger.info("LegalBot stopped")


def main() -> None:
    setup_logging()
    _log_startup_config()
    try:
        asyncio.run(_run_bot())
    except KeyboardInterrupt:
        logger.info("shutdown_keyboard_interrupt")


if __name__ == "__main__":
    main()
