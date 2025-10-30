from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

start_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Заказать печать изображения по необходимому шаблону', callback_data='create_order')]
])

confirm_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✏️ Изменить", callback_data="edit")],
    [InlineKeyboardButton(text="✅ Всё устраивает", callback_data="confirm")]
])
