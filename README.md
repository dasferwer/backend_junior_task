# Backend Junior Test Task (Deribit + FastAPI)

Сервис собирает `btc_usd` и `eth_usd` index price с Deribit каждую минуту и сохраняет в PostgreSQL.  
Поверх данных поднимается внешнее API на FastAPI.

## Реализовано

- Клиент Deribit на `aiohttp`
- Периодический сбор через `Celery Beat` (раз в минуту)
- Хранение в PostgreSQL: тикер, цена, время в UNIX timestamp
- FastAPI GET-методы с обязательным query-параметром `ticker`:
  - `GET /prices` - все сохраненные данные по валюте
  - `GET /prices/latest` - последняя цена
  - `GET /prices/by-date` - цены с фильтром по дате (`from_ts`, `to_ts`)
- Unit-тесты основных методов API
- Docker Compose для локального разворота (основной и 2-контейнерный варианты)

## Стек

- Python 3.11+
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL
- Celery + Redis
- aiohttp
- pytest

## Быстрый старт (Docker)

1. Создать `.env`:

```bash
cp .env.example .env
```

2. Запустить сервисы:

```bash
docker compose up --build
```

3. Проверить API:

- Swagger: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

## Вариант ровно с 2 контейнерами (app + db)

Для соответствия необязательному пункту из задания добавлен отдельный compose:

```bash
docker compose -f docker-compose.two-containers.yml up --build
```

В этом режиме API и Celery (worker+beat) запускаются внутри одного контейнера `app`, а база данных в отдельном контейнере `db`.

## Локальный запуск без Docker

1. Установить зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

2. Поднять PostgreSQL и Redis (локально или в Docker).

3. Экспортировать env-переменные (минимум `DATABASE_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`).

4. Запуск API:

```bash
uvicorn app.main:app --reload
```

5. Запуск Celery worker:

```bash
celery -A app.celery_app:celery_app worker --loglevel=info
```

6. Запуск Celery beat:

```bash
celery -A app.celery_app:celery_app beat --loglevel=info
```

## API примеры

Все методы требуют `ticker`:

```bash
curl "http://localhost:8000/prices?ticker=btc_usd"
curl "http://localhost:8000/prices/latest?ticker=eth_usd"
curl "http://localhost:8000/prices/by-date?ticker=btc_usd&from_ts=1710000000&to_ts=1710003600"
```

## Unit tests

```bash
pytest
```

## Design decisions

1. `ticker` хранится в lowercase для единообразия запросов.
2. Для хранения времени выбран `UNIX timestamp`, как указано в задании.
3. Для периодики использован `Celery Beat + Worker`, что изолирует планирование от HTTP API.
4. Клиент Deribit реализован через `aiohttp`, чтобы снизить накладные расходы при I/O запросах.
5. Слой репозитория вынесен отдельно от API, чтобы упростить тестирование и поддержку.

## Структура проекта

```text
app/
  api.py
  celery_app.py
  config.py
  database.py
  deribit_client.py
  main.py
  models.py
  repositories.py
  schemas.py
  services.py
  tasks.py
tests/
```
