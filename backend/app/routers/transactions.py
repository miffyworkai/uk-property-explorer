from fastapi import APIRouter, Depends, Query

from app.dependencies import get_transaction_service
from app.schemas.transaction import PriceTrendPoint, AreaTransactionStats
from app.services.transaction_service import TransactionService

router = APIRouter()


@router.get("/price-trend", response_model=list[PriceTrendPoint])
async def get_price_trend(
    postcode_prefix: str | None = None,
    district: str | None = None,
    property_type: str | None = None,
    from_year: int = Query(2000, ge=1995),
    to_year: int = Query(2026, le=2030),
    service: TransactionService = Depends(get_transaction_service),
):
    return await service.get_price_trend(
        postcode_prefix=postcode_prefix,
        district=district,
        property_type=property_type,
        from_year=from_year,
        to_year=to_year,
    )


@router.get("/stats", response_model=AreaTransactionStats)
async def get_transaction_stats(
    postcode_prefix: str | None = None,
    service: TransactionService = Depends(get_transaction_service),
):
    return await service.get_stats(postcode_prefix)
