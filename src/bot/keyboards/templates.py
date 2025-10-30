from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.database.get_model import get_all_templates


async def build_template_keyboard():
    templates = await get_all_templates()
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t['title'], callback_data=f"template_{t['code']}")] for t in
                         templates]
    )
