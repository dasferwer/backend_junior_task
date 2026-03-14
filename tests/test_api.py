from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import PriceRecord


def seed_data(session: Session) -> None:
    session.add_all(
        [
            PriceRecord(ticker="btc_usd", price=Decimal("65000.1"), timestamp=1710000000),
            PriceRecord(ticker="btc_usd", price=Decimal("65100.2"), timestamp=1710000060),
            PriceRecord(ticker="btc_usd", price=Decimal("65200.3"), timestamp=1710000120),
            PriceRecord(ticker="eth_usd", price=Decimal("3200.5"), timestamp=1710000120),
        ]
    )
    session.commit()


def test_get_prices_by_ticker(client, db_session: Session) -> None:
    seed_data(db_session)

    response = client.get("/prices", params={"ticker": "btc_usd"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    assert all(item["ticker"] == "btc_usd" for item in body)


def test_get_latest_price(client, db_session: Session) -> None:
    seed_data(db_session)

    response = client.get("/prices/latest", params={"ticker": "btc_usd"})

    assert response.status_code == 200
    body = response.json()
    assert body["ticker"] == "btc_usd"
    assert body["timestamp"] == 1710000120


def test_get_prices_by_date_range(client, db_session: Session) -> None:
    seed_data(db_session)

    response = client.get(
        "/prices/by-date",
        params={"ticker": "btc_usd", "from_ts": 1710000001, "to_ts": 1710000120},
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert [item["timestamp"] for item in body] == [1710000060, 1710000120]


def test_by_date_requires_bound(client, db_session: Session) -> None:
    seed_data(db_session)

    response = client.get("/prices/by-date", params={"ticker": "btc_usd"})

    assert response.status_code == 422


def test_ticker_is_required_for_all_methods(client) -> None:
    assert client.get("/prices").status_code == 422
    assert client.get("/prices/latest").status_code == 422
    assert client.get("/prices/by-date", params={"from_ts": 1710000000}).status_code == 422
