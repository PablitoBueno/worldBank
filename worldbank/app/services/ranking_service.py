from typing import List, Dict, Optional
import pandas as pd
from app.core.exceptions import WorldBankNoDataError
from app.models.response_models import CountryRank

class RankingService:
    def compute_ranking(
        self,
        data: Dict[str, List[Dict]],  # país -> lista de observações
        top_n: int,
        sort_by: str,
        year: Optional[int] = None
    ) -> List[CountryRank]:
        """
        Calcula ranking com base nos dados.
        
        Args:
            data: Dicionário com dados por país
            top_n: Número de países a retornar
            sort_by: Critério de ordenação ('last_value' ou 'average')
            year: Ano específico (se None, usa último ano disponível)
        
        Returns:
            Lista de CountryRank ordenada decrescentemente
        """
        ranking = []
        
        for country, observations in data.items():
            if not observations:
                continue
            
            if year is not None:
                # Filtrar observações do ano específico
                obs_for_year = [obs for obs in observations if int(obs['date']) == year]
                if obs_for_year:
                    value = obs_for_year[0]['value']
                    if value is not None:  # Ignorar valores nulos
                        ranking.append(CountryRank(
                            country=country, 
                            value=value, 
                            year=year
                        ))
            else:
                # Usar último valor disponível
                # Ordenar por data e pegar o mais recente
                sorted_obs = sorted(observations, key=lambda x: int(x['date']), reverse=True)
                for obs in sorted_obs:
                    value = obs['value']
                    if value is not None:  # Pega o primeiro valor não nulo encontrado
                        ranking.append(CountryRank(
                            country=country, 
                            value=value, 
                            year=int(obs['date'])
                        ))
                        break
        
        if not ranking:
            raise WorldBankNoDataError("Nenhum dado válido encontrado para gerar ranking")
        
        # Ordenar decrescente (maiores valores primeiro)
        ranking.sort(key=lambda x: x.value if x.value is not None else -float('inf'), reverse=True)
        
        # Retornar os top N
        return ranking[:top_n]
    
    def compute_ranking_by_average(
        self,
        data: Dict[str, List[Dict]],
        top_n: int,
        start_year: int,
        end_year: int
    ) -> List[CountryRank]:
        """
        Calcula ranking baseado na média do período.
        
        Args:
            data: Dicionário com dados por país
            top_n: Número de países a retornar
            start_year: Ano inicial do período
            end_year: Ano final do período
        
        Returns:
            Lista de CountryRank ordenada decrescentemente pela média
        """
        ranking = []
        
        for country, observations in data.items():
            if not observations:
                continue
            
            # Filtrar observações no período
            period_obs = [
                obs for obs in observations 
                if start_year <= int(obs['date']) <= end_year and obs['value'] is not None
            ]
            
            if period_obs:
                # Calcular média
                values = [obs['value'] for obs in period_obs]
                avg_value = sum(values) / len(values)
                
                ranking.append(CountryRank(
                    country=country,
                    value=avg_value,
                    year=None  # Média não tem ano específico
                ))
        
        if not ranking:
            raise WorldBankNoDataError("Nenhum dado válido encontrado para gerar ranking por média")
        
        # Ordenar decrescente
        ranking.sort(key=lambda x: x.value if x.value is not None else -float('inf'), reverse=True)
        
        return ranking[:top_n]