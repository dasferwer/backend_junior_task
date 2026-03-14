from decimal import Decimal

from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from app.models import PriceRecord


class PriceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save_batch(self, batch: list[tuple[str, Decimal, int]]) -> list[PriceRecord]:
        entities = [PriceRecord(ticker=ticker, price=price, timestamp=ts) for ticker, price, ts in batch]
        self._session.add_all(entities)
        self._session.commit()
        for entity in entities:
            self._session.refresh(entity)
        return entities

    def get_all_by_ticker(self, ticker: str) -> list[PriceRecord]:
        query: Select[tuple[PriceRecord]] = (
            select(PriceRecord)
            .where(PriceRecord.ticker == ticker)
            .order_by(PriceRecord.timestamp.asc(), PriceRecord.id.asc())
        )
        return list(self._session.scalars(query))

    def get_latest_by_ticker(self, ticker: str) -> PriceRecord | None:
        query: Select[tuple[PriceRecord]] = (
            select(PriceRecord)
            .where(PriceRecord.ticker == ticker)
            .order_by(desc(PriceRecord.timestamp), desc(PriceRecord.id))
            .limit(1)
        )
        return self._session.scalars(query).first()

    def get_by_ticker_and_range(
        self,
        ticker: str,
        *,
        from_ts: int | None,
        to_ts: int | None,
    ) -> list[PriceRecord]:
        query = select(PriceRecord).where(PriceRecord.ticker == ticker)
        if from_ts is not None:
            query = query.where(PriceRecord.timestamp >= from_ts)
        if to_ts is not None:
            query = query.where(PriceRecord.timestamp <= to_ts)

        query = query.order_by(PriceRecord.timestamp.asc(), PriceRecord.id.asc())
        return list(self._session.scalars(query))
