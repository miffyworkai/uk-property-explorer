from pydantic import BaseModel


class SearchResult(BaseModel):
    type: str  # "property" | "postcode" | "area"
    id: str
    label: str
    description: str | None = None
    lat: float | None = None
    lng: float | None = None
