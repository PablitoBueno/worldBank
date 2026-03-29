from typing import List, Dict, Optional
import pandas as pd
from app.models.response_models import IndicatorTimeSeries

class DataProcessor:
    def process_time_series(self, raw_data: List[Dict]) -> IndicatorTimeSeries:
        """
        Converte lista de observações da API em série temporal contínua.
        """
        # Extrair anos e valores
        years = []
        values = []
        for obs in raw_data:
            year = int(obs['date'])
            value = obs['value']
            years.append(year)
            values.append(value if value is not None else None)

        # Ordenar por ano
        sorted_pairs = sorted(zip(years, values))
        years_sorted = [y for y, _ in sorted_pairs]
        values_sorted = [v for _, v in sorted_pairs]

        return IndicatorTimeSeries(years=years_sorted, values=values_sorted)

    def to_dataframe(self, series: IndicatorTimeSeries) -> pd.DataFrame:
        """
        Converte para pandas DataFrame.
        """
        return pd.DataFrame({'year': series.years, 'value': series.values})