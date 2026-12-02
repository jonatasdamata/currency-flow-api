from dotenv import load_dotenv
from os import getenv
from fastapi import HTTPException
import requests
import aiohttp

load_dotenv() # Carrega as variaveis do arquivo .env 
ALPHAVANTAGE_APIKEY = getenv('ALPHAVANTAGE_APIKEY')

# Consulta a cotacao de forma sincrona e converte o valor informado.
def sync_converter(from_currency: str, to_currency: str, price: float):
    # Monta a URL com a moeda de origem, a moeda de destino e a chave da API.
    url = f'https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE&from_currency={from_currency}&to_currency={to_currency}&apikey={ALPHAVANTAGE_APIKEY}'

    # requests realiza uma chamada bloqueante ate receber a resposta.
    try:
        response = requests.get(url=url)

    except Exception as error:
        raise HTTPException(status_code=400, detail=error) 

    # Converte o corpo da resposta em JSON e mostra os dados para depuracao.
    data = response.json()
    print(data)

    # A Alpha Vantage pode responder com uma mensagem de erro em vez da cotacao.
    if "Realtime Currency Exchange Rate" not in data:
        raise HTTPException(status_code=400, detail=f'Realtime Currency Exchange Rate not in response: {data}')

    # Extrai a taxa de cambio e aplica ao valor que o cliente pediu para converter.
    exchange_rate = float(data['Realtime Currency Exchange Rate']['5. Exchange Rate'])

    return price * exchange_rate

# Consulta a cotacao usando I/O assincrono e retorna o valor por moeda de destino.
async def async_converter(from_currency: str, to_currency: str, price: float):
    # A URL usa os mesmos parametros da conversao sincrona.
    url = f'https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE&from_currency={from_currency}&to_currency={to_currency}&apikey={ALPHAVANTAGE_APIKEY}'

    # aiohttp permite aguardar a resposta sem bloquear o event loop.
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url=url) as response:
                data = await response.json()

    except Exception as error:
        raise HTTPException(status_code=400, detail=error) 

    # Confere se a resposta contem os dados de cotacao esperados.
    if "Realtime Currency Exchange Rate" not in data:
        raise HTTPException(status_code=400, detail=f'Realtime Currency Exchange Rate not in response: {data}')

    # Calcula o valor convertido e associa o resultado ao codigo de destino.
    exchange_rate = float(data['Realtime Currency Exchange Rate']['5. Exchange Rate'])

    return {to_currency: price * exchange_rate}