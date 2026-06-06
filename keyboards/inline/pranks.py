from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.callback_data import CallbackData

from data.texts import START_PRANK_BUTTON, REPORT_BUTTON, START_PRANK_BUTTON_COMBO

prank = CallbackData("buy_prank", "prank_id", "category")
report_prank_cd = CallbackData("report", "prank_id")
refund_prank_cd = CallbackData("refund", "prank_id")
retry_prank_cd = CallbackData("retry", "prank_id", "phone_number")


def select_prank_keyboard(prank_id, category):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=START_PRANK_BUTTON if category != "combinations" else START_PRANK_BUTTON_COMBO,
                                 callback_data=prank.new(prank_id=prank_id,
                                                         category=category))
        ]
    ])


def report_prank(prank_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=REPORT_BUTTON, callback_data=report_prank_cd.new(prank_id=prank_id))
        ]
    ])


def refund_prank(prank_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Вернуть деньги", callback_data=refund_prank_cd.new(prank_id=prank_id)),
            InlineKeyboardButton(text="Не возвращать", callback_data=refund_prank_cd.new(prank_id="0")),

        ]
    ])


def retry_prank(prank_id, phone_number):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Повторить звонок",
                                 callback_data=retry_prank_cd.new(prank_id=prank_id, phone_number=phone_number)),

        ]
    ])
