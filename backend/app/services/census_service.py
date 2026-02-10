from app.repositories.census_repo import CensusRepository
from app.schemas.census import (
    CensusMetricResponse,
    CensusCategory,
    CensusAreaProfile,
    CensusComparison,
)


class CensusService:
    def __init__(self, repo: CensusRepository):
        self.repo = repo

    async def get_metrics(
        self,
        area_code: str | None = None,
        category: str | None = None,
        metric_name: str | None = None,
        year: int | None = None,
    ) -> list[CensusMetricResponse]:
        items = await self.repo.get_metrics(area_code, category, metric_name, year)
        return [CensusMetricResponse(**item) for item in items]

    async def get_area_profile(self, area_code: str) -> CensusAreaProfile | None:
        data = await self.repo.get_area_profile(area_code)
        if not data:
            return None
        return CensusAreaProfile(
            area_code=data["area_code"],
            area_name=data["area_name"],
            metrics=[CensusMetricResponse(**m) for m in data["metrics"]],
        )

    async def get_categories(self) -> list[CensusCategory]:
        items = await self.repo.get_categories()
        return [CensusCategory(**item) for item in items]

    async def compare(
        self, area_codes: list[str], metric_name: str
    ) -> CensusComparison:
        items = await self.repo.compare(area_codes, metric_name)
        return CensusComparison(
            metric_name=metric_name,
            areas=[CensusMetricResponse(**item) for item in items],
        )
