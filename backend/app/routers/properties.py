from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_property_service, get_transaction_service, get_epc_service
from app.schemas.property import PropertyDetail, PropertySummary, PropertyMapPoint
from app.schemas.transaction import TransactionHistory
from app.schemas.epc import EPCSummary
from app.schemas.common import PaginatedResponse
from app.services.property_service import PropertyService
from app.services.transaction_service import TransactionService
from app.services.epc_service import EPCService

router = APIRouter()


@router.get("/search", response_model=PaginatedResponse[PropertySummary])
async def search_properties(
    q: str | None = None,
    postcode: str | None = None,
    town: str | None = None,
    county: str | None = None,
    property_type: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    service: PropertyService = Depends(get_property_service),
):
    return await service.search(
        q=q, postcode=postcode, town=town, county=county,
        property_type=property_type, page=page, page_size=page_size,
    )


@router.get("/map", response_model=list[PropertyMapPoint])
async def get_map_properties(
    min_lat: float = Query(...),
    min_lng: float = Query(...),
    max_lat: float = Query(...),
    max_lng: float = Query(...),
    property_type: str | None = None,
    service: PropertyService = Depends(get_property_service),
):
    return await service.get_map_points(min_lat, min_lng, max_lat, max_lng, property_type)


@router.get("/{property_id}", response_model=PropertyDetail)
async def get_property(
    property_id: int,
    service: PropertyService = Depends(get_property_service),
):
    result = await service.get_detail(property_id)
    if not result:
        raise HTTPException(status_code=404, detail="Property not found")
    return result


@router.get("/{property_id}/transactions", response_model=TransactionHistory)
async def get_property_transactions(
    property_id: int,
    service: TransactionService = Depends(get_transaction_service),
):
    return await service.get_property_history(property_id)


@router.get("/{property_id}/epc", response_model=list[EPCSummary])
async def get_property_epc(
    property_id: int,
    service: EPCService = Depends(get_epc_service),
):
    return await service.get_by_property(property_id)
