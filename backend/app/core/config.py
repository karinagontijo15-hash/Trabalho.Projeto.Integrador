import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "FinanEasy API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "finaneasy-super-secret-key-change-in-production-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 horas

    # Suporta SQLite local para facilidade de desenvolvimento e PostgreSQL para produção/testes integrados
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "sqlite:///./finaneasy.db"
    )

    model_config = SettingsConfigDict(case_sensitive=True)

settings = Settings()
