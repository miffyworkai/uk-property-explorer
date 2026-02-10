from app.repositories.property_repo import PropertyRepository
from app.schemas.property import PropertyDetail, PropertySummary, PropertyMapPoint
from app.schemas.common import PaginatedResponse
from app.utils.pagination import calculate_pagination


class PropertyService:
    def __init__(self, repo: PropertyRepository):
        self.repo = repo

    async def get_detail(self, property_id: int) -> PropertyDetail | None:
        data = await self.repo.get_by_id(property_id)
        if not data:
            return None
        return PropertyDetail(**data)

    async def search(
        self,
        q: str | None = None,
        postcode: str | None = None,
        town: str | None = None,
        county: str | None = None,
        property_type: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> PaginatedResponse[PropertySummary]:
        page_size = min(page_size, 200)
        items, total = await self.repo.search(
            q=q, postcode=postcode, town=town, county=county,
            property_type=property_type, page=page, page_size=page_size,
        )
        pagination = calculate_pagination(total, page, page_size)
        return PaginatedResponse(
            items=[PropertySummary(**item) for item in items],
            **pagination,
        )

    async def get_map_points(
        self,
        min_lat: float,
        min_lng: float,
        max_lat: float,
        max_lng: float,
        property_type: str | None = None,
    ) -> list[PropertyMapPoint]:
        items = await self.repo.search_bbox(
            min_lat, min_lng, max_lat, max_lng, property_type=property_type,
        )
        return [PropertyMapPoint(**item) for item in items]
