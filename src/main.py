import asyncio
import logging
import os
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv
from loguru import logger

load_dotenv()


def setup_dispatcher() -> Dispatcher:
    """
    Создает и настраивает новый диспетчер с роутерами.

    :return: Dispatcher
    """
    from app.telegram.handlers.command import command_router
    from app.telegram.handlers.message import message_router

    dp = Dispatcher()
    dp.include_routers(command_router, message_router)

    return dp


def get_bot_token() -> str:
    """
    Получает токен бота из переменных окружения.
    :return: Str - токен бота
    """
    token = os.getenv("BOT_TOKEN")
    if not token or token.strip() == "":
        raise ValueError("Не указан токен бота...")
    return token


async def start_bot() -> None:
    dp = setup_dispatcher()
    bot = Bot(
        token=get_bot_token(), default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    try:
        await dp.start_polling(bot)

    finally:
        await bot.session.close()


def run_main():
    try:
        logging.basicConfig(level=logging.INFO, stream=sys.stdout)
        asyncio.run(start_bot())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_main()
