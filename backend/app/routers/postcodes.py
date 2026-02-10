from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_postcode_service
from app.schemas.postcode import PostcodeResponse, PostcodeSuggestion
from app.services.postcode_service import PostcodeService

router = APIRouter()


@router.get("/lookup/{postcode}", response_model=PostcodeResponse)
async def lookup_postcode(
    postcode: str,
    service: PostcodeService = Depends(get_postcode_service),
):
    result = await service.lookup(postcode)
    if not result:
        raise HTTPException(status_code=404, detail="Postcode not found")
    return result


@router.get("/autocomplete", response_model=list[PostcodeSuggestion])
async def autocomplete_postcodes(
    q: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50),
    service: PostcodeService = Depends(get_postcode_service),
):
    return await service.autocomplete(q, limit)
