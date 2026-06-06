from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from data.config import pranks_categories
from data.texts import MENU_PRANKS, TOP_UP_BUTTON, MENU_BALANCE, MENU_BACK_TO_MAIN_MENU, ENTER_PROMO, CABINET, REFERRAL

menu = ReplyKeyboardMarkup(keyboard=[
    [
        KeyboardButton(MENU_PRANKS)
    ],
    [
        KeyboardButton(TOP_UP_BUTTON),
        KeyboardButton(CABINET),
    ],
    [
        KeyboardButton(ENTER_PROMO),
        KeyboardButton("FAQ ❔"),
    ],
],
    resize_keyboard=True)

cabinet_keyboard = ReplyKeyboardMarkup(keyboard=[
    [
        KeyboardButton(TOP_UP_BUTTON),
        KeyboardButton(MENU_BALANCE),
    ],
    [
        # KeyboardButton(ENTER_PROMO),
        KeyboardButton(REFERRAL),
    ],
    [
        KeyboardButton(MENU_BACK_TO_MAIN_MENU),
    ],
],
    resize_keyboard=True)

pranks_categories_menu = ReplyKeyboardMarkup(row_width=2,
                                             resize_keyboard=True)
for category in pranks_categories:
    pranks_categories_menu.insert(KeyboardButton(category))
pranks_categories_menu.row(KeyboardButton(MENU_BACK_TO_MAIN_MENU))
