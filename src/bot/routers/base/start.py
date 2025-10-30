from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from src.bot.keyboards.main import start_keyboard
from src.bot.texts.ru import WELCOME_MESSAGE

router = Router(name=__name__)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        text=WELCOME_MESSAGE.format(name=message.from_user.first_name), reply_markup=start_keyboard
    )
