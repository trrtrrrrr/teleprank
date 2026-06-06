import ssl

from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.redis import RedisStorage2

from data import config
from data.config import WEBHOOK_SSL_CERT, WEBHOOK_SSL_PRIV
from utils.db_api.database import db
from utils.voice_calls_binotel import Binotel
from wayforpay import WayForPay

bot = Bot(token=config.BOT_TOKEN, parse_mode=types.ParseMode.HTML)
storage = RedisStorage2(host="redis", password=config.REDIS_PASS)
dp = Dispatcher(bot, storage=storage)
binotel = Binotel(
    key=config.BINOTEL_KEY,
    secret=config.BINOTEL_SECRET
)
wp = WayForPay(merchant_account=config.MERCHANT_ACCOUNT_ID,
               merchant_key=config.WAYFORPAY_SECRET_KEY,
               merchant_domain="http://t.me/YOUR_BOT",
               webhook_url=config.webhook_url)

ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
SSL_CERTIFICATE = open(WEBHOOK_SSL_CERT, "rb").read()
ssl_context.load_cert_chain(WEBHOOK_SSL_CERT, WEBHOOK_SSL_PRIV)

__all__ = ["bot", "dp", "db", "binotel", "wp", "ssl_context", "SSL_CERTIFICATE"]
