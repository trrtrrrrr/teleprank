import logging
from asyncio import sleep

from aiogram.utils.exceptions import RetryAfter
import asyncpg
from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Command
from aiogram.utils import deep_linking

from data.config import admins
from data.texts import ENTER_PROMO
from loader import dp
from utils.db_api import db_commands
from utils.db_api.db_commands import load_promocode, get_promocode, select_all_users, update_constant_value
from wayforpay.utils import generate_signature


@dp.message_handler(Command("bonus_on"), user_id=admins)
async def enable_disable_bonus(message: types.Message):
    status = await update_constant_value(ENABLE_FIRST_PRANK=True)
    await message.answer(f"Бонус первого пранка включен: {status}")


@dp.message_handler(Command("bonus_off"), user_id=admins)
async def enable_disable_bonus(message: types.Message):
    status = await update_constant_value(ENABLE_FIRST_PRANK=False)
    await message.answer(f"Бонус первого пранка выключен {status}")


@dp.message_handler(Command("bonus_day_on"), user_id=admins)
async def enable_disable_bonus_day(message: types.Message):
    status = await update_constant_value(ENABLE_DOUBLE_BONUS=True)

    await message.answer(f"бонус 100% на пополнение включен {status}")


@dp.message_handler(Command("bonus_day_off"), user_id=admins)
async def enable_disable_bonus_day(message: types.Message):
    status = await update_constant_value(ENABLE_DOUBLE_BONUS=False)

    await message.answer(f"бонус 100% на пополнение выключен {status}")


@dp.message_handler(Command("create_promocode"), user_id=admins)
async def create_promocode(message: types.Message):
    promo = generate_signature("promo", str(message.message_id))
    await load_promocode(promo)
    link = await deep_linking.get_start_link(f"promo_{promo}")
    await message.answer(f"Промокод <code>{promo}</code> был создан. \n"
                         f"Перешлите его, или скопируйте диплинк ссылку для автоматического засчитывания промокода:\n"
                         f"{link}")


@dp.message_handler(Command("promocode"))
@dp.message_handler(text=ENTER_PROMO)
async def command_promocode(message: types.Message, state: FSMContext):
    await message.answer('Пришлите сюда свой промокод в следующем сообщении')
    await state.set_state("promo")


@dp.message_handler(state="promo")
async def try_promocode(message: types.Message, state: FSMContext):
    loaded_promo = await get_promocode(message.text)
    await state.reset_state()

    if not loaded_promo:
        await message.answer("Такого промокода не существует")

    elif not loaded_promo.used:
        try:
            await db_commands.add_bonus(message.from_user.id, bonus_amount=10,
                                        order_id=f"PromoCode - {message.text}",
                                        transaction_type="Бонус промокод - розыгрыш")
        except asyncpg.exceptions.UniqueViolationError:
            await message.answer("Этот промокод уже был использован")

        await message.answer("Этот промокод был засчитан и вам добавлено на счет 10 грн!")

    else:
        await message.answer("Этот промокод уже был использован")


@dp.message_handler(Command("logs"), user_id=admins)
async def send_logs(message: types.Message, state: FSMContext):
    with open('/src/data/logs/errors.log', "rb") as f:
        await message.answer_document(f)

    for i in range(1, 11):
        try:
            with open(f"/src/data/logs/errors.log.{i}") as f:
                await message.answer_document(f)
        except Exception as err:
            pass


@dp.message_handler(Command("send_ads"))
@dp.message_handler(Command("send_ads_paid"))
async def send_ads(message: types.Message, state: FSMContext):
    await message.answer("Введите текст рассылки или нажмите /cancel, чтобы отменить.")
    if message.text == "/send_ads_paid":
        await state.update_data(to_paid_users=True)
    await state.set_state("mailing")


@dp.message_handler(Command("cancel"), state="mailing")
async def cancel_mailing(message: types.Message, state: FSMContext):
    await state.reset_state()
    await message.answer("Отменено")


@dp.message_handler(state="mailing")
async def send_mailing(message: types.Message, state: FSMContext):
    data = await state.get_data()
    to_paid_users = data.get("to_paid_users")
    await state.reset_state()
    users = await select_all_users(to_paid_users)
    count = 0
    all_count = 0
    errors = 0
    for user in users:
        user_id = user.telegram_id

        try:
            await message.send_copy(user_id)
            count += 1
            if count // 100 == count / 100:
                await sleep(1)
                await message.answer(f"Попыток отправить сообщение: {all_count}. Доставлено {count} Сообщений.")

        except RetryAfter as err:
            logging.info('Sleeping for 2700 sec')
            await sleep(2700)
        except Exception as err:
            errors += 1
            logging.info(f"{err=}")

        finally:
            await sleep(0.05)
            all_count += 1

    await message.answer("Рассылка выполнена")
