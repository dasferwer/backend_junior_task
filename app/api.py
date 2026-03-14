from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_session
from app.repositories import PriceRepository
from app.schemas import PriceRecordRead

router = APIRouter(prefix="/prices", tags=["prices"])


def get_repository(session: Session = Depends(get_session)) -> PriceRepository:
    return PriceRepository(session)


@router.get("", response_model=list[PriceRecordRead])
def get_prices(
    ticker: str = Query(..., min_length=3),
    repository: PriceRepository = Depends(get_repository),
) -> list[PriceRecordRead]:
    return repository.get_all_by_ticker(ticker.lower())


@router.get("/latest", response_model=PriceRecordRead)
def get_latest_price(
    ticker: str = Query(..., min_length=3),
    repository: PriceRepository = Depends(get_repository),
) -> PriceRecordRead:
    record = repository.get_latest_by_ticker(ticker.lower())
    if record is None:
        raise HTTPException(status_code=404, detail="Price not found for ticker")
    return record


@router.get("/by-date", response_model=list[PriceRecordRead])
def get_prices_by_date(
    ticker: str = Query(..., min_length=3),
    from_ts: int | None = Query(default=None, description="Unix timestamp start"),
    to_ts: int | None = Query(default=None, description="Unix timestamp end"),
    repository: PriceRepository = Depends(get_repository),
) -> list[PriceRecordRead]:
    if from_ts is None and to_ts is None:
        raise HTTPException(
            status_code=422,
            detail="At least one of from_ts or to_ts must be provided",
        )

    if from_ts is not None and to_ts is not None and from_ts > to_ts:
        raise HTTPException(status_code=422, detail="from_ts must be less than or equal to to_ts")

    return repository.get_by_ticker_and_range(ticker.lower(), from_ts=from_ts, to_ts=to_ts)
