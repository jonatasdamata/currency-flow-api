from asyncio import gather
from fastapi import APIRouter, Path, Query
from converter import sync_converter, async_converter
from schemas import ConverterInput, ConverterOutput

# Todas as rotas deste arquivo usam o prefixo /converter.
router = APIRouter(prefix='/converter')

# Rota sincrona: a moeda de origem vem do caminho; 
# moedas de destino e valor vêm da query string, por exemplo: ?to_currencies=USD,EUR&price=5.5.
@router.get('/{from_currency}')
def converter(from_currency: str, to_currencies: str, price: float):
    # Separa a lista recebida como texto em codigos individuais.
    currencies = to_currencies.split(',')

    result = []

    # Consulta cada moeda uma de cada vez usando a função sincrona.
    for currency in currencies:
        response = sync_converter(
            from_currency=from_currency,
            to_currency=currency,
            price=price
        )
        result.append(response)

    # Retorna os valores convertidos na mesma ordem das moedas solicitadas.
    return result

# Rota assincrona: recebe as moedas de destino na query string, separadas
# por virgulas, e valida o formato dos codigos e o valor antes de executar.
@router.get('/async/{from_currency}')
async def async_converter_router(
    # Path e Query declaram de onde vem cada parametro e suas restricoes.
    from_currency: str = Path(max_length=3, pattern='^[A-Z]{3}$'),
    to_currencies: str = Query(max_length=50, pattern='^[A-Z]{3}(,[A-Z]{3})*$'),
    price: float = Query(gt=0)
):
    # Converte o texto da query em uma lista de codigos de moeda.
    currencies = to_currencies.split(',')

    coroutines = []

    # Cria uma operacao assincrona para cada moeda solicitada.
    for currency in currencies:
        coro =  async_converter(
            from_currency=from_currency,
            to_currency=currency,
            price=price
        )
        coroutines.append(coro)

    # Aguarda todas as consultas em paralelo; os resultados mantem a ordem em que as coroutines foram fornecidas.
    result = await gather(*coroutines)

    return result

# Versao que recebe os dados no corpo da requisicao, validados pelo modelo
# ConverterInput, e formata a resposta conforme ConverterOutput.
@router.get('/async/v2/{from_currency}', response_model=ConverterOutput)
async def async_converter_router(
    body: ConverterInput,
    # A moeda de origem continua sendo informada no caminho da URL.
    from_currency: str = Path(max_length=3, pattern='^[A-Z]{3}$'),
):
    # Le os campos ja validados pelo modelo de entrada.
    to_currencies = body.to_currencies
    price = body.price

    coroutines = []

    # Agenda uma conversao assincrona para cada codigo do corpo da requisicao.
    for currency in to_currencies:
        coro =  async_converter(
            from_currency=from_currency,
            to_currency=currency,
            price=price
        )
        
        coroutines.append(coro)

    # Espera todas as consultas terminarem antes de montar a resposta.
    result = await gather(*coroutines)

    # O response_model valida e documenta o formato enviado ao cliente.
    return ConverterOutput(
        message='sucess',
        data=result
    )

