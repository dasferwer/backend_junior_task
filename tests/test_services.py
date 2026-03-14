from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PriceRecord
from app.services import PriceCollectorService


class FakeDeribitClient:
    async def fetch_many(self, tickers: list[str]) -> dict[str, Decimal]:
        return {ticker: Decimal("123.45") for ticker in tickers}


def test_collect_and_store_saves_records(db_session: Session) -> None:
    service = PriceCollectorService(deribit_client=FakeDeribitClient())

    batch = service.collect_and_store(["btc_usd", "eth_usd"], db_session)

    assert len(batch) == 2

    records = list(db_session.scalars(select(PriceRecord).order_by(PriceRecord.ticker.asc())))
    assert [record.ticker for record in records] == ["btc_usd", "eth_usd"]
    assert all(record.price == Decimal("123.45000000") for record in records)
