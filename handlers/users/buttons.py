import datetime
import logging

from aiogram import types
from aiogram.utils import deep_linking

from data.texts import MAIN_MENU_TEXT, CHOOSE_CATEGORY, TOP_UP_TEXT, BALANCE_TEXT, FAQ_TEXT, CABINET, CABINET_TEXT, \
    REFERRAL, REFERRAL_TEXT, TOP_UP_BUTTON, MENU_PRANKS, MENU_BACK_TO_MAIN_MENU, MENU_BALANCE, Weekend_BONUS, \
    TOP_UP_TEXT_No_bonus, SPECIAL_DAY_BONUS
from keyboards.default.main_menu import pranks_categories_menu, menu, cabinet_keyboard
from keyboards.inline.menu_buttons import top_up_menu, ask_top_up_keyboard
from loader import dp
from utils.db_api.db_commands import get_balance, select_all_transactions
from utils.misc.weekend_bonus import is_weekend, is_special_day


@dp.message_handler(text=MENU_BACK_TO_MAIN_MENU)
async def back_to_main_menu(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose back to menu")
    await message.answer(MAIN_MENU_TEXT, reply_markup=menu)


@dp.message_handler(text=MENU_PRANKS)
async def choose_pranks(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose Pranks category")
    await message.answer(CHOOSE_CATEGORY, reply_markup=pranks_categories_menu)


@dp.message_handler(text=TOP_UP_BUTTON)
async def choose_pranks(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose to Top up")
    if is_weekend():
        await message.answer(Weekend_BONUS)

        await message.answer(TOP_UP_TEXT_No_bonus, reply_markup=top_up_menu)
    elif await is_special_day():
        await message.answer(SPECIAL_DAY_BONUS)
        await message.answer(TOP_UP_TEXT_No_bonus, reply_markup=top_up_menu)

    else:
        await message.answer(TOP_UP_TEXT, reply_markup=top_up_menu)


@dp.message_handler(text=MENU_BALANCE)
async def show_balance(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose check Balance")
    balance = await get_balance(message.from_user.id)
    await message.answer(BALANCE_TEXT.format(balance=balance),
                         reply_markup=ask_top_up_keyboard)


@dp.callback_query_handler(text="ask_top_up")
async def ask_top_up(call: types.CallbackQuery):
    await call.message.edit_reply_markup(top_up_menu)


@dp.message_handler(text="FAQ ❔")
async def show_FAQ(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose FAQ")
    await message.answer(FAQ_TEXT)


@dp.message_handler(text=CABINET)
async def show_cabinet(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose CABINET")
    await message.answer(CABINET_TEXT, reply_markup=cabinet_keyboard)


@dp.message_handler(text=REFERRAL)
async def show_cabinet(message: types.Message):
    logging.info(f"User {message.from_user.full_name} chose REFERRAL")
    link = await deep_linking.get_start_link(message.from_user.id, True)
    await message.answer(REFERRAL_TEXT.format(link=link))


@dp.callback_query_handler(text="transactions")
async def show_cabinet(call: types.CallbackQuery):
    transactions = await select_all_transactions(call.from_user.id)
    text = "\n".join(
        f"{num}. {transaction.transaction_type}: {transaction.delta} UAH"
        for num, transaction in enumerate(transactions, start=1)
    )[-4000:]

    await call.message.answer(text)
