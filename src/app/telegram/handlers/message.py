from os.path import abspath, dirname, join

from aiogram import F, Router, html
from aiogram.types import BufferedInputFile, FSInputFile, Message
from loguru import logger

from app.pdf.pdf_create import create_pdf
from utils.read_excel import read_excel

message_router = Router()


@message_router.message(F.document)
async def document_handler(message: Message) -> None:
    """
    Этот обработчик получает документы формата .xls и .xlsx и передает их на обработку
    :param message:
    :return:
    """
    logger.debug(message.document.mime_type)
    # Проверяем, что файл имеет расширение .xlsx или .xls
    if message.document.mime_type in (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # .xlsx
        "application/vnd.ms-excel",  # .xls (старый формат)
    ) or message.document.file_name.endswith((".xlsx", ".xls")):
        await message.answer("Получен Excel-файл! Обрабатываю...")

        doc = message.document
        response = (
            f"📄 **Информация о файле:**\n"
            f"├ ID файла: `{doc.file_id}`\n"
            f"├ Имя файла: `{doc.file_name}`\n"
            f"├ MIME-тип: `{doc.mime_type}`\n"
            f"├ Размер: `{doc.file_size} байт`\n"
            f"└ Уникальный ID: `{doc.file_unique_id}`"
        )
        logger.info(response)
        await message.answer(response)

        # Получаем файл в бинарном виде для передачи в функцию обработки
        file = await message.bot.get_file(message.document.file_id)
        file_bytes = await message.bot.download_file(file.file_path)

        # Передаем файл в функцию обработки
        res = read_excel(file_bytes)

        # Передаем полученный список в функцию генерации pdf документа со сгенерированными штрихкодами
        res_pdf = create_pdf(res)

        # Создаем анимацию загрузки документа
        await message.bot.send_chat_action(message.chat.id, action="upload_document")

        # Создаем правильный тип BufferedInputFile для aiogram 3
        input_file = BufferedInputFile(res_pdf.getvalue(), filename="codes.pdf")

        await message.answer_document(document=input_file)

        logger.info(res)

    else:
        await message.answer(
            f"Это не Excel-файл.\n"
            f"Отправьте файл с расширением {html.bold('.xlsx')}, {html.bold('.xls')} или {html.bold('.csv')}"
        )


# Пишем обработчик, который ловит сообщение с текстом "Получить файл
@message_router.message(F.text == "Получить шаблонный файл")
async def get_file_handler(message: Message) -> None:
    # определяем путь к файлу
    base_dir = dirname(dirname(dirname(dirname(abspath(__file__)))))
    file_path = join(base_dir, "data", "template_bar_code.xlsx")

    try:
        # Отправляем файл
        file = FSInputFile(file_path)
        await message.answer_document(
            file,
            caption="Вот ваш файл-шаблон!\n"
            "На его основе вы можете заполнить свои данные!",
        )
    except FileNotFoundError:
        await message.answer("Файл не найден, извините!")


@message_router.message()
async def echo_handler(message: Message) -> None:
    """
    Handler will forward receive a message back to the sender

    By default, message handler will handle all message types (like a text, photo, sticker etc.)
    """
    try:
        # Send a copy of the received message
        await message.send_copy(chat_id=message.chat.id)
    except TypeError:
        # But not all the types is supported to be copied so need to handle it
        await message.answer("Nice try!")
