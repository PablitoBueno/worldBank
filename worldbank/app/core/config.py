from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    WORLD_BANK_API_URL: str = "https://api.worldbank.org/v2"
    WORLD_BANK_TIMEOUT: int = 30
    CACHE_ENABLED: bool = True
    CACHE_DIR: str = "data/cache"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()