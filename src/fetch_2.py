# Importante usar session para que ele faça login só uma vez na API
from requests import Session
from requests.exceptions import ConnectionError, Timeout, TooManyRedirects
from dotenv import load_dotenv
import json
import os
from pprint import pprint
import pandas as pd

load_dotenv()

url = 'https://pro-api.coinmarketcap.com/v2/cryptocurrency/quotes/latest'

parameters = {
    'symbol': 'BTC', # Identificando o Bitcoin pelo simbolo
    'convert': 'BRL' # Convertendo a contação para USD
}

headers = {
    'Accepts': 'application/json',
    'X-CMC_PRO_API_KEY': os.getenv('CMC_API_KEY'), # Obtendo a chave do .env
}

session = Session()
session.headers.update(headers)

response = session.get(url=url, params=parameters)
data = json.loads(response.text)
bitcoin_data = data['data']['BTC']
brl_quote = [{
    "price": item.get('quote').get('BRL').get('price'),
    "last_updated": item.get('quote').get('BRL').get('last_updated'),
    "volume_24h": item.get('quote').get('BRL').get('volume_24h'),
    "market_cap": item.get('quote').get('BRL').get('market_cap')

    }
    for item in bitcoin_data
    ]
df = pd.DataFrame(brl_quote)


# brl_quote = bitcoin_data.get('quote',[])
# brl_quote = bitcoin_data.get('BRL',[])
#response = json.dump(response)
# pprint(brl_quote['price'])
# pprint(brl_quote['last_updated'])
# pprint(brl_quote['volume_24h'])
# pprint(brl_quote['market_cap'])

pprint(df)