from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.models.request_models import CorrelationRequest
from app.models.response_models import CorrelationResponse
from app.services.worldbank_client import WorldBankClient
from app.services.correlation_service import CorrelationService
from app.api.dependencies import get_worldbank_client, get_correlation_service

router = APIRouter()

@router.post("/", response_model=CorrelationResponse)
async def get_correlation(
    request: CorrelationRequest,
    client: WorldBankClient = Depends(get_worldbank_client),
    corr_service: CorrelationService = Depends(get_correlation_service)
):
    """
    Calcula correlação entre um indicador principal e uma lista de outros indicadores,
    para um país específico, dentro de um intervalo de tempo.
    """
    try:
        # Buscar dados para o indicador principal
        main_data = await client.get_indicator_data(
            indicator=request.main_indicator,
            country=request.country,
            start_date=request.start_date,
            end_date=request.end_date
        )
        # Buscar dados para os demais indicadores
        other_data = {}
        for ind in request.other_indicators:
            data = await client.get_indicator_data(
                indicator=ind,
                country=request.country,
                start_date=request.start_date,
                end_date=request.end_date
            )
            other_data[ind] = data

        # Calcular correlação
        correlations = corr_service.compute_correlation(main_data, other_data)

        return CorrelationResponse(
            main_indicator=request.main_indicator,
            country=request.country,
            start_date=request.start_date,
            end_date=request.end_date,
            correlations=correlations
        )

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))