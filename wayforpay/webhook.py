import datetime
import json
from contextlib import suppress
import re

import aiohttp
import asyncio

import asyncpg
from aiogram import Bot
from aiohttp import web

from data.texts import TOP_UP_SUCCESS_MESSAGE
from utils.db_api import db_commands
from data import config
from utils.db_api.db_commands import get_referrer, add_bonus
from wayforpay.bonus_system import get_bonus
from wayforpay.utils import generate_signature
import logging

logging.basicConfig(format=u'%(filename)s [LINE:%(lineno)d] #%(levelname)-8s [%(asctime)s]  %(message)s',
                    level=logging.INFO,
                    # level=logging.DEBUG,
                    )


def check_signature(response):
    sign = ";".join(
        response.get(key)
        for key in [
            "merchantAccount",
            "orderReference",
            "amount",
            "currency",
            "authCode",
            "cardPan",
            "transactionStatus",
            "reasonCode",
        ]
    )

    signature = generate_signature(config.WAYFORPAY_SECRET_KEY, sign)
    merchantSignature = response.get("merchantSignature")
    logging.info(f"signature: {signature} == {merchantSignature}")
    return merchantSignature == signature


async def waforpay_webhook(request):
    request: aiohttp.web.Request

    data = await request.post()
    for key, value in data.items():
        try:
            data = json.loads(key)
        except json.decoder.JSONDecodeError as err:
            logging.error(f"json.decoder.JSONDecodeError: {err}. DATA: {data}")
            data = json.loads(repair(key))
            # return

    logging.info(f"data = {data}")
    amount = int(data.get("amount"))
    order_id = data.get("orderReference")
    transactionStatus = data.get("transactionStatus")
    telegram_id = int(order_id.split("-")[0])
    referrer = await get_referrer(telegram_id)
    if transactionStatus == "Approved":
        bonus = await get_bonus(amount)
        with suppress(asyncpg.exceptions.UniqueViolationError):
            await db_commands.top_up(telegram_id, amount=amount, order_id=f"{order_id}-t")

            if bonus:
                await db_commands.add_bonus(telegram_id, bonus_amount=bonus, order_id=f"{order_id}-b")
            await bot.send_message(telegram_id,
                                   TOP_UP_SUCCESS_MESSAGE.format(new_amount=amount + bonus))

        if referrer:
            await add_bonus(referrer, amount // 10, f"{order_id}-ref", transaction_type='Бонус за пополнение реферала')
            await bot.send_message(referrer, f'Ваш реферал пополнив рахунок на {amount} и '
                                             f'вы отримуєте бонусом {amount // 10} грн')

    response_data = generate_response(data)
    logging.info(f"response data: {response_data}")
    return web.json_response(response_data)


async def init_app(loop):
    app = web.Application(loop=loop)
    app.router.add_post('/wayforpay', waforpay_webhook)
    return app


def generate_response(response):
    time = int(datetime.datetime.now().timestamp())
    data = dict(
        orderReference=response.get("orderReference"),
        status="accept",
        time=time,
    )
    sign = ";".join(str(value) for key, value in data.items())
    signature = generate_signature(config.WAYFORPAY_SECRET_KEY, sign)
    data.update(signature=signature)
    return data


invalid_escape = re.compile(r'\\[0-7]{1,3}')  # up to 3 digits for byte values up to FF


def replace_with_byte(match):
    return chr(int(match.group(0)[1:], 8))


def repair(brokenjson):
    return invalid_escape.sub(replace_with_byte, brokenjson)


#
# Документация
# http://gino.fantix.pro/en/latest/tutorials/tutorial.html

async def create_db():
    # Устанавливаем связь с базой данных
    await db_commands.db.set_bind(config.POSTGRES_URI)


loop = asyncio.get_event_loop()
bot = Bot(token=config.BOT_TOKEN, loop=loop)
loop.run_until_complete(create_db())
app = loop.run_until_complete(init_app(loop))
web.run_app(app, host='0.0.0.0', port=6663)
