from datetime import datetime

from pydantic import BaseModel


class PropertySummary(BaseModel):
    id: int
    full_address: str
    property_type: str | None = None
    postcode: str | None = None
    town: str | None = None
    district: str | None = None
    county: str | None = None
    lat: float | None = None
    lng: float | None = None


class PropertyDetail(BaseModel):
    id: int
    uprn: str | None = None
    paon: str | None = None
    saon: str | None = None
    street: str | None = None
    locality: str | None = None
    town: str | None = None
    district: str | None = None
    county: str | None = None
    postcode: str | None = None
    full_address: str
    property_type: str | None = None
    lat: float | None = None
    lng: float | None = None
    transaction_count: int = 0
    latest_price: int | None = None
    latest_transaction_date: str | None = None
    epc_rating: str | None = None


class PropertyMapPoint(BaseModel):
    id: int
    lat: float
    lng: float
    property_type: str | None = None
    postcode: str | None = None
    full_address: str


class PropertySearchParams(BaseModel):
    q: str | None = None
    postcode: str | None = None
    town: str | None = None
    county: str | None = None
    property_type: str | None = None
    min_lat: float | None = None
    min_lng: float | None = None
    max_lat: float | None = None
    max_lng: float | None = None
    lat: float | None = None
    lng: float | None = None
    radius: int | None = None
    page: int = 1
    page_size: int = 50
