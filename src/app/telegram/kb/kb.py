# Создаем клавиатуру с одной кнопкой
from aiogram import types

# Одна кнопка, занимает всю ширину
keyboard = types.ReplyKeyboardMarkup(
    keyboard=[[types.KeyboardButton(text="Получить шаблонный файл")]],
    resize_keyboard=True,
)
