from app.celery_app import celery_app
from app.config import get_settings
from app.database import SessionLocal, init_db
from app.deribit_client import DeribitClient
from app.services import PriceCollectorService


@celery_app.task(name="app.tasks.poll_index_prices")
def poll_index_prices() -> dict[str, int]:
    settings = get_settings()
    init_db()

    client = DeribitClient(base_url=settings.deribit_base_url)
    collector = PriceCollectorService(deribit_client=client)

    with SessionLocal() as session:
        batch = collector.collect_and_store(settings.tickers, session)

    return {"saved_records": len(batch)}
