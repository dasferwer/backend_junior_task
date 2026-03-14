import asyncio
import time
from decimal import Decimal

from sqlalchemy.orm import Session

from app.deribit_client import DeribitClient
from app.repositories import PriceRepository


class PriceCollectorService:
    def __init__(self, deribit_client: DeribitClient) -> None:
        self._deribit_client = deribit_client

    def collect_prices(self, tickers: list[str]) -> dict[str, Decimal]:
        return asyncio.run(self._deribit_client.fetch_many(tickers))

    def collect_and_store(self, tickers: list[str], session: Session) -> list[tuple[str, Decimal, int]]:
        prices = self.collect_prices(tickers)
        current_ts = int(time.time())
        batch = [(ticker, price, current_ts) for ticker, price in prices.items()]

        repository = PriceRepository(session)
        repository.save_batch(batch)
        return batch
