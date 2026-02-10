from app.repositories.boundary_repo import BoundaryRepository
from app.schemas.boundary import BoundaryResponse, BoundaryDetail, BoundaryGeoJSON


class BoundaryService:
    def __init__(self, repo: BoundaryRepository):
        self.repo = repo

    async def get_detail(self, code: str) -> BoundaryDetail | None:
        data = await self.repo.get_by_code(code)
        if not data:
            return None
        return BoundaryDetail(**data)

    async def search_geojson(
        self,
        boundary_type: str | None = None,
        min_lat: float | None = None,
        min_lng: float | None = None,
        max_lat: float | None = None,
        max_lng: float | None = None,
        simplify: float = 0.001,
    ) -> BoundaryGeoJSON:
        items = await self.repo.search(
            boundary_type=boundary_type,
            min_lat=min_lat,
            min_lng=min_lng,
            max_lat=max_lat,
            max_lng=max_lng,
            simplify=simplify,
        )
        features = [
            {
                "type": "Feature",
                "id": item["code"],
                "properties": {
                    "code": item["code"],
                    "name": item["name"],
                    "boundary_type": item["boundary_type"],
                },
                "geometry": item["geojson"],
            }
            for item in items
        ]
        return BoundaryGeoJSON(features=features)

    async def at_point(
        self, lat: float, lng: float, types: list[str] | None = None
    ) -> list[BoundaryResponse]:
        items = await self.repo.at_point(lat, lng, types)
        return [BoundaryResponse(**item) for item in items]
