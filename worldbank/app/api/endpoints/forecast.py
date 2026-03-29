from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.models.request_models import ForecastRequest
from app.models.response_models import ForecastResponse
from app.services.worldbank_client import WorldBankClient
from app.services.forecast_service import ForecastService
from app.api.dependencies import get_worldbank_client, get_forecast_service
from app.core.exceptions import WorldBankAPIClientError, WorldBankNoDataError, ForecastError

router = APIRouter()

@router.post("/", response_model=ForecastResponse)
async def get_forecast(
    request: ForecastRequest,
    client: WorldBankClient = Depends(get_worldbank_client),
    forecast_service: ForecastService = Depends(get_forecast_service)
):
    """
    Realiza previsão VAR para um indicador alvo de um país,
    utilizando dados históricos do indicador e de outros indicadores.
    """
    try:
        # Buscar dados para o indicador alvo
        target_data = await client.get_indicator_data(
            indicator=request.target_indicator,
            country=request.country,
            start_date=request.start_date,
            end_date=request.end_date
        )
        # Buscar dados para outros indicadores
        exogenous_data = {}
        for ind in request.exogenous_indicators:
            data = await client.get_indicator_data(
                indicator=ind,
                country=request.country,
                start_date=request.start_date,
                end_date=request.end_date
            )
            exogenous_data[ind] = data

        # Fazer previsão
        forecast_values = forecast_service.forecast_var(
            target_series=target_data,
            exogenous_series=exogenous_data,
            forecast_horizon=request.forecast_horizon
        )

        return ForecastResponse(
            country=request.country,
            target_indicator=request.target_indicator,
            start_date=request.start_date,
            end_date=request.end_date,
            forecast_horizon=request.forecast_horizon,
            forecast_values=forecast_values
        )

    except WorldBankAPIClientError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except WorldBankNoDataError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ForecastError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))