import os
from dotenv import load_dotenv
load_dotenv()

MYSQL_URI = os.getenv('MYSQL_URI')
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
ALPHA_VANTAGE_KEY = os.getenv('ALPHA_VANTAGE_KEY')
