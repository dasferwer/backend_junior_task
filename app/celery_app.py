from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "crypto_price_collector",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    timezone="UTC",
    enable_utc=True,
    imports=("app.tasks",),
    beat_schedule={
        "fetch-prices-every-minute": {
            "task": "app.tasks.poll_index_prices",
            "schedule": crontab(minute="*"),
        }
    },
)
