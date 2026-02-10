from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_boundary_service
from app.schemas.boundary import BoundaryResponse, BoundaryDetail, BoundaryGeoJSON
from app.services.boundary_service import BoundaryService

router = APIRouter()


@router.get("/", response_model=BoundaryGeoJSON)
async def get_boundaries(
    type: str | None = Query(None, alias="type"),
    min_lat: float | None = None,
    min_lng: float | None = None,
    max_lat: float | None = None,
    max_lng: float | None = None,
    simplify: float = Query(0.001, ge=0, le=0.1),
    service: BoundaryService = Depends(get_boundary_service),
):
    return await service.search_geojson(
        boundary_type=type,
        min_lat=min_lat,
        min_lng=min_lng,
        max_lat=max_lat,
        max_lng=max_lng,
        simplify=simplify,
    )


@router.get("/at-point", response_model=list[BoundaryResponse])
async def get_boundaries_at_point(
    lat: float = Query(...),
    lng: float = Query(...),
    types: str | None = None,
    service: BoundaryService = Depends(get_boundary_service),
):
    type_list = [t.strip() for t in types.split(",")] if types else None
    return await service.at_point(lat, lng, type_list)


@router.get("/{code}", response_model=BoundaryDetail)
async def get_boundary(
    code: str,
    service: BoundaryService = Depends(get_boundary_service),
):
    result = await service.get_detail(code)
    if not result:
        raise HTTPException(status_code=404, detail="Boundary not found")
    return result
