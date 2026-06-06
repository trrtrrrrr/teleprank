import logging
from datetime import datetime

from utils.db_api.db_commands import get_constant_value


def is_weekend():
    if 4 <= datetime.now().weekday() <= 6:
        return True


async def is_special_day():
    ENABLE_DOUBLE_BONUS = await get_constant_value("ENABLE_DOUBLE_BONUS")
    return datetime.now().date() == datetime(2020, 10, 14).date() or ENABLE_DOUBLE_BONUS


