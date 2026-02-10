from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class LatLng(BaseModel):
    lat: float
    lng: float


class BBox(BaseModel):
    min_lat: float
    min_lng: float
    max_lat: float
    max_lng: float


class ErrorResponse(BaseModel):
    detail: str
