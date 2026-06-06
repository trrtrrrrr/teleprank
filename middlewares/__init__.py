from aiogram import Dispatcher

from .database import GetDBUser
from .throttling import ThrottlingMiddleware


def setup(dp: Dispatcher):
    dp.middleware.setup(ThrottlingMiddleware())
    dp.middleware.setup(GetDBUser())
