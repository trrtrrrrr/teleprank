import json
import os

from dotenv import load_dotenv

load_dotenv()

MAINTENANCE = False

BINOTEL_KEY = str(os.getenv("BINOTEL_KEY"))
BINOTEL_SECRET = str(os.getenv("BINOTEL_SECRET"))
MERCHANT_ACCOUNT_ID = str(os.getenv("WAYFORPAY_MERCHANT_KEY"))
WAYFORPAY_SECRET_KEY = str(os.getenv("WAYFORPAY_SECRET_KEY"))
DATABASE = os.getenv("DB_NAME")
REDIS_PASS = os.getenv("redis_password")
PGUSER = os.getenv("PGUSER")
BOT_TOKEN = str(os.getenv("BOT_TOKEN"))
PGPASSWORD = os.getenv("PGPASSWORD")
DB_PORT = os.getenv("DB_PORT")
admins = list(map(int, os.getenv("ADMIN_IDS")))
ip = os.getenv("ip")
POSTGRES_URI = f"postgresql://{PGUSER}:{PGPASSWORD}@pg_database:{DB_PORT}/{DATABASE}"


aiogram_redis = {
    'host': ip,
}

redis = {
    'address': (ip, 6379),
    'encoding': 'utf8'
}

# webhook settings
WEBHOOK_HOST = f"https://{ip}"
WEBHOOK_PORT = 8443
WEBHOOK_PATH = f"/bot/{BOT_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}:{WEBHOOK_PORT}{WEBHOOK_PATH}"
webhook_url = f"http://{ip}:6663/wayforpay"

# webserver settings
WEBAPP_HOST = '0.0.0.0'  # or ip
WEBAPP_PORT = os.getenv("WEBAPP_PORT")

WEBHOOK_SSL_CERT = "webhook_cert.pem"
WEBHOOK_SSL_PRIV = "webhook_pkey.pem"

list_of_voice_files: dict = json.loads(open("data/audios.json", "r").read())

pranks_categories = list_of_voice_files.keys()


