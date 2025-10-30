from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers import BotHandlers
from src.bot.handlers.text_input import handle_text_input
from src.bot.states.create_task import CreateTask

router = Router(name=__name__)


@router.message(CreateTask.TextState)
async def handle_text_input_router(message: Message, state: FSMContext, bot_handlers: BotHandlers):
    await handle_text_input(bot_handlers, message, state)

# @router.message(CreateTask.CreateOrder)
# async def create_order_router(message: Message, state: FSMContext):
#    await finalize_order(message, state)
