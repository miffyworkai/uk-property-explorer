"""Load geographic boundary data into Supabase via PostgREST RPC.

Supports GeoJSON files from the ONS Open Geography Portal.
Uses the ingest_boundaries() RPC function which handles ST_GeomFromGeoJSON server-side.

Usage:
    python -m app.ingestion.boundary_loader /path/to/file.geojson --type lad
    python -m app.ingestion.boundary_loader /path/to/boundaries/ --type region
"""

import argparse
import json
import sys
from pathlib import Path

from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.ingestion.rest_client import IngestionRestClient

BATCH_SIZE = 5

VALID_TYPES = {"lad", "ward", "constituency", "lsoa", "msoa", "region"}

# ONS GeoJSON property name patterns for code and name fields
CODE_FIELDS = [
    "code", "CODE",
    "LAD24CD", "LAD23CD", "LAD22CD", "LAD21CD", "lad24cd", "lad23cd",
    "WD24CD", "WD23CD", "WD22CD", "WD21CD", "wd24cd", "wd23cd",
    "PCON24CD", "PCON23CD", "PCON22CD", "pcon24cd", "pcon23cd",
    "LSOA21CD", "LSOA11CD", "lsoa21cd", "lsoa11cd",
    "MSOA21CD", "MSOA11CD", "msoa21cd", "msoa11cd",
    "RGN24CD", "RGN23CD", "RGN22CD", "rgn24cd", "rgn23cd",
    "areaCode", "AREA_CODE", "area_code",
]

NAME_FIELDS = [
    "name", "NAME",
    "LAD24NM", "LAD23NM", "LAD22NM", "LAD21NM", "lad24nm",
    "WD24NM", "WD23NM", "WD22NM", "WD21NM", "wd24nm",
    "PCON24NM", "PCON23NM", "PCON22NM", "pcon24nm",
    "LSOA21NM", "LSOA11NM", "lsoa21nm",
    "MSOA21NM", "MSOA11NM", "msoa21nm",
    "RGN24NM", "RGN23NM", "RGN22NM", "rgn24nm",
    "areaName", "AREA_NAME", "area_name",
]


def find_field(properties: dict, candidates: list[str]) -> str | None:
    """Find the first matching field name from a list of candidates."""
    for field in candidates:
        if field in properties:
            return properties[field]
    return None


def find_geojson_files(path: str) -> list[str]:
    """Find all GeoJSON files at the given path."""
    p = Path(path)
    if p.is_file() and p.suffix.lower() in (".geojson", ".json"):
        return [str(p)]
    if p.is_dir():
        files = sorted(str(f) for f in p.rglob("*.geojson"))
        if not files:
            files = sorted(str(f) for f in p.rglob("*.json"))
        return files
    return []


def load_boundaries(path: str, boundary_type: str):
    if boundary_type not in VALID_TYPES:
        print(f"Invalid boundary type '{boundary_type}'. Must be one of: {', '.join(sorted(VALID_TYPES))}")
        return

    client = IngestionRestClient(timeout=120.0)

    if not client.health():
        print("ERROR: Cannot connect to Supabase PostgREST.")
        return
    print("Connected to Supabase PostgREST.")

    geojson_files = find_geojson_files(path)
    if not geojson_files:
        print(f"No GeoJSON files found at {path}")
        return

    print(f"Found {len(geojson_files)} GeoJSON file(s) to process.")

    total_inserted = 0
    total_skipped = 0

    for geojson_file in geojson_files:
        print(f"\nProcessing: {geojson_file}")

        with open(geojson_file) as f:
            data = json.load(f)

        features = data.get("features", [])
        if not features:
            print(f"  No features found in {geojson_file}")
            continue

        print(f"  Features: {len(features)}")

        # Detect code and name fields from the first feature
        sample_props = features[0].get("properties", {})
        sample_code = find_field(sample_props, CODE_FIELDS)
        sample_name = find_field(sample_props, NAME_FIELDS)

        if sample_code is None:
            print(f"  WARNING: Could not detect code field. Available: {list(sample_props.keys())}")
        if sample_name is None:
            print(f"  WARNING: Could not detect name field. Available: {list(sample_props.keys())}")

        records = []
        for feature in tqdm(features, desc="  Parsing features"):
            props = feature.get("properties", {})
            geometry = feature.get("geometry")

            if geometry is None:
                total_skipped += 1
                continue

            code = find_field(props, CODE_FIELDS)
            name = find_field(props, NAME_FIELDS)

            if code is None:
                total_skipped += 1
                continue

            # Filter to England & Wales codes (E or W prefix)
            if not (code.startswith("E") or code.startswith("W")):
                total_skipped += 1
                continue

            # Store additional properties (exclude code/name since they're in columns)
            extra_props = {k: v for k, v in props.items()
                          if v is not None and k not in CODE_FIELDS[:3] + NAME_FIELDS[:3]}

            records.append({
                "code": code,
                "name": name or code,
                "boundary_type": boundary_type,
                "geometry": json.dumps(geometry),
                "properties": json.dumps(extra_props) if extra_props else "{}",
            })

        if not records:
            print("  No valid features to insert.")
            continue

        # Send in batches via RPC
        for i in tqdm(range(0, len(records), BATCH_SIZE),
                      desc="  Uploading batches",
                      total=(len(records) + BATCH_SIZE - 1) // BATCH_SIZE):
            batch = records[i:i + BATCH_SIZE]
            try:
                client.rpc("ingest_boundaries", {"payload": batch})
            except Exception as e:
                print(f"\n  Error on batch {i // BATCH_SIZE}: {e}")
                continue

        total_inserted += len(records)
        print(f"  Inserted/updated {len(records)} boundaries.")

    print(f"\nDone. Inserted {total_inserted:,} boundaries, skipped {total_skipped:,}.")

    # Verify
    total = client.count("boundaries")
    type_count = client.count("boundaries", {"boundary_type": f"eq.{boundary_type}"})
    print(f"Total '{boundary_type}' boundaries in database: {type_count:,}")
    print(f"Total all boundaries in database: {total:,}")
    client.close()


def main():
    parser = argparse.ArgumentParser(description="Load geographic boundary GeoJSON data via PostgREST")
    parser.add_argument("path", help="Path to GeoJSON file or directory of GeoJSON files")
    parser.add_argument(
        "--type", "-t", required=True, dest="boundary_type",
        choices=sorted(VALID_TYPES),
        help="Boundary type (lad, ward, constituency, lsoa, msoa, region)",
    )
    args = parser.parse_args()
    load_boundaries(args.path, args.boundary_type)


if __name__ == "__main__":
    main()
