# Importante usar session para que ele faça login só uma vez na API
from requests import Session
from requests.exceptions import ConnectionError, Timeout, TooManyRedirects
from dotenv import load_dotenv
import json
import os
from pprint import pprint
import pandas as pd
import schedule
import time
import csv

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

def consultar_cotacao_bitcoin():
    try:
        response = session.get(url=url, params=parameters)
        data = json.loads(response.text)

        if 'data' in data and 'BTC' in data['data']:
            bitcoin_data = data['data']['BTC']
            brl_quote = bitcoin_data[0]['quote']['BRL']

            # Escreve
            # with open('bitcoin.csv', 'w', newline='') as csvfile:

            # Append
            with open('bitcoin.csv', 'a', newline='') as csvfile:

                spamwriter = csv.writer(csvfile, delimiter=';', quotechar='"',quoting=csv.QUOTE_MINIMAL)

                # Criando o writer para escrever csv
                # Só utiliza na escrita e não mais no append
                #spamwriter.writerow(['Price','Volume 24h','Market Cap','Last updated'])

                # Escrevendo os dados do dicionario brl_quote
                spamwriter.writerow([brl_quote['price'],brl_quote['volume_24h'],brl_quote['market_cap'],brl_quote['last_updated']])

            # print(f"Última cotação do Bitcoin: ${brl_quote['price']:.2f} BRL")
            # print(f"Volume 24h: ${brl_quote['volume_24h']:.2f} BRL")
            # print(f"Market Cap: ${brl_quote['market_cap']:.2f} BRL")
            # print(f"Última atualização: {brl_quote['last_updated']}")
        else:
            print('Erro ao obter a cotação do Bitcoin:', data['status'].get('error_mensage', 'Erro Desconhecido'))    
    except (ConnectionError, Timeout, TooManyRedirects) as e:
        print(f"Erro na requisição: {e}")
#consultar_cotacao_bitcoin()
schedule.every(15).seconds.do(consultar_cotacao_bitcoin)

print('Iniciando agendamento para cosnultar API a cada 5 segundos...')
while True:
    schedule.run_pending()
    time.sleep(1)

       


