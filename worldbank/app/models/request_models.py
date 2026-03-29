from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import date

class IndicatorDataRequest(BaseModel):
    indicator: str = Field(..., description="Código do indicador (ex: NY.GDP.MKTP.CD)")
    countries: List[str] = Field(..., description="Lista de códigos de país (ISO 3166-1 alpha-3)", max_items=10)
    start_date: date = Field(..., description="Data inicial (YYYY-MM-DD)")
    end_date: date = Field(..., description="Data final (YYYY-MM-DD)")

    @field_validator("start_date", "end_date")
    def validate_dates(cls, v):
        if v.year < 1960 or v.year > 2025:  # Dados do WB geralmente a partir de 1960
            raise ValueError("Ano deve estar entre 1960 e 2025")
        return v

class RankingRequest(BaseModel):
    indicator: str
    start_date: date
    end_date: date
    top_n: int = Field(10, ge=1, le=100)
    sort_by: str = Field("last_value", description="Critério: 'last_value' ou 'average'")
    year: Optional[int] = Field(None, description="Se sort_by='last_value', pode especificar o ano")

class CorrelationRequest(BaseModel):
    main_indicator: str
    other_indicators: List[str] = Field(..., max_items=20)
    country: str
    start_date: date
    end_date: date

class ForecastRequest(BaseModel):
    target_indicator: str
    exogenous_indicators: List[str] = Field(..., max_items=10)
    country: str
    start_date: date
    end_date: date
    forecast_horizon: int = Field(5, ge=1, le=10)