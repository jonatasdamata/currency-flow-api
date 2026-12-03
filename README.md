# CurrencyFlow API

### API de conversão de moedas com FastAPI

**Autor:** Jonatas da Mata

Converta valores entre moedas usando as cotações da Alpha Vantage. O projeto oferece uma rota síncrona e duas versões assíncronas, além da documentação interativa do FastAPI.

## Recursos

- Converte um valor para uma ou mais moedas.
- Oferece uma rota sequencial e rotas assíncronas que consultam as moedas em paralelo.
- Carrega a chave da Alpha Vantage a partir de um arquivo `.env`.
- Documenta automaticamente a API com Swagger UI.

## Tecnologias

- Python 3.13 ou superior
- FastAPI e Uvicorn
- Poetry
- Alpha Vantage

## Configuração

### 1. Instale as dependências

No PowerShell, na pasta do projeto:

```powershell
poetry install
```

Opcionalmente, ative o ambiente virtual do Poetry:

```powershell
Invoke-Expression (poetry env activate)
```

Também é possível executar os comandos dentro do ambiente sem ativá-lo manualmente, usando `poetry run`.

### 2. Configure a chave da Alpha Vantage

Crie um arquivo `.env` na raiz do projeto, ao lado de `main.py`, e adicione sua chave:

```env
ALPHAVANTAGE_APIKEY=sua_chave_da_alpha_vantage
```

Não compartilhe nem versione a chave. O projeto carrega esse valor com `python-dotenv`.

### 3. Inicie a API

```powershell
poetry run uvicorn main:app --reload
```

O servidor ficará disponível em `http://127.0.0.1:8000`.

## Documentação interativa

Com o servidor em execução, acesse:

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

## Rotas

### Health check

Verifica se a API está em execução:

```http
GET /health
```

Resposta:

```json
{
  "status": "ok"
}
```

### Conversão síncrona

```http
GET /converter/{from_currency}?to_currencies=USD,GBP&price=100
```

Exemplo completo:

```text
http://127.0.0.1:8000/converter/BRL?to_currencies=USD,GBP&price=100
```

As moedas de destino são enviadas como uma lista separada por vírgulas. A rota consulta cada moeda sequencialmente e retorna os valores convertidos em uma lista numérica.

### Conversão assíncrona pela query string

```http
GET /converter/async/{from_currency}?to_currencies=USD,GBP&price=100
```

Exemplo:

```text
http://127.0.0.1:8000/converter/async/BRL?to_currencies=USD,GBP&price=100
```

Essa rota valida os códigos de moeda como três letras maiúsculas e exige um valor maior que zero. As consultas são feitas em paralelo. A resposta contém um objeto por moeda, por exemplo:

Os valores abaixo são ilustrativos e variam conforme a cotação retornada pela Alpha Vantage.

```json
[
  { "USD": 17.89 },
  { "GBP": 13.72 }
]
```

### Conversão assíncrona com corpo JSON

```http
GET /converter/async/v2/{from_currency}
```

Exemplo de URL:

```text
http://127.0.0.1:8000/converter/async/v2/BRL
```

No Postman, selecione **Body → raw → JSON** e envie:

```json
{
  "price": 100,
  "to_currencies": ["USD", "GBP", "EUR"]
}
```

O modelo de entrada valida que `price` seja positivo e que cada moeda tenha três letras maiúsculas. A resposta traz uma mensagem e os valores convertidos no campo `data`:

```json
{
  "message": "...",
  "data": [
    { "USD": 17.89 },
    { "GBP": 13.72 },
    { "EUR": 16.49 }
  ]
}
```

> **Observação:** esta versão recebe um corpo JSON em uma requisição `GET`, conforme a implementação atual. Alguns clientes, proxies ou servidores podem não encaminhar corpos em requisições `GET` de forma consistente.

## Estrutura do projeto

| Arquivo | Responsabilidade |
| --- | --- |
| `main.py` | Cria a aplicação FastAPI e registra as rotas. |
| `routers.py` | Define os endpoints de conversão. |
| `converter.py` | Consulta a Alpha Vantage e calcula os valores convertidos. |
| `schamas.py` | Define e valida os modelos de entrada e saída. |
| `pyproject.toml` | Declara os metadados e as dependências do projeto. |

## Observações

- As conversões dependem da disponibilidade da Alpha Vantage, de uma chave válida e dos limites de uso da conta.
- Reinicie o servidor depois de alterar o `.env`, pois a chave é carregada quando a aplicação importa o módulo de conversão.
