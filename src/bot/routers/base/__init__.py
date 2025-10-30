from aiogram import Dispatcher

from src.bot.routers.base.edit import router as edit_router
from .order import router as order_router
from .photo import router as photo_router
from .start import router as start_router
from .text_input import router as text_input_router


def setup_routers(dp: Dispatcher):
    dp.include_router(start_router)
    dp.include_router(order_router)
    dp.include_router(photo_router)
    dp.include_router(text_input_router)
    dp.include_router(edit_router)
