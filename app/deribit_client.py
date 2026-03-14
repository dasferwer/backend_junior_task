import asyncio
from decimal import Decimal

import aiohttp


class DeribitClient:
    def __init__(self, base_url: str, timeout_seconds: int = 10) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = aiohttp.ClientTimeout(total=timeout_seconds)

    async def _fetch_index_price(self, session: aiohttp.ClientSession, ticker: str) -> Decimal:
        url = f"{self._base_url}/get_index_price"
        params = {"index_name": ticker}

        async with session.get(url, params=params) as response:
            response.raise_for_status()
            payload = await response.json()

        try:
            value = payload["result"]["index_price"]
        except (TypeError, KeyError) as exc:
            raise ValueError(f"Unexpected Deribit response for ticker '{ticker}'") from exc

        return Decimal(str(value))

    async def fetch_many(self, tickers: list[str]) -> dict[str, Decimal]:
        normalized = [ticker.lower() for ticker in tickers]

        async with aiohttp.ClientSession(timeout=self._timeout) as session:
            prices = await asyncio.gather(
                *(self._fetch_index_price(session, ticker) for ticker in normalized)
            )

        return dict(zip(normalized, prices, strict=True))
