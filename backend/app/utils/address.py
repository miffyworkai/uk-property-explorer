import re

POSTCODE_RE = re.compile(
    r"^([A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2})$",
    re.IGNORECASE,
)


def normalize_postcode(postcode: str) -> str:
    """Strip spaces and uppercase: 'sw1a 1aa' -> 'SW1A1AA'."""
    return re.sub(r"\s+", "", postcode.strip().upper())


def format_postcode(postcode: str) -> str:
    """Format normalized postcode with space: 'SW1A1AA' -> 'SW1A 1AA'."""
    pc = normalize_postcode(postcode)
    if len(pc) >= 5:
        return f"{pc[:-3]} {pc[-3:]}"
    return pc


def is_valid_postcode(postcode: str) -> bool:
    return bool(POSTCODE_RE.match(postcode.strip()))


def build_full_address(
    paon: str = "",
    saon: str = "",
    street: str = "",
    locality: str = "",
    town: str = "",
    district: str = "",
    county: str = "",
    postcode: str = "",
) -> str:
    """Build a canonical full address string from components."""
    parts = []
    if saon:
        parts.append(saon)
    if paon:
        parts.append(paon)
    if street:
        parts.append(street)
    if locality:
        parts.append(locality)
    if town:
        parts.append(town)
    if district and district != town:
        parts.append(district)
    if county and county != district:
        parts.append(county)
    if postcode:
        parts.append(format_postcode(postcode))
    return ", ".join(parts)


def normalize_address(address: str) -> str:
    """Normalize address for matching: lowercase, strip extra whitespace."""
    return re.sub(r"\s+", " ", address.strip().lower())
