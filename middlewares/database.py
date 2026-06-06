from aiogram import types
from aiogram.dispatcher.middlewares import BaseMiddleware
from utils.db_api.db_commands import add_user


class GetDBUser(BaseMiddleware):

    async def on_process_message(self, message: types.Message, data: dict):
        if message.content_type == "text":
            if "start" not in message.text:
                data["user"] = await add_user(message.from_user.id, message.from_user.full_name)
            elif "promo" in message.text:
                data["user"] = await add_user(message.from_user.id, message.from_user.full_name)

    async def on_process_callback_query(self, cq: types.CallbackQuery, data: dict):
        data["user"] = await add_user(cq.from_user.id, cq.from_user.full_name)

