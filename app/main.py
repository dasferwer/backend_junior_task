from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router as prices_router
from app.database import init_db



def create_app(*, init_database: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if init_database:
            init_db()
        yield

    app = FastAPI(
        title="Deribit Price Service",
        description="Stores and serves btc_usd and eth_usd index prices from Deribit",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.include_router(prices_router)

    @app.get("/health", tags=["health"])
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
