import asyncio
import datetime
import logging
from contextlib import suppress

from aiogram.utils import exceptions
from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text, Command
from aiogram.types import InputFile, CallbackQuery, InputMedia, MediaGroup, InputMediaAudio

from data import config
from data.config import pranks_categories, list_of_voice_files
from data.texts import ENTER_PHONE_TEXT, NO_FUNDS, WAIT_FOR_RECORDING, CALL_FAILED, WRONG_PHONE_FORMAT, SENT_TO_SUPPORT, \
    REFUNDED, COMBINATIONS_TEXT, PRANK_NOT_FOUND, CALL_ANSWERED, NEXT_COMBO_CALL
from keyboards.inline.menu_buttons import ask_top_up_keyboard
from keyboards.inline.pranks import prank, select_prank_keyboard, report_prank, report_prank_cd, refund_prank_cd, \
    refund_prank, retry_prank, retry_prank_cd
from loader import dp, binotel, bot
from utils.db_api.db_commands import add_prank, update_call_id, refund, select_prank, get_prank_file_id, \
    upload_prank_file_id
from utils.voice_calls_binotel import Call


@dp.message_handler(Text(equals=pranks_categories))
async def get_prank_proposal(message: types.Message, state: FSMContext):
    category = message.text
    logging.info(f"User {message.from_user.full_name} chose Prank category: {category}")
    await state.update_data(category=category)
    folder = "combinations" if category == "Комбінації🔥" else "pranker"

    if category not in list_of_voice_files:
        await message.answer(f"Категорію {category} не знайдено.")
        return

    pranks_in_category = list_of_voice_files[category]
    if folder == "combinations":
        await message.answer(COMBINATIONS_TEXT)
        for subcategory_name, audios in pranks_in_category.items():
            for num, (prank_id, audio_name) in enumerate(audios.items()):
                prank_row = await get_prank_file_id(prank_id)
                if num == 1:
                    # Это нужно, чтобы записать ПРИ ИТЕРАЦИИ оба айди пранков (записывается при 2-й итерации: index=1)
                    await state.update_data({prank_id: list(audios.keys())})

                if prank_row:
                    # Если найдет файл айди аудиозаписи в базе - вернуть его
                    file_id = prank_row.file_id
                    # Оба файла присылаются, но клавиатура ставится только у последнего файла
                    # (по идее можно заменить на send_media_group)
                    markup = select_prank_keyboard(prank_id, category=folder) if num == 1 else None
                    await message.answer_audio(file_id, reply_markup=markup)
                else:
                    # Если файл айди не найден - надо закачать в телеграм и потом сохранить в базу файл айди
                    audio = f"data/categories/{folder}/{prank_id}.mp3"
                    markup = select_prank_keyboard(prank_id, category=folder) if num == 1 else None

                    audio = InputFile(audio, filename=audio_name)
                    message = await message.answer_audio(
                        audio,
                        reply_markup=markup,
                        title=audio_name)

                    file_id = message.audio.file_id
                    await upload_prank_file_id(prank_id, audio_name, file_id)

    else:
        for prank_id, audio_name in pranks_in_category.items():
            prank = await get_prank_file_id(prank_id)

            if prank:
                file_id = prank.file_id
                await message.answer_audio(file_id,
                                           reply_markup=select_prank_keyboard(prank_id, category=folder))

            else:
                audio = f"data/categories/{folder}/{prank_id}.mp3"
                try:
                    audio = InputFile(audio, filename=audio_name)
                except FileNotFoundError:
                    continue
                message = await message.answer_audio(
                    audio,
                    reply_markup=select_prank_keyboard(prank_id, category=folder),
                    title=audio_name)
                file_id = message.audio.file_id
                await upload_prank_file_id(prank_id, audio_name, file_id)
            await asyncio.sleep(0.8)


@dp.callback_query_handler(prank.filter())
async def chosen_prank(call: types.CallbackQuery, state: FSMContext, callback_data: dict):
    prank_id = callback_data.get('prank_id')
    category = callback_data.get('category')
    logging.info(f"User {call.from_user.full_name} wants to purchase prank")
    with suppress(exceptions.InvalidQueryID):
        await call.answer()
    await call.message.answer(ENTER_PHONE_TEXT)

    data = await state.get_data()
    logging.info(f"{data}")
    chosen_pranks = data.get(prank_id)

    if category == "pranker":
        await state.update_data(prank_id=prank_id)
        await state.set_state("get_phone")
    else:
        await state.update_data(chosen_pranks=chosen_pranks)
        await state.set_state("get_phone_combination")


@dp.message_handler(content_types=types.ContentType.CONTACT, state="get_phone")
@dp.message_handler(regexp=r"(\+38)?(\d\s*-*){10}", state="get_phone")
@dp.async_task
async def get_phone(message: types.Message, state: FSMContext):
    await state.reset_state(with_data=False)

    if message.content_type == types.ContentType.CONTACT:
        phone_number = message.contact.phone_number
    else:
        phone_number = message.text
    phone_number = phone_number.replace(' ', "").replace('-', "")
    logging.info(f"User {message.from_user.full_name} wants to send prank to {phone_number}")
    data = await state.get_data()

    prank_id = data.get('prank_id')
    await make_prank(message=message, prank_id=prank_id, phone_number=phone_number,
                     telegram_id=message.from_user.id, full_name=message.from_user.full_name)


@dp.message_handler(content_types=types.ContentType.CONTACT, state="get_phone_combination")
@dp.message_handler(regexp=r"(\+38)?(\d\s*-*){10}", state="get_phone_combination")
@dp.async_task
async def get_phone(message: types.Message, state: FSMContext):
    await state.reset_state(with_data=False)

    if message.content_type == types.ContentType.CONTACT:
        phone_number = message.contact.phone_number
    else:
        phone_number = message.text
    phone_number = phone_number.replace(' ', "").replace('-', "")
    logging.info(f"User {message.from_user.full_name} wants to send prank to {phone_number}")
    data = await state.get_data()
    chosen_pranks = data.get('chosen_pranks')
    prank_id, second_prank = chosen_pranks
    await make_prank(message=message, prank_id=prank_id, phone_number=phone_number,
                     telegram_id=message.from_user.id, full_name=message.from_user.full_name,
                     second_prank=second_prank)


@dp.callback_query_handler(retry_prank_cd.filter())
async def retry_prank_callback(call: CallbackQuery, callback_data: dict):
    await call.message.edit_reply_markup()
    prank_id = callback_data.get('prank_id')
    phone_number = callback_data.get('phone_number')
    logging.info(f"User {call.from_user.full_name} wants to send prank to {phone_number}")

    await make_prank(call.message, call.from_user.id, call.from_user.full_name, prank_id, phone_number)


@dp.message_handler(Command("cancel"), state="get_phone")
async def cancel_state(message: types.Message, state: FSMContext):
    logging.info(f"User {message.from_user.full_name} cancelled state")

    await message.answer("Отменено")
    await state.reset_state(with_data=False)


@dp.message_handler(state="get_phone")
async def no_phone(message: types.Message):
    logging.info(f"User {message.from_user.full_name} entered wrong phone")

    await message.answer(WRONG_PHONE_FORMAT)


@dp.callback_query_handler(report_prank_cd.filter())
@dp.async_task
async def report_prank_callback(call: types.CallbackQuery, callback_data: dict):
    prank_id = int(callback_data.get("prank_id"))
    if call.message.audio:
        await call.message.edit_caption(SENT_TO_SUPPORT)
    else:
        await call.message.edit_text(SENT_TO_SUPPORT)

    prank = await select_prank(prank_id)
    recording = await Call(binotel, generalCallID=prank.call_id).download_recording()

    recording.name = f"Пранк на {prank.phone_number}"
    await dp.bot.send_audio(audio=recording,
                            chat_id=config.admins[0],
                            caption="Пользователь хочет вернуть деньги за этот звонок.",
                            reply_markup=refund_prank(prank.id))


@dp.callback_query_handler(refund_prank_cd.filter())
async def refund_prank_callback(call: types.CallbackQuery, callback_data: dict):
    prank_id = int(callback_data.get("prank_id"))

    if prank_id == 0:
        await call.message.edit_caption("Отмена возврата")
        return
    prank = await select_prank(prank_id)
    time = int(prank.timestamp.timestamp())
    order_id = f"{prank.audio_id}-{time}-r"
    try:
        await refund(prank.user_id, order_id=order_id)
    except Exception as e:
        logging.exception(e)
    await call.message.edit_caption("Деньги возвращены")
    await dp.bot.send_message(prank.user_id, REFUNDED)


def find_prank_name(prank_id):
    for category in list_of_voice_files:
        prank_name = list_of_voice_files[category].get(prank_id)
        if prank_name:
            return prank_name
    else:

        for category, audios in list_of_voice_files["Комбінації🔥"].items():

            prank_name = audios.get(prank_id)
            if prank_name:
                return prank_name


async def make_call(prank_id, phone_number):
    call = await binotel.call_with_announcement(
        external_number=phone_number,
        voice_file_id=prank_id
    )
    await asyncio.sleep(10)
    try:
        call_recording = await call.recording
    except Exception as err:
        return False, err

    return call, call_recording


async def try_pay_for_prank(telegram_id, phone_number, prank_id, prank_name, second_prank=None):
    try:
        return await add_prank(telegram_id=telegram_id,
                               audio_id=prank_id,
                               phone_number=phone_number,
                               prank_name=prank_name,
                               second_prank=second_prank
                               )

    except Exception as e:

        return e, False


def make_recording_name(phone_number):
    recording_name = str(phone_number[:-4]) + "****"
    return f"Пранк на {recording_name}"


async def make_prank(message: types.Message, telegram_id, full_name, prank_id: str,
                     phone_number: str, second_prank: str = None):
    prank_name = find_prank_name(prank_id)
    if not prank_name:
        await message.answer(PRANK_NOT_FOUND)
        return
    prank, transaction = await try_pay_for_prank(telegram_id,
                                                 phone_number, prank_id,
                                                 prank_name, second_prank=second_prank)

    if isinstance(prank, Exception):
        error = prank
        logging.exception(
            f"User {full_name} couldn't make phone_number call. Not enough funds. Error: {error}")
        await message.answer(NO_FUNDS,
                             reply_markup=ask_top_up_keyboard)
        return

    time = int(datetime.datetime.now().timestamp())
    order_id = f"{prank.audio_id}-{time}"
    await message.answer(WAIT_FOR_RECORDING)

    call, call_recording = await make_call(prank_id, phone_number)
    if not call:
        error = call_recording

        logging.info(f"User {full_name} couldn't get call recording. Not answered. Refunded "
                     f"Error: {error}")
        if str(error) == "No call":
            await refund(telegram_id=telegram_id, order_id=f"{order_id}-r")
            await message.answer(CALL_FAILED, reply_markup=retry_prank(prank_id, phone_number))
        return

    await update_call_id(prank.id, call.generalCallID)
    await message.answer(CALL_ANSWERED)
    await bot.send_chat_action(telegram_id, types.ChatActions.RECORD_AUDIO)

    recording = await call.download_recording(call_recording)
    recording.name = make_recording_name(phone_number)

    sent_message = await message.answer_audio(recording,
                                              reply_markup=report_prank(prank.id),
                                              title=recording.name)
    if second_prank and sent_message.audio.duration > 5:
        await message.answer(NEXT_COMBO_CALL)

        time = int(datetime.datetime.now().timestamp())
        order_id = f"{second_prank}-{time}"
        await message.answer(WAIT_FOR_RECORDING)

        call, call_recording = await make_call(second_prank, phone_number)
        if not call:
            error = call_recording

            logging.info(f"User {full_name} couldn't get call recording. Not answered. Refunded "
                         f"Error: {error}")
            if str(error) == "No call":
                await refund(telegram_id=telegram_id, order_id=f"{order_id}-r")
                await message.answer(CALL_FAILED)
            return

        await update_call_id(int(second_prank), call.generalCallID)
        await message.answer(CALL_ANSWERED)
        await bot.send_chat_action(telegram_id, types.ChatActions.RECORD_AUDIO)

        recording = await call.download_recording(call_recording)
        recording.name = make_recording_name(phone_number)

        await message.answer_audio(recording,
                                   reply_markup=report_prank(prank.id),
                                   title=recording.name)
