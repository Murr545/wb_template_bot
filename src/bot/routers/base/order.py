from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.handlers.base import BotHandlers
from src.bot.handlers.templates import template_selected

router = Router(name=__name__)


@router.callback_query(F.data == "create_order")
async def handle_create_order(callback: CallbackQuery, state: FSMContext, bot_handlers: BotHandlers):
    await bot_handlers.order_callback(callback, state)


@router.callback_query(F.data.startswith("template_"))
async def handle_template_selected(callback: CallbackQuery, state: FSMContext):
    await template_selected(callback, state)
