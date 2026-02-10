from app.repositories.postcode_repo import PostcodeRepository
from app.repositories.property_repo import PropertyRepository
from app.repositories.boundary_repo import BoundaryRepository
from app.schemas.search import SearchResult
from app.utils.address import is_valid_postcode


class SearchService:
    def __init__(
        self,
        postcode_repo: PostcodeRepository,
        property_repo: PropertyRepository,
        boundary_repo: BoundaryRepository,
    ):
        self.postcode_repo = postcode_repo
        self.property_repo = property_repo
        self.boundary_repo = boundary_repo

    async def search(
        self,
        query: str,
        result_type: str | None = None,
        limit: int = 10,
    ) -> list[SearchResult]:
        results: list[SearchResult] = []

        if not result_type or result_type == "postcode":
            if is_valid_postcode(query) or len(query) <= 8:
                postcodes = await self.postcode_repo.autocomplete(query, limit=5)
                for pc in postcodes:
                    results.append(SearchResult(
                        type="postcode",
                        id=pc["postcode"],
                        label=pc["postcode_display"],
                        description=f"{pc.get('district', '')}",
                    ))

        if not result_type or result_type == "property":
            properties = await self.property_repo.search_by_address(query, limit=5)
            for p in properties:
                results.append(SearchResult(
                    type="property",
                    id=str(p["id"]),
                    label=p["full_address"],
                    description=p.get("postcode"),
                ))

        if not result_type or result_type == "area":
            areas = await self.boundary_repo.search_by_name(query, limit=5)
            for a in areas:
                results.append(SearchResult(
                    type="area",
                    id=a["code"],
                    label=a["name"],
                    description=a["boundary_type"],
                ))

        return results[:limit]
