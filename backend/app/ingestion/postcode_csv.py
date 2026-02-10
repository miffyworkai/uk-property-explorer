"""Load postcode data from ONSPD CSV into Supabase via PostgREST RPC.

Usage:
    python -m app.ingestion.postcode_csv /path/to/Postcode_Codes.csv

Filters to England (E92000001) and Wales (W92000004) postcodes only.
Uses the ingest_postcodes() RPC function which handles ST_MakePoint server-side.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.ingestion.rest_client import IngestionRestClient

BATCH_SIZE = 5_000
CHUNK_SIZE = 50_000

# England and Wales country codes
EW_COUNTRIES = {"E92000001", "W92000004"}


def normalize_postcode(pc: str) -> str:
    return pc.strip().upper().replace(" ", "")


def parse_onspd_date(val) -> str | None:
    """Parse ONSPD date format YYYYMM to YYYY-MM-01."""
    if pd.isna(val) or val == "" or val == "0":
        return None
    s = str(val).strip()
    if len(s) == 6:
        return f"{s[:4]}-{s[4:]}-01"
    return None


def load_postcodes(csv_path: str):
    client = IngestionRestClient(timeout=120.0)

    if not client.health():
        print("ERROR: Cannot connect to Supabase PostgREST.")
        return
    print("Connected to Supabase PostgREST.")

    total_inserted = 0

    usecols = ["pcd", "pcds", "lat", "long", "oseast1m", "osnrth1m",
               "ctry", "rgn", "oscty", "oslaua", "osward", "parish",
               "pcon", "lsoa21", "msoa21", "imd", "dointr", "doterm"]
    dtype = {c: str for c in usecols}

    for chunk in tqdm(
        pd.read_csv(csv_path, usecols=usecols, dtype=dtype,
                     chunksize=CHUNK_SIZE, low_memory=False),
        desc="Processing postcode chunks",
    ):
        # Filter to England & Wales
        chunk = chunk[chunk["ctry"].isin(EW_COUNTRIES)]

        # Keep only active postcodes (doterm empty or NaN)
        chunk = chunk[chunk["doterm"].isna() | (chunk["doterm"] == "")]

        if chunk.empty:
            continue

        # Parse coordinates
        chunk["lat"] = pd.to_numeric(chunk["lat"], errors="coerce")
        chunk["long"] = pd.to_numeric(chunk["long"], errors="coerce")
        chunk["oseast1m"] = pd.to_numeric(chunk["oseast1m"], errors="coerce")
        chunk["osnrth1m"] = pd.to_numeric(chunk["osnrth1m"], errors="coerce")
        chunk["imd"] = pd.to_numeric(chunk["imd"], errors="coerce")

        # Drop rows without valid coordinates
        chunk = chunk.dropna(subset=["lat", "long"])
        chunk = chunk[(chunk["lat"] != 0) & (chunk["long"] != 0)]

        if chunk.empty:
            continue

        # Build normalized postcode
        chunk["postcode"] = chunk["pcd"].apply(normalize_postcode)
        chunk["postcode_display"] = chunk["pcds"].str.strip()

        # Parse dates
        chunk["date_introduced"] = chunk["dointr"].apply(parse_onspd_date)

        # Calculate IMD decile from rank
        chunk["imd_decile"] = pd.cut(
            chunk["imd"].rank(pct=True, na_option="keep"),
            bins=10,
            labels=range(1, 11),
        )

        # Replace S99999999 codes with None
        for col, src in [("county", "oscty"), ("region", "rgn"),
                         ("ward", "osward"), ("parish", "parish"),
                         ("constituency", "pcon"), ("lsoa_code", "lsoa21"),
                         ("msoa_code", "msoa21")]:
            chunk[col] = chunk[src].where(~chunk[src].str.startswith("S99"), None)

        chunk["country"] = chunk["ctry"]
        chunk["district"] = chunk["oslaua"]
        chunk["easting"] = chunk["oseast1m"]
        chunk["northing"] = chunk["osnrth1m"]
        chunk["imd_rank"] = chunk["imd"]

        # Build records
        records = []
        for _, row in chunk.iterrows():
            records.append({
                "postcode": row["postcode"],
                "postcode_display": row["postcode_display"],
                "lat": float(row["lat"]),
                "lng": float(row["long"]),
                "easting": int(row["easting"]) if pd.notna(row["easting"]) else None,
                "northing": int(row["northing"]) if pd.notna(row["northing"]) else None,
                "country": row["country"],
                "region": row.get("region"),
                "county": row.get("county"),
                "district": row.get("district"),
                "ward": row.get("ward"),
                "parish": row.get("parish"),
                "constituency": row.get("constituency"),
                "lsoa_code": row.get("lsoa_code"),
                "msoa_code": row.get("msoa_code"),
                "imd_decile": int(row["imd_decile"]) if pd.notna(row.get("imd_decile")) else None,
                "imd_rank": int(row["imd_rank"]) if pd.notna(row["imd_rank"]) else None,
                "date_introduced": row["date_introduced"],
            })

        if not records:
            continue

        # Send in batches via RPC
        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i:i + BATCH_SIZE]
            try:
                client.rpc("ingest_postcodes", {"payload": batch})
            except Exception as e:
                print(f"\nError on batch {i // BATCH_SIZE}: {e}")
                continue

        total_inserted += len(records)

    print(f"\nDone. Sent {total_inserted:,} postcodes for ingestion.")

    # Verify
    count = client.count("postcodes")
    print(f"Total postcodes in database: {count:,}")
    client.close()


def main():
    parser = argparse.ArgumentParser(description="Load ONSPD postcode data via PostgREST")
    parser.add_argument("csv_path", help="Path to Postcode_Codes.csv (ONSPD)")
    args = parser.parse_args()
    load_postcodes(args.csv_path)


if __name__ == "__main__":
    main()
