from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers import BotHandlers
from src.bot.handlers.media_group_handler import handle_album
from src.bot.handlers.media_group_handler import process_single_photo
from src.bot.states.create_task import CreateTask

router = Router(name=__name__)


@router.message(CreateTask.PhotoState, F.photo, F.media_group_id)
async def album_router(message: Message, state: FSMContext, bot_handlers: BotHandlers):
    await handle_album(bot_handlers, message, state)


@router.message(CreateTask.PhotoState, F.photo, ~F.media_group_id.exists())
async def single_photo_router(message: Message, state: FSMContext, bot_handlers: BotHandlers):
    await process_single_photo(bot_handlers, message, state)
