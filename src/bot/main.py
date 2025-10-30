import asyncio

from aiogram import Dispatcher, Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.redis import RedisStorage

from src.bot.handlers import BotHandlers
from src.bot.middlewares import setup_middlewares
from src.bot.middlewares.bot_handler_middleware import BotHandlersMiddleware
from src.bot.routers import setup_routers
from src.core.config import settings


def create_folders():
    settings.FROM_USER_PATH.mkdir(parents=True, exist_ok=True)
    settings.PROCESSED_PATH.mkdir(parents=True, exist_ok=True)


async def main():
    dp = Dispatcher(
        storage=RedisStorage.from_url(settings.REDIS_URL)
    )

    setup_middlewares(dp)
    setup_routers(dp)

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(
            parse_mode="HTML",
            link_preview_is_disabled=True,
        )
    )

    bot_handlers = BotHandlers(bot)
    dp.message.middleware(BotHandlersMiddleware(bot_handlers))
    dp.callback_query.middleware(BotHandlersMiddleware(bot_handlers))

    await dp.start_polling(bot)


if __name__ == '__main__':
    create_folders()
    asyncio.run(main())
