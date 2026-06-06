import logging

from aiogram import types
from aiogram.dispatcher.filters import BoundFilter
from data import config


class OnMaintenance(BoundFilter):
    async def check(self, message: types.Message):
        return config.MAINTENANCE
