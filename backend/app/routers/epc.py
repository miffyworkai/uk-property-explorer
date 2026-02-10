from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_epc_service
from app.schemas.epc import EPCSummary, EPCDetail, EPCAreaStats
from app.schemas.common import PaginatedResponse
from app.services.epc_service import EPCService

router = APIRouter()


@router.get("/search", response_model=PaginatedResponse[EPCSummary])
async def search_epc(
    postcode: str | None = None,
    energy_rating: str | None = None,
    property_type: str | None = None,
    built_form: str | None = None,
    min_floor_area: float | None = None,
    max_floor_area: float | None = None,
    construction_age_band: str | None = None,
    tenure: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    service: EPCService = Depends(get_epc_service),
):
    return await service.search(
        postcode=postcode,
        energy_rating=energy_rating,
        property_type=property_type,
        built_form=built_form,
        min_floor_area=min_floor_area,
        max_floor_area=max_floor_area,
        construction_age_band=construction_age_band,
        tenure=tenure,
        page=page,
        page_size=page_size,
    )


@router.get("/stats", response_model=EPCAreaStats)
async def get_epc_stats(
    postcode_prefix: str | None = None,
    area_code: str | None = None,
    service: EPCService = Depends(get_epc_service),
):
    return await service.get_area_stats(postcode_prefix, area_code)


@router.get("/{lmk_key}", response_model=EPCDetail)
async def get_epc_detail(
    lmk_key: str,
    service: EPCService = Depends(get_epc_service),
):
    result = await service.get_detail(lmk_key)
    if not result:
        raise HTTPException(status_code=404, detail="EPC certificate not found")
    return result
