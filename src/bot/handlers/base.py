from collections import defaultdict

from aiogram import types
from aiogram.fsm.context import FSMContext

import src.bot.texts.ru as message_text
from src.bot.keyboards.main import start_keyboard
from src.bot.keyboards.templates import build_template_keyboard
from src.bot.states.create_task import CreateTask
from src.core.config import settings
from src.worker.rabbit_mqclient import RabbitMQClient


class BotHandlers:
    def __init__(self, bot):
        self.bot = bot
        self.rabbit_client = RabbitMQClient(url=settings.RABBITMQ_URL, queue_name=settings.QUEUE_NAME)
        self.media_group_buffers = {}
        self.media_group_tasks = {}
        self.media_group_data = defaultdict(list)

    async def start_bot(self, message: types.Message):
        await message.answer(message_text.SELECT_OPTION, reply_markup=start_keyboard)

    async def order_callback(self, callback: types.CallbackQuery, state: FSMContext):
        await callback.message.answer(
            message_text.ORDER_CHOOSE_TEMPLATE, reply_markup=await build_template_keyboard()
        )
        await state.set_state(CreateTask.TemplateType)
        await callback.answer()
