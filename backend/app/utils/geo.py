from pyproj import Transformer

# British National Grid (EPSG:27700) to WGS84 (EPSG:4326)
_bng_to_wgs84 = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


def bng_to_latlng(easting: float, northing: float) -> tuple[float, float]:
    """Convert British National Grid coordinates to WGS84 lat/lng."""
    lng, lat = _bng_to_wgs84.transform(easting, northing)
    return lat, lng


def make_point_wkt(lat: float, lng: float) -> str:
    """Create WKT POINT string for PostGIS."""
    return f"SRID=4326;POINT({lng} {lat})"
