import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import date
import pandas as pd
from app.core.config import settings
from app.core.exceptions import WorldBankAPIClientError, WorldBankNoDataError

class WorldBankClient:
    def __init__(self):
        self.base_url = settings.WORLD_BANK_API_URL
        self.timeout = settings.WORLD_BANK_TIMEOUT
        self.session = None

    async def _get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session

    async def close(self):
        if self.session:
            await self.session.close()
            self.session = None

    async def _fetch(self, url: str, params: Dict = None) -> Dict:
        session = await self._get_session()
        try:
            async with session.get(url, params=params, timeout=self.timeout) as response:
                if response.status != 200:
                    raise WorldBankAPIClientError(f"HTTP {response.status}: {await response.text()}")
                data = await response.json()
                # O World Bank retorna uma lista: [metadata, dados]
                if isinstance(data, list) and len(data) >= 2:
                    return data[1]  # apenas os dados
                return data
        except asyncio.TimeoutError:
            raise WorldBankAPIClientError("Timeout ao acessar a API do World Bank")
        except Exception as e:
            raise WorldBankAPIClientError(f"Erro na requisição: {str(e)}")

    async def get_indicator_data(
        self,
        indicator: str,
        country: str,
        start_date: date,
        end_date: date
    ) -> List[Dict]:
        """
        Retorna lista de observações para um indicador e país no período.
        """
        url = f"{self.base_url}/country/{country}/indicator/{indicator}"
        params = {
            "format": "json",
            "date": f"{start_date.year}:{end_date.year}",
            "per_page": 10000  # máx
        }
        data = await self._fetch(url, params)
        # data é lista de dicionários com campos: date, value, ...
        if not data:
            raise WorldBankNoDataError(f"Nenhum dado encontrado para {indicator} em {country} no período")
        return data

    async def get_indicator_data_for_all_countries(
        self,
        indicator: str,
        start_date: date,
        end_date: date
    ) -> Dict[str, List[Dict]]:
        """
        Retorna dados para todos os países usando paginação.
        """
        # Primeiro, obter lista de todos os países
        countries_url = f"{self.base_url}/country"
        params = {
            "format": "json",
            "per_page": 10000
        }
        countries_data = await self._fetch(countries_url, params)
        
        # Filtrar apenas países com código ISO (excluir agregados)
        country_codes = []
        for country in countries_data:
            if country.get('region', {}).get('id') != 'NA' and country.get('capitalCity') != '':  # países reais
                country_codes.append(country['id'])
        
        # Buscar dados para cada país
        results = {}
        for country_code in country_codes[:100]:  # Limitar a 100 países para não sobrecarregar
            try:
                data = await self.get_indicator_data(
                    indicator=indicator,
                    country=country_code,
                    start_date=start_date,
                    end_date=end_date
                )
                if data:
                    results[country_code] = data
            except WorldBankNoDataError:
                continue
            except Exception:
                continue
        
        if not results:
            raise WorldBankNoDataError(f"Nenhum dado encontrado para o indicador {indicator} no período")
        
        return results