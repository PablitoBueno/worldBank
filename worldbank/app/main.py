from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import data, ranking, correlation, forecast, health
from app.core.config import settings
from app.core.logging import setup_logging

# Configurar logging
setup_logging()

app = FastAPI(
    title="World Bank API",
    description="API para dados do World Bank",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, restringir
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(data.router, prefix="/api/v1/data", tags=["Data"])
app.include_router(ranking.router, prefix="/api/v1/ranking", tags=["Ranking"])
app.include_router(correlation.router, prefix="/api/v1/correlation", tags=["Correlation"])
app.include_router(forecast.router, prefix="/api/v1/forecast", tags=["Forecast"])