from app.repositories.epc_repo import EPCRepository
from app.schemas.epc import EPCSummary, EPCDetail, EPCAreaStats
from app.schemas.common import PaginatedResponse
from app.utils.pagination import calculate_pagination


class EPCService:
    def __init__(self, repo: EPCRepository):
        self.repo = repo

    async def get_detail(self, lmk_key: str) -> EPCDetail | None:
        epc = await self.repo.get_by_lmk_key(lmk_key)
        if not epc:
            return None
        return EPCDetail(**epc)

    async def get_by_property(self, property_id: int) -> list[EPCSummary]:
        certs = await self.repo.get_by_property_id(property_id)
        return [EPCSummary(**c) for c in certs]

    async def search(
        self,
        postcode: str | None = None,
        energy_rating: str | None = None,
        property_type: str | None = None,
        built_form: str | None = None,
        min_floor_area: float | None = None,
        max_floor_area: float | None = None,
        construction_age_band: str | None = None,
        tenure: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> PaginatedResponse[EPCSummary]:
        page_size = min(page_size, 200)
        items, total = await self.repo.search(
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
        pagination = calculate_pagination(total, page, page_size)
        return PaginatedResponse(
            items=[EPCSummary(**item) for item in items],
            **pagination,
        )

    async def get_area_stats(
        self, postcode_prefix: str | None = None, area_code: str | None = None
    ) -> EPCAreaStats:
        data = await self.repo.get_area_stats(postcode_prefix, area_code)
        return EPCAreaStats(**data)
