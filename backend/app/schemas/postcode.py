from pydantic import BaseModel


class PostcodeResponse(BaseModel):
    postcode: str
    postcode_display: str
    lat: float
    lng: float
    easting: int | None = None
    northing: int | None = None
    country: str | None = None
    region: str | None = None
    county: str | None = None
    district: str | None = None
    ward: str | None = None
    parish: str | None = None
    constituency: str | None = None
    lsoa_code: str | None = None
    msoa_code: str | None = None
    imd_decile: int | None = None
    imd_rank: int | None = None


class PostcodeSuggestion(BaseModel):
    postcode: str
    postcode_display: str
    district: str | None = None
    county: str | None = None
