from data import config
from data.config import WEBHOOK_PATH, WEBAPP_HOST, WEBAPP_PORT, WEBHOOK_URL
from loader import ssl_context, SSL_CERTIFICATE, db
from utils.db_api import database


async def on_startup(dp):
    await dp.bot.set_webhook(
        url=WEBHOOK_URL,
        certificate=SSL_CERTIFICATE
    )

    await database.create_db()

    import filters
    import middlewares
    filters.setup(dp)
    middlewares.setup(dp)

    from utils.notify_admins import on_startup_notify
    await on_startup_notify(dp)


if __name__ == '__main__':
    from aiogram import executor
    from handlers import dp
    if not config.TEST:
        executor = executor.start_webhook(dispatcher=dp,
                                          webhook_path=WEBHOOK_PATH,
                                          on_startup=on_startup,
                                          skip_updates=False,
                                          host=WEBAPP_HOST,
                                          port=WEBAPP_PORT,
                                          ssl_context=ssl_context,
                                          access_log=None)
    else:
        executor.start_polling(dp, skip_updates=True, on_startup=on_startup)