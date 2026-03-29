# Para armazenar metadados, se necessário
from pydantic import BaseModel
from typing import Dict

class IndicatorInfo(BaseModel):
    id: str
    name: str
    source: str

class CountryInfo(BaseModel):
    id: str
    name: str
    region: str