# Importante usar session para que ele faça login só uma vez na API
from requests import Session
from requests.exceptions import ConnectionError, Timeout, TooManyRedirects
from dotenv import load_dotenv
import json
import os
from pprint import pprint

import schedule
import time
from psycopg2 import sql
import psycopg2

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

# Criação de Sessão
session = Session()
session.headers.update(headers)

# Configuração de banco de dados RDS
DB_HOST = os.getenv('DB_HOST')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASS = os.getenv('DB_PASS')

# Função para criar a tabela caso ainda não exista
def criar_tabela():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        cursor = conn.cursor()

        # Criação da tabela
        create_table_query = '''
        CREATE TABLE IF NOT EXISTS bitcoin_quotes (
        id SERIAL PRIMARY KEY,
        price NUMERIC,
        volume_24h NUMERIC,
        market_cap NUMERIC,
        last_updated TIMESTAMP
        );
        '''

        cursor.execute(create_table_query)
        conn.commit()
        cursor.close()
        conn.close()
        print("Tabela criado ou já existente")
    except Exception as e:
        print(f"Erro ao criar a tabela: {e}")    

# Função para salvar os dados no banco de dados
def salvar_no_rds(brl_quote):
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        cursor = conn.cursor()

        # Inserção dos dados na tabela
        insert_query = sql.SQL(
            "INSERT INTO bitcoin_quotes (price, volume_24h, market_cap, last_updated) VALUES (%s, %s, %s, %s)"
        )    
        cursor.execute(insert_query,(
            brl_quote['price'],
            brl_quote['volume_24h'],
            brl_quote['market_cap'],
            brl_quote['last_updated']
        ))    
        conn.commit()
        cursor.close()
        conn.close()

        print("Dados inseridos com sucesso!")

    except Exception as e:
        print(f"Erro ao salvar no banco: {e}")



def consultar_cotacao_bitcoin():
    try:
        response = session.get(url=url, params=parameters)
        data = json.loads(response.text)

        if 'data' in data and 'BTC' in data['data']:
            bitcoin_data = data['data']['BTC']
            brl_quote = bitcoin_data[0]['quote']['BRL']

            # Salvar os dados no banco de dados
            salvar_no_rds(brl_quote)
        else:
            print('Erro ao obter a cotação do Bitcoin:', data['status'].get('error_mensage', 'Erro Desconhecido'))    
    except (ConnectionError, Timeout, TooManyRedirects) as e:
        print(f"Erro na requisição: {e}")

# Criar a tabela no banco de dados
criar_tabela()

# Agendar a função para rodar a cada 15 segundos
schedule.every(15).seconds.do(consultar_cotacao_bitcoin)

# Loop principal para manter o agendamento ativo
print('Iniciando agendamento para cosnultar API a cada 15 segundos...')
while True:
    schedule.run_pending()
    time.sleep(1)

       


