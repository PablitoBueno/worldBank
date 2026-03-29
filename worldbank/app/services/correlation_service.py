from typing import Dict, List
import pandas as pd
import numpy as np
from app.models.response_models import CorrelationItem

class CorrelationService:
    def compute_correlation(
        self,
        main_series: List[Dict],
        other_series: Dict[str, List[Dict]]
    ) -> List[CorrelationItem]:
        """
        Calcula correlação entre main_series e cada série em other_series.
        """
        # Converter para DataFrames alinhados por ano
        main_df = self._to_dataframe(main_series).rename(columns={'value': 'main'})

        results = []
        for indicator, series in other_series.items():
            other_df = self._to_dataframe(series).rename(columns={'value': indicator})
            merged = pd.merge(main_df, other_df, on='year', how='inner')
            if len(merged) < 2:
                corr = np.nan
            else:
                corr = merged['main'].corr(merged[indicator])
            results.append(CorrelationItem(indicator=indicator, correlation=corr if not np.isnan(corr) else None))

        return results

    def _to_dataframe(self, observations: List[Dict]) -> pd.DataFrame:
        """
        Converte lista de observações em DataFrame com colunas year, value.
        """
        df = pd.DataFrame(observations)
        df['year'] = df['date'].astype(int)
        df['value'] = pd.to_numeric(df['value'], errors='coerce')
        return df[['year', 'value']].dropna()