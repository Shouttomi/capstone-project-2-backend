import os, requests
from dotenv import load_dotenv
load_dotenv()
ALPHA = os.getenv('ALPHA_VANTAGE_KEY')

def get_stock_price(symbol):
    if not ALPHA:
        return None
    # Simple example using Alpha Vantage (TIME_SERIES_INTRADAY would require parsing)
    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={ALPHA}'
    r = requests.get(url, timeout=10)
    if r.status_code != 200:
        return None
    j = r.json()
    return j.get('Global Quote', {})
def get_crypto_price_coingecko(id='bitcoin'):
    url = f'https://api.coingecko.com/api/v3/simple/price?ids={id}&vs_currencies=inr'
    r = requests.get(url, timeout=10)
    if r.status_code != 200:
        return None
    return r.json()
