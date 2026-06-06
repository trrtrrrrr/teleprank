import datetime
import logging
import re
from contextlib import suppress

import asyncpg
from aiogram import types
from aiogram.dispatcher.filters.builtin import CommandStart
from aiogram.utils import deep_linking

from data import config
from data.texts import WELCOME_TEXT, FIRST_BONUS, Weekend_BONUS, SPECIAL_DAY_BONUS
from keyboards.default.main_menu import menu
from loader import dp
from utils.db_api import db_commands
from utils.db_api.db_commands import add_user, get_promocode, get_constant_value
from utils.misc.weekend_bonus import is_weekend, is_special_day


@dp.message_handler(CommandStart(deep_link=re.compile(r"promo_\w+")))
async def bot_start_deeplink(message: types.Message):
    # С помощью функции get_args забираем аргументы после команды start. (для примера выше - будет "123")
    promo = message.get_args().split("_")[1]
    logging.info(f"Promo: {promo}")
    loaded_promo = await get_promocode(promo)
    if not loaded_promo:
        await message.answer("Такого промокода не существует")

    elif not loaded_promo.used:
        await db_commands.add_bonus(message.from_user.id, bonus_amount=10, order_id=f"PromoCode - {promo}",
                                    transaction_type="Бонус промокод - розыгрыш")
        await message.answer("Этот промокод был засчитан и вам добавлено на счет 10 грн!")
        await loaded_promo.update(used=True).apply()
    else:
        await message.answer("Этот промокод уже был использован")

#
# @dp.message_handler(CommandStart(deep_link=re.compile(r"\w+")))
# async def bot_start_deeplink(message: types.Message):
#     await message.answer("Неизвестный диплинк. Попробуйте другой или нажмите /start")


@dp.message_handler(CommandStart(deep_link=re.compile(r"\d+"), encoded=True))
async def bot_start_deeplink(message: types.Message):
    # С помощью функции get_args забираем аргументы после команды start. (для примера выше - будет "123")
    referrer = message.get_args()
    referrer = int(deep_linking.decode_payload(referrer))

    new_user = await add_user(message.from_user.id, message.from_user.full_name, referrer)

    await message.answer(WELCOME_TEXT)
    if new_user:
        ENABLE_FIRST_PRANK = await get_constant_value("ENABLE_FIRST_PRANK")
        if ENABLE_FIRST_PRANK:
            with suppress(asyncpg.exceptions.UniqueViolationError):
                await db_commands.add_bonus(message.from_user.id, bonus_amount=10,
                                            order_id=f"BONUS - {message.from_user.id}",
                                            transaction_type="Бонус для тестового пранка")
                await message.answer(FIRST_BONUS)

        with suppress(asyncpg.exceptions.UniqueViolationError):

            await db_commands.add_bonus(referrer, bonus_amount=2, order_id=f"REFERRAL BONUS - {message.from_user.id}",
                                        transaction_type="Бонус за реферала")
            mention = message.from_user.get_mention(as_html=True)
            await message.bot.send_message(referrer, f"Вам начислен бонус 2 грн за вашего реферала: {mention}")
    if is_weekend():
        await message.answer(Weekend_BONUS)

    elif await is_special_day():
        await message.answer(SPECIAL_DAY_BONUS)


@dp.message_handler(CommandStart())
async def bot_start(message: types.Message):
    new_user = await add_user(message.from_user.id, message.from_user.full_name)

    await message.answer(WELCOME_TEXT, reply_markup=menu)
    ENABLE_FIRST_PRANK = await get_constant_value("ENABLE_FIRST_PRANK")
    if new_user and ENABLE_FIRST_PRANK:
        with suppress(asyncpg.exceptions.UniqueViolationError):
            await db_commands.add_bonus(message.from_user.id, bonus_amount=10,
                                        order_id=f"BONUS - {message.from_user.id}",
                                        transaction_type="Бонус для тестового пранка")

            await message.answer(FIRST_BONUS)
    if is_weekend():
        await message.answer(Weekend_BONUS)

    elif await is_special_day():
        await message.answer(SPECIAL_DAY_BONUS)
