"""Load Land Registry Price Paid data into Supabase.

Ports logic from sidequest/postcode_codes/lr_db.py:
- Reads pp-complete.csv in chunks
- Deduplicates properties using property_key (PAON|SAON|Street|Locality|Town|District|County|Postcode)
- Inserts into properties and transactions tables

Usage:
    python -m app.ingestion.land_registry_csv /path/to/pp-complete.csv
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import settings

CHUNK_SIZE = 100_000

# pp-complete.csv has no header; these are the column names from Land Registry docs
COLUMN_NAMES = [
    "TransactionID",
    "Price",
    "Date",
    "Postcode",
    "PropertyType",
    "OldNew",
    "Duration",
    "PAON",
    "SAON",
    "Street",
    "Locality",
    "Town",
    "District",
    "County",
    "PPDCategoryType",
    "RecordStatus",
]

DTYPE = {col: str for col in COLUMN_NAMES}


def normalize_postcode(pc: str) -> str:
    if not pc:
        return ""
    return re.sub(r"\s+", "", pc.strip().upper())


def format_postcode(pc: str) -> str:
    n = normalize_postcode(pc)
    if len(n) >= 5:
        return f"{n[:-3]} {n[-3:]}"
    return n


def build_full_address(row: pd.Series) -> str:
    parts = []
    for field in ["SAON", "PAON", "Street", "Locality", "Town"]:
        val = row.get(field, "")
        if val:
            parts.append(val)
    district = row.get("District", "")
    if district and district != row.get("Town", ""):
        parts.append(district)
    county = row.get("County", "")
    if county and county != district:
        parts.append(county)
    postcode = row.get("Postcode", "")
    if postcode:
        parts.append(format_postcode(postcode))
    return ", ".join(parts)


def load_land_registry(csv_path: str, skip_postcode_check: bool = False):
    engine = create_engine(
        settings.database_url.replace("+asyncpg", "+psycopg2"),
        pool_size=4,
    )

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("Connected to database.")

    # If not skipping, load valid postcodes for FK validation
    valid_postcodes: set[str] | None = None
    if not skip_postcode_check:
        print("Loading valid postcodes for FK validation...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT postcode FROM postcodes"))
            valid_postcodes = {row[0] for row in result}
        print(f"Loaded {len(valid_postcodes):,} valid postcodes.")

    # Track property deduplication across chunks (property_key -> property_id)
    properties_dict: dict[str, int] = {}

    # Get current max property_id to continue from
    with engine.connect() as conn:
        max_id = conn.execute(text("SELECT COALESCE(MAX(id), 0) FROM properties")).scalar()

    property_id_counter = max_id + 1 if max_id else 1
    # Since we use IDENTITY columns, we need to use OVERRIDING SYSTEM VALUE
    # Actually, let's just let the DB generate IDs and track separately

    total_properties = 0
    total_transactions = 0
    chunk_num = 0

    insert_property_sql = text("""
        INSERT INTO properties (paon, saon, street, locality, town, district, county, postcode, full_address, property_type)
        VALUES (:paon, :saon, :street, :locality, :town, :district, :county, :postcode, :full_address, :property_type)
        ON CONFLICT DO NOTHING
        RETURNING id
    """)

    for chunk in tqdm(
        pd.read_csv(
            csv_path,
            header=None,
            names=COLUMN_NAMES,
            dtype=DTYPE,
            chunksize=CHUNK_SIZE,
            low_memory=False,
        ),
        desc="Processing LR chunks",
    ):
        chunk_num += 1
        chunk = chunk.fillna("")

        # Parse dates
        chunk["Date"] = chunk["Date"].str.split(" ").str[0]
        chunk["Date"] = pd.to_datetime(chunk["Date"], format="%Y-%m-%d", errors="coerce")
        chunk = chunk.dropna(subset=["Date"])

        # Parse price
        chunk["Price"] = pd.to_numeric(chunk["Price"], errors="coerce")
        chunk = chunk.dropna(subset=["Price"])
        chunk["Price"] = chunk["Price"].astype(int)

        # Standardize text fields
        for col in ["PAON", "SAON", "Street", "Locality", "Town", "District", "County", "Postcode"]:
            chunk[col] = chunk[col].str.strip().str.upper()

        # Normalize postcodes
        chunk["PostcodeNorm"] = chunk["Postcode"].apply(normalize_postcode)

        # Filter to valid postcodes if we have the set
        if valid_postcodes is not None:
            chunk = chunk[chunk["PostcodeNorm"].isin(valid_postcodes)]
            if chunk.empty:
                continue

        # Build property key for deduplication
        chunk["property_key"] = (
            chunk["PAON"] + "|" + chunk["SAON"] + "|" +
            chunk["Street"] + "|" + chunk["Locality"] + "|" +
            chunk["Town"] + "|" + chunk["District"] + "|" +
            chunk["County"] + "|" + chunk["PostcodeNorm"]
        )

        # Build full addresses
        chunk["full_address"] = chunk.apply(build_full_address, axis=1)

        # Insert new properties
        unique_props = chunk[
            ["property_key", "PAON", "SAON", "Street", "Locality", "Town",
             "District", "County", "PostcodeNorm", "full_address", "PropertyType"]
        ].drop_duplicates(subset=["property_key"])

        new_property_records = []
        for _, row in unique_props.iterrows():
            key = row["property_key"]
            if key not in properties_dict:
                new_property_records.append({
                    "paon": row["PAON"] or None,
                    "saon": row["SAON"] or None,
                    "street": row["Street"] or None,
                    "locality": row["Locality"] or None,
                    "town": row["Town"] or None,
                    "district": row["District"] or None,
                    "county": row["County"] or None,
                    "postcode": row["PostcodeNorm"] or None,
                    "full_address": row["full_address"],
                    "property_type": row["PropertyType"][:1] if row["PropertyType"] else None,
                })

        if new_property_records:
            with engine.begin() as conn:
                for rec in new_property_records:
                    result = conn.execute(insert_property_sql, rec)
                    returned = result.fetchone()
                    if returned:
                        # Build the key to store
                        key_parts = [
                            rec["paon"] or "", rec["saon"] or "",
                            rec["street"] or "", rec["locality"] or "",
                            rec["town"] or "", rec["district"] or "",
                            rec["county"] or "", rec["postcode"] or "",
                        ]
                        key = "|".join(key_parts)
                        properties_dict[key] = returned[0]

            total_properties += len(new_property_records)

        # Map property IDs to transactions
        chunk["property_id"] = chunk["property_key"].map(properties_dict)
        chunk = chunk.dropna(subset=["property_id"])
        chunk["property_id"] = chunk["property_id"].astype(int)

        # Insert transactions
        tx_records = []
        for _, row in chunk.iterrows():
            tx_uid = row["TransactionID"].strip("{}") if row["TransactionID"] else None
            tx_records.append({
                "property_id": row["property_id"],
                "transaction_uid": tx_uid,
                "price": row["Price"],
                "date_of_transfer": row["Date"].date().isoformat(),
                "property_type": row["PropertyType"][:1] if row["PropertyType"] else None,
                "old_new": row["OldNew"][:1] if row["OldNew"] else None,
                "duration": row["Duration"][:1] if row["Duration"] else None,
                "ppd_category_type": row["PPDCategoryType"][:1] if row["PPDCategoryType"] else None,
                "record_status": row["RecordStatus"][:1] if row["RecordStatus"] else None,
            })

        if tx_records:
            insert_tx_sql = text("""
                INSERT INTO transactions (
                    property_id, transaction_uid, price, date_of_transfer,
                    property_type, old_new, duration, ppd_category_type, record_status
                ) VALUES (
                    :property_id, :transaction_uid, :price, :date_of_transfer::date,
                    :property_type, :old_new, :duration, :ppd_category_type, :record_status
                )
                ON CONFLICT (transaction_uid) DO NOTHING
            """)
            with engine.begin() as conn:
                conn.execute(insert_tx_sql, tx_records)

            total_transactions += len(tx_records)

        if chunk_num % 10 == 0:
            print(f"  Chunk {chunk_num}: {total_properties:,} properties, {total_transactions:,} transactions")

    print(f"\nDone. Inserted {total_properties:,} properties, {total_transactions:,} transactions.")

    with engine.connect() as conn:
        p_count = conn.execute(text("SELECT COUNT(*) FROM properties")).scalar()
        t_count = conn.execute(text("SELECT COUNT(*) FROM transactions")).scalar()
        print(f"Total in database: {p_count:,} properties, {t_count:,} transactions")

    engine.dispose()


def main():
    parser = argparse.ArgumentParser(description="Load Land Registry Price Paid data")
    parser.add_argument("csv_path", help="Path to pp-complete.csv")
    parser.add_argument("--skip-postcode-check", action="store_true",
                        help="Skip postcode FK validation (faster, but may have orphaned postcodes)")
    args = parser.parse_args()
    load_land_registry(args.csv_path, skip_postcode_check=args.skip_postcode_check)


if __name__ == "__main__":
    main()
