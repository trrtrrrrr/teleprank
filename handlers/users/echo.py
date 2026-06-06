from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Command

from loader import dp


@dp.message_handler(Command("cancel"), state="*")
async def bot_echo(message: types.Message, state: FSMContext):
    await message.answer("Натисніть /start щоб почати заново")
    await state.reset_state(with_data=False)


@dp.message_handler(state="*")
async def bot_echo(message: types.Message):
    await message.answer("Сталося щось несподіване ... Спробуйте натиснути /cancel Або скористатися кнопками меню")


@dp.callback_query_handler(state="*")
async def bot_echo(call: types.CallbackQuery):
    await call.message.answer(
        "Сталося щось несподіване ... Спробуйте натиснути /cancel Або скористатися кнопками меню")
