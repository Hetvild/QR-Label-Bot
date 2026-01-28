from aiogram import Router, html
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.telegram.kb.kb import keyboard

command_router = Router()


@command_router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    Этот обработчик выводит приветствие при старте бота
    """
    text = (
        f"Привет, {html.bold(message.from_user.full_name)}!\n"
        f"Я бот, который создает коды маркировки для товаров из файла Excel.\n"
        f"Я принимаю файлы формата {html.bold('.xls')} и {html.bold('.xlsx')}.\n"
        f"В ответ я верну вам {html.bold('PDF')}-файл с сформированными кодами, которые вы сможете распечатать.\n"
    )
    await message.answer(text, reply_markup=keyboard)
