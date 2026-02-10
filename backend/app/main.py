from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import rest_client
from app.routers import health, postcodes, properties, transactions, epc, boundaries, census, search


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await rest_client.close()


app = FastAPI(
    title="UK Geodata API",
    description="Property data, EPC certificates, and census indicators for England & Wales",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(postcodes.router, prefix="/api/v1/postcodes", tags=["Postcodes"])
app.include_router(properties.router, prefix="/api/v1/properties", tags=["Properties"])
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["Transactions"])
app.include_router(epc.router, prefix="/api/v1/epc", tags=["EPC"])
app.include_router(boundaries.router, prefix="/api/v1/boundaries", tags=["Boundaries"])
app.include_router(census.router, prefix="/api/v1/census", tags=["Census"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])
