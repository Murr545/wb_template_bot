from typing import Callable, Dict, Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class BotHandlersMiddleware(BaseMiddleware):
    def __init__(self, bot_handlers):
        super().__init__()
        self.bot_handlers = bot_handlers

    async def __call__(
            self,
            handler: Callable,
            event: TelegramObject,
            data: Dict[str, Any]
    ) -> Any:
        data["bot_handlers"] = self.bot_handlers
        return await handler(event, data)
