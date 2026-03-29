from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.models.request_models import IndicatorDataRequest
from app.models.response_models import IndicatorDataResponse, IndicatorTimeSeries
from app.services.worldbank_client import WorldBankClient
from app.services.data_processor import DataProcessor
from app.api.dependencies import get_worldbank_client, get_data_processor
from app.core.exceptions import WorldBankAPIClientError, WorldBankNoDataError

router = APIRouter()

@router.post("/indicator", response_model=IndicatorDataResponse)
async def get_indicator_data(
    request: IndicatorDataRequest,
    client: WorldBankClient = Depends(get_worldbank_client),
    processor: DataProcessor = Depends(get_data_processor)
):
    """
    Obtém série temporal para um indicador e lista de países.
    Permite até 10 países simultaneamente.
    """
    if len(request.countries) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Máximo de 10 países permitidos por requisição"
        )

    try:
        # Buscar dados de todos os países em uma única chamada? Melhor fazer em paralelo
        all_data = {}
        for country in request.countries:
            raw_data = await client.get_indicator_data(
                indicator=request.indicator,
                country=country,
                start_date=request.start_date,
                end_date=request.end_date
            )
            # Processar dados
            processed = processor.process_time_series(raw_data)
            all_data[country] = processed

        # Construir resposta
        return IndicatorDataResponse(
            indicator=request.indicator,
            start_date=request.start_date,
            end_date=request.end_date,
            series=all_data
        )

    except WorldBankAPIClientError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except WorldBankNoDataError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))