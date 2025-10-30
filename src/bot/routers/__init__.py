from aiogram import Dispatcher

from .base import setup_routers as base_routers_setup


def setup_routers(dp: Dispatcher):
    base_routers_setup(dp)
