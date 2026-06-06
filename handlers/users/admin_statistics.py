import datetime

from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Command

from data import config
from loader import dp, bot
from utils.db_api.db_commands import count_users, select_sum_transactions, export_all_phones, export_all_transactions, \
    select_sum_transactions_referrals
from utils.misc.export_to_excel import export_phones, export_transactions, export_transactions_referrals

commands = [
    ("new_users_today", "Количество новых пользователей сегодня"),
    ("new_users_week", "Количество новых пользователей за неделю"),
    ("new_users_total", "Количество всех пользователей"),
    ("all_payments_user", "Узнать сколько на какую сумму всего пополнил пользователь"),
    ("all_referrals_user", "Вывести инфу по рефералам"),
    ("users_phones", "Выгрузить базу пользователей (телефоны)"),
    ("users_top_ups", "Выгрузить базу пользователей с суммой пополнений"),
    ("make_user_link", "Сделать ссылку на пользователя по id"),
    ("send_ads", "Создать Рассылку"),
    ("send_ads_paid", "Создать Рассылку только для тех, кто делал пополнения"),
    ("bonus_off", "Выключить бонусный пранк для нового юзера"),
    ("bonus_on", "Включить бонусный пранк для нового юзера"),
    ("bonus_day_off", "Выключить бонус 100% на пополнение"),
    ("bonus_day_on", "Включить бонус 100% на пополнение"),
]


@dp.message_handler(Command("help"), user_id=config.admins)
async def help_admin(message: types.Message):
    text = "\n".join(
        [
            f"/{command} - {description}" for command, description in commands
        ]
    )
    await message.answer(text)


@dp.message_handler(Command("new_users_today"), user_id=config.admins)
async def new_users_today(message: types.Message):
    users = await count_users(today=True)
    await message.answer(f"Всего сегодня: {users} юзеров")


@dp.message_handler(Command("new_users_week"), user_id=config.admins)
async def new_users_week(message: types.Message):
    users = await count_users(this_week=True)
    await message.answer(f"Всего на этой неделе новых юзеров: {users}")


@dp.message_handler(Command("new_users_total"), user_id=config.admins)
async def new_users_total(message: types.Message):
    users = await count_users()
    await message.answer(f"Всего новых юзеров: {users}")


@dp.message_handler(Command("all_payments_user"), user_id=config.admins)
async def all_payments_user_start(message: types.Message, state: FSMContext):
    await message.answer("Введи id юзера или нажми /cancel")
    await state.set_state("all_payments_user")


@dp.message_handler(Command("all_referrals_user"), user_id=config.admins)
async def all_referrals_user_start(message: types.Message, state: FSMContext):
    await message.answer("Введи id юзера или нажми /cancel")
    await state.set_state("all_referrals_user")


@dp.message_handler(Command("cancel"), state=["all_payments_user", "all_referrals_user"], user_id=config.admins)
async def all_payments_user_cancel(message: types.Message, state: FSMContext):
    await message.answer("Отменено")
    await state.reset_state()


@dp.message_handler(regexp=r"^\d+$", state="all_payments_user", user_id=config.admins)
async def all_payments_user_enter_id(message: types.Message, state: FSMContext):
    total = await select_sum_transactions(int(message.text))
    await message.answer(f"Всего пополнений на сумму: {total} UAH")
    await state.reset_state()


@dp.message_handler(regexp=r"^\d+$", state="all_referrals_user", user_id=config.admins)
async def all_referrals_user_enter_id(message: types.Message, state: FSMContext):
    list_of_transactions = await select_sum_transactions_referrals(int(message.text))
    await export_transactions_referrals(message.from_user.id, list_of_transactions)


@dp.message_handler(Command("users_phones"), user_id=config.admins)
async def users_phones(message: types.Message):
    phones = await export_all_phones()
    await export_phones(message.from_user.id, phones)


@dp.message_handler(Command("users_top_ups"), user_id=config.admins)
async def users_top_ups(message: types.Message):
    transactions = await export_all_transactions()
    await export_transactions(message.from_user.id, transactions)


@dp.message_handler(Command("make_user_link"), user_id=config.admins)
async def make_user_link(message: types.Message, state: FSMContext):
    await message.answer("Введи id юзера или нажми /cancel")
    await state.set_state("make_user_link")


@dp.message_handler(Command("cancel"), state="make_user_link", user_id=config.admins)
async def make_user_link_cancel(message: types.Message, state: FSMContext):
    await message.answer("Отменено")
    await state.reset_state()


@dp.message_handler(state="make_user_link", user_id=config.admins)
async def make_user_link_enter(message: types.Message, state: FSMContext):
    user = await bot.get_chat(message.text)
    await message.answer(f"Вот этот пользователь: {user.get_mention(as_html=True)} - {user.username}")
    await state.reset_state()
