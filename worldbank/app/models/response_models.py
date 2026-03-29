from pydantic import BaseModel
from typing import Dict, List, Union, Optional
from datetime import date

class IndicatorTimeSeries(BaseModel):
    years: List[int]
    values: List[Optional[float]]

class IndicatorDataResponse(BaseModel):
    indicator: str
    start_date: date
    end_date: date
    series: Dict[str, IndicatorTimeSeries]  # país -> série

class CountryRank(BaseModel):
    country: str
    value: float
    year: Optional[int] = None

class RankingResponse(BaseModel):
    indicator: str
    start_date: date
    end_date: date
    ranking: List[CountryRank]

class CorrelationItem(BaseModel):
    indicator: str
    correlation: float

class CorrelationResponse(BaseModel):
    main_indicator: str
    country: str
    start_date: date
    end_date: date
    correlations: List[CorrelationItem]

class ForecastResponse(BaseModel):
    country: str
    target_indicator: str
    start_date: date
    end_date: date
    forecast_horizon: int
    forecast_values: List[float]