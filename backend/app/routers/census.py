from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_census_service
from app.schemas.census import CensusMetricResponse, CensusCategory, CensusAreaProfile, CensusComparison
from app.services.census_service import CensusService

router = APIRouter()


@router.get("/metrics", response_model=list[CensusMetricResponse])
async def get_census_metrics(
    area_code: str | None = None,
    category: str | None = None,
    metric_name: str | None = None,
    year: int | None = None,
    service: CensusService = Depends(get_census_service),
):
    return await service.get_metrics(area_code, category, metric_name, year)


@router.get("/categories", response_model=list[CensusCategory])
async def get_census_categories(
    service: CensusService = Depends(get_census_service),
):
    return await service.get_categories()


@router.get("/area-profile", response_model=CensusAreaProfile)
async def get_area_profile(
    area_code: str = Query(...),
    service: CensusService = Depends(get_census_service),
):
    result = await service.get_area_profile(area_code)
    if not result:
        raise HTTPException(status_code=404, detail="Area not found")
    return result


@router.get("/compare", response_model=CensusComparison)
async def compare_areas(
    area_codes: str = Query(..., description="Comma-separated area codes (max 5)"),
    metric_name: str = Query(...),
    service: CensusService = Depends(get_census_service),
):
    codes = [c.strip() for c in area_codes.split(",")][:5]
    return await service.compare(codes, metric_name)
