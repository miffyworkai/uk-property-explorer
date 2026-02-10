from pydantic import BaseModel


class CensusMetricResponse(BaseModel):
    area_code: str
    area_name: str
    category: str
    metric_name: str
    year: int
    value: float | None = None
    unit: str | None = None


class CensusCategory(BaseModel):
    category: str
    metrics: list[str]


class CensusAreaProfile(BaseModel):
    area_code: str
    area_name: str
    metrics: list[CensusMetricResponse]


class CensusComparison(BaseModel):
    metric_name: str
    areas: list[CensusMetricResponse]
