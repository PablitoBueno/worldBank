from typing import List, Dict
import pandas as pd
import numpy as np
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import adfuller
from app.core.exceptions import ForecastError

class ForecastService:
    def forecast_var(
        self,
        target_series: List[Dict],
        exogenous_series: Dict[str, List[Dict]],
        forecast_horizon: int
    ) -> List[float]:
        """
        Realiza previsão usando modelo VAR.
        """
        # Construir DataFrame com todas as séries
        data = {}
        
        # Série alvo
        df_target = self._to_dataframe(target_series).rename(columns={'value': 'target'})
        data['target'] = df_target.set_index('year')['target']
        
        # Séries exógenas
        for name, series in exogenous_series.items():
            df = self._to_dataframe(series).rename(columns={'value': name})
            data[name] = df.set_index('year')[name]
        
        # Combinar
        df = pd.DataFrame(data).dropna()
        
        if len(df) < 10:
            raise ForecastError(f"Dados insuficientes para estimar modelo VAR (mínimo 10 observações, obtidas {len(df)})")
        
        # Calcular maxlags baseado no número de observações
        max_lags = min(3, len(df) // (df.shape[1] + 2))
        if max_lags < 1:
            raise ForecastError(f"Número de observações ({len(df)}) muito pequeno para o modelo VAR")
        
        # Verificar estacionariedade e diferenciar se necessário
        df_diff = df.diff().dropna()
        
        # Se ainda tiver poucos dados após diferenciação, usar original
        if len(df_diff) < 5:
            df_diff = df
        
        # Ajustar modelo VAR
        try:
            model = VAR(df_diff)
            results = model.fit(maxlags=max_lags, ic='aic')
            
            # Fazer previsão
            forecast_diff = results.forecast(df_diff.values[-results.k_ar:], steps=forecast_horizon)
            
            # Reverter diferenciação
            last_original = df.values[-1]
            forecast = np.cumsum(np.vstack([last_original, forecast_diff]), axis=0)[1:]
            forecast_target = forecast[:, 0].tolist()
            
            return forecast_target
            
        except Exception as e:
            raise ForecastError(f"Erro no ajuste do modelo VAR: {str(e)}")
    
    def _to_dataframe(self, observations: List[Dict]) -> pd.DataFrame:
        """
        Converte lista de observações em DataFrame com colunas year, value.
        """
        df = pd.DataFrame(observations)
        df['year'] = df['date'].astype(int)
        df['value'] = pd.to_numeric(df['value'], errors='coerce')
        return df[['year', 'value']].dropna()