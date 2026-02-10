from typing import Any

from pydantic import BaseModel


class BoundaryResponse(BaseModel):
    id: int
    code: str
    name: str
    boundary_type: str


class BoundaryDetail(BaseModel):
    id: int
    code: str
    name: str
    boundary_type: str
    geojson: dict[str, Any]
    properties: dict[str, Any] | None = None


class BoundaryGeoJSON(BaseModel):
    type: str = "FeatureCollection"
    features: list[dict[str, Any]]
