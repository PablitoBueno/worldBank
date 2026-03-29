from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.models.request_models import RankingRequest
from app.models.response_models import RankingResponse, CountryRank
from app.services.worldbank_client import WorldBankClient
from app.services.ranking_service import RankingService
from app.api.dependencies import get_worldbank_client, get_ranking_service
from app.core.exceptions import WorldBankAPIClientError, WorldBankNoDataError

router = APIRouter()

@router.post("/", response_model=RankingResponse)
async def get_ranking(
    request: RankingRequest,
    client: WorldBankClient = Depends(get_worldbank_client),
    ranking_service: RankingService = Depends(get_ranking_service)
):
    """
    Obtém ranking de países para um indicador em um intervalo de tempo.
    Retorna os top N países ordenados pelo valor médio ou pelo último ano disponível.
    """
    try:
        # Buscar dados do indicador para todos os países
        raw_data = await client.get_indicator_data_for_all_countries(
            indicator=request.indicator,
            start_date=request.start_date,
            end_date=request.end_date
        )
        # Processar dados para ranking
        ranking = ranking_service.compute_ranking(
            data=raw_data,
            top_n=request.top_n,
            sort_by=request.sort_by,
            year=request.year
        )
        return RankingResponse(
            indicator=request.indicator,
            start_date=request.start_date,
            end_date=request.end_date,
            ranking=ranking
        )

    except WorldBankAPIClientError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except WorldBankNoDataError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))