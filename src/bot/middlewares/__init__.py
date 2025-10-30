from aiogram import Dispatcher

from .db_session_middleware import DbSessionMiddleware


def setup_middlewares(dp: Dispatcher):
    dp.update.middleware.register(DbSessionMiddleware())
    pass
