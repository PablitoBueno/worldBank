from app.services.worldbank_client import WorldBankClient
from app.services.data_processor import DataProcessor
from app.services.ranking_service import RankingService
from app.services.correlation_service import CorrelationService
from app.services.forecast_service import ForecastService

def get_worldbank_client() -> WorldBankClient:
    return WorldBankClient()

def get_data_processor() -> DataProcessor:
    return DataProcessor()

def get_ranking_service() -> RankingService:
    return RankingService()

def get_correlation_service() -> CorrelationService:
    return CorrelationService()

def get_forecast_service() -> ForecastService:
    return ForecastService()