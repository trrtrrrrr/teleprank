import logging

from utils.misc.weekend_bonus import is_weekend, is_special_day


async def get_bonus(amount):

    if await is_special_day():
        bonus = amount
        logging.info("IS SPECIAL DAY")
    elif is_weekend():
        logging.info("IS WEEKEND")

        if amount == 20:
            bonus = 10
        elif amount == 50:
            bonus = 30
        elif amount == 100:
            bonus = 70
        elif amount == 200:
            bonus = 200
        elif 50 <= amount < 200:
            bonus = amount * 0.3
        elif 200 <= amount < 500:
            bonus = amount * 0.5
        elif amount >= 500:
            bonus = amount
        else:
            bonus = 0
    elif 50 <= amount < 200:
        bonus = amount * 0.3
    elif 200 <= amount < 500:
        bonus = amount * 0.5
    elif amount >= 500:
        bonus = amount
    else:
        bonus = 0
    return bonus
