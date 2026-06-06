from aiogram import types
from aiogram.dispatcher.filters import Command

from data import config
from filters import OnMaintenance
from loader import dp


@dp.message_handler(Command("maintenance"), user_id=config.admins)
async def on_maintenance(message: types.Message):
    if not config.MAINTENANCE:
        await message.answer("Начаты технические работы...")
        config.MAINTENANCE = True
    else:
        await message.answer("Окончены технические работы...")
        config.MAINTENANCE = False


@dp.message_handler(OnMaintenance())
@dp.callback_query_handler(OnMaintenance())
async def on_maintenance(message: types.Message):
    await message.answer("Проводятся технические работы...")
