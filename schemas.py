import re
from pydantic import BaseModel, Field, field_validator
from typing import List

# Define e valida os dados esperados no corpo de entrada da rota async/v2.
class ConverterInput(BaseModel):
    # O valor da conversao precisa ser positivo.
    price: float = Field(gt=0)

    # Lista de codigos de moeda que o cliente quer receber.
    to_currencies: List[str]

    # Garante que cada moeda tenha exatamente tres letras maiusculas.
    @field_validator('to_currencies')
    def validate_to_currencies(cls, value):
        for currency in value:
            if not re.match('^[A-Z]{3}$', currency):
                raise ValueError(f'Invalid currency: {currency}')
        return value

# Define o formato da resposta enviada pela rota async/v2.
class ConverterOutput(BaseModel):
    message: str
    # Cada item associa um codigo de moeda ao valor convertido.
    data: List[dict[str, float]]
