from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.callback_data import CallbackData

from data.texts import TOP_UP_BUTTON, INVOICE_WEBSITE_BUTTON, TRANSACTIONS

top_up_cd = CallbackData("topup", "amount")

top_up_menu = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text=f"{amount} грн", callback_data=top_up_cd.new(amount))
    ]
    for amount in [10, 20, 50, 100, 200, 300, 500]
])
ask_top_up_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text=TOP_UP_BUTTON, callback_data="ask_top_up")
    ],
    [
        InlineKeyboardButton(text=TRANSACTIONS, callback_data="transactions")
    ],
])


def invoice_keyboard(invoice):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=INVOICE_WEBSITE_BUTTON, url=invoice.invoiceUrl)
        ]
    ])
