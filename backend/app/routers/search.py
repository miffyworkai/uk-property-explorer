from fastapi import APIRouter, Depends, Query

from app.dependencies import get_search_service
from app.schemas.search import SearchResult
from app.services.search_service import SearchService

router = APIRouter()


@router.get("/", response_model=list[SearchResult])
async def unified_search(
    q: str = Query(..., min_length=2),
    type: str | None = Query(None, alias="type"),
    limit: int = Query(10, ge=1, le=50),
    service: SearchService = Depends(get_search_service),
):
    return await service.search(q, result_type=type, limit=limit)
