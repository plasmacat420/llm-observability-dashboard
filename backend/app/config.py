from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./llm_obs.db"
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "https://plasmacat420.github.io",
        "https://llm-observability-dashboard.onrender.com",
    ]
    LOG_RETENTION_DAYS: int = 30
    ALERT_CHECK_INTERVAL_SECONDS: int = 60
    DB_PATH: str = "./llm_obs.db"
    AUTO_SEED: bool = False

    class Config:
        env_file = ".env"


settings = Settings()
