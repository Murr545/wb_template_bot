import math

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

items_amount = 5


def get_editable_elements(elements):
    result = []
    for e in elements:
        if e.get("type") == "group":
            result.extend(get_editable_elements(e.get("elements", [])))
        elif e.get("editable"):
            result.append(e)
    return result


def get_edit_buttons(template, page=0):
    editable_elements = get_editable_elements(template)
    total_pages = math.ceil(len(editable_elements) / items_amount)

    start = page * items_amount
    end = start + items_amount
    page_elements = editable_elements[start:end]

    keyboard = [
        [InlineKeyboardButton(text=e["display_name"], callback_data=f"edit_{e['name']}")]
        for e in page_elements
    ]

    # Навигация по страницам
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"page_{page - 1}"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton(text="➡️ Вперёд", callback_data=f"page_{page + 1}"))

    if nav_buttons:
        keyboard.append(nav_buttons)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_delete_button():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🗑 Удалить элемент", callback_data="delete_element")]]
    )
