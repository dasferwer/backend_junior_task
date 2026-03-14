from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/crypto_prices"

    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    deribit_base_url: str = "https://www.deribit.com/api/v2/public"
    poll_tickers: str = "btc_usd,eth_usd"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def tickers(self) -> list[str]:
        return [ticker.strip().lower() for ticker in self.poll_tickers.split(",") if ticker.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
