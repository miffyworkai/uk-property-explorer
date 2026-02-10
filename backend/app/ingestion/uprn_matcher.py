"""Match properties to EPC certificates using UPRN and fuzzy address matching.

Ports logic from sidequest/lr_uprn_epc_merge.py:
- First pass: exact UPRN match between properties and EPC records
- Second pass: fuzzy address matching within the same postcode using fuzz.token_set_ratio
- Updates properties.location from UPRN coordinates and epc_certificates.property_id

Usage:
    python -m app.ingestion.uprn_matcher [--uprn-csv /path/to/uprn.csv]
    python -m app.ingestion.uprn_matcher --fuzzy-only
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

MATCH_THRESHOLD = 80
BATCH_SIZE = 5000

try:
    from fuzzywuzzy import fuzz
except ImportError:
    print("fuzzywuzzy is required. Install with: pip install fuzzywuzzy python-Levenshtein")
    sys.exit(1)


def normalize_address(address: str) -> str:
    """Normalize address for fuzzy matching: remove common words, punctuation, uppercase."""
    if not address:
        return ""
    address = re.sub(r"\b(THE|AND|OF|IN|ON)\b", "", address, flags=re.IGNORECASE)
    address = re.sub(r"[,\.]", "", address)
    return " ".join(address.upper().split())


def load_uprn_coordinates(engine, uprn_csv: str | None = None):
    """Load UPRN -> (lat, lng) mapping.

    If uprn_csv is provided, reads from file. Otherwise uses EPC records that have UPRN values.
    """
    if uprn_csv:
        print(f"Loading UPRN coordinates from {uprn_csv}...")
        uprn_df = pd.read_csv(
            uprn_csv,
            usecols=["UPRN", "LATITUDE", "LONGITUDE"],
            dtype={"UPRN": str},
            low_memory=False,
        )
        uprn_df["UPRN"] = uprn_df["UPRN"].str.strip().str.replace(r"\.0$", "", regex=True)
        uprn_df = uprn_df.dropna(subset=["LATITUDE", "LONGITUDE"])
        uprn_df = uprn_df[(uprn_df["LATITUDE"] != 0) & (uprn_df["LONGITUDE"] != 0)]
        return dict(zip(uprn_df["UPRN"], zip(uprn_df["LATITUDE"], uprn_df["LONGITUDE"])))

    return {}


def step1_uprn_match(engine):
    """Step 1: Match EPC records to properties via exact UPRN match."""
    print("\n=== Step 1: UPRN-based matching ===")

    # Find properties that have UPRN set
    with engine.connect() as conn:
        result = conn.execute(text("""
            UPDATE epc_certificates e
            SET property_id = p.id
            FROM properties p
            WHERE e.uprn IS NOT NULL
              AND p.uprn IS NOT NULL
              AND e.uprn = p.uprn
              AND e.property_id IS NULL
        """))
        print(f"UPRN-matched {result.rowcount:,} EPC certificates to properties.")


def step2_postcode_match(engine):
    """Step 2: Match EPC records to properties via same postcode + fuzzy address."""
    print("\n=== Step 2: Fuzzy address matching by postcode ===")

    # Get unmatched EPC records grouped by postcode
    with engine.connect() as conn:
        unmatched_count = conn.execute(text(
            "SELECT COUNT(*) FROM epc_certificates WHERE property_id IS NULL AND postcode IS NOT NULL"
        )).scalar()
        print(f"Unmatched EPC records with postcode: {unmatched_count:,}")

        if unmatched_count == 0:
            return

        # Get distinct postcodes that have both unmatched EPC and properties
        postcodes = conn.execute(text("""
            SELECT DISTINCT REPLACE(UPPER(e.postcode), ' ', '') AS pc
            FROM epc_certificates e
            JOIN properties p ON p.postcode = REPLACE(UPPER(e.postcode), ' ', '')
            WHERE e.property_id IS NULL
              AND e.postcode IS NOT NULL
            ORDER BY pc
        """)).scalars().all()

    print(f"Postcodes to process: {len(postcodes):,}")

    total_matched = 0

    for postcode in tqdm(postcodes, desc="Fuzzy matching"):
        with engine.connect() as conn:
            # Get properties for this postcode
            props = conn.execute(text("""
                SELECT id, full_address FROM properties WHERE postcode = :pc
            """), {"pc": postcode}).fetchall()

            if not props:
                continue

            # Get unmatched EPC records for this postcode
            epcs = conn.execute(text("""
                SELECT id, COALESCE(address1, '') || ' ' || COALESCE(address2, '') || ' ' ||
                       COALESCE(address3, '') || ' ' || COALESCE(postcode, '') AS full_address
                FROM epc_certificates
                WHERE REPLACE(UPPER(postcode), ' ', '') = :pc
                  AND property_id IS NULL
            """), {"pc": postcode}).fetchall()

            if not epcs:
                continue

        # Normalize property addresses
        prop_addresses = [(p[0], normalize_address(p[1])) for p in props]

        updates = []
        for epc_id, epc_addr_raw in epcs:
            epc_addr = normalize_address(epc_addr_raw)
            best_score = 0
            best_prop_id = None

            for prop_id, prop_addr in prop_addresses:
                score = fuzz.token_set_ratio(epc_addr, prop_addr)
                if score > best_score:
                    best_score = score
                    best_prop_id = prop_id

            if best_score >= MATCH_THRESHOLD and best_prop_id is not None:
                updates.append({"epc_id": epc_id, "property_id": best_prop_id})

        if updates:
            with engine.begin() as conn:
                conn.execute(
                    text("UPDATE epc_certificates SET property_id = :property_id WHERE id = :epc_id"),
                    updates,
                )
            total_matched += len(updates)

    print(f"Fuzzy-matched {total_matched:,} EPC certificates to properties.")


def step3_update_property_locations(engine, uprn_coords: dict):
    """Step 3: Update property locations from UPRN coordinates."""
    print("\n=== Step 3: Update property locations ===")

    if not uprn_coords:
        # Try to get coordinates from EPC records that have UPRN
        print("No UPRN coordinate file provided. Skipping location update.")
        return

    with engine.connect() as conn:
        # Get properties with UPRN but no location
        props = conn.execute(text("""
            SELECT id, uprn FROM properties
            WHERE uprn IS NOT NULL AND location IS NULL
        """)).fetchall()

    print(f"Properties needing location update: {len(props):,}")

    updates = []
    for prop_id, uprn in props:
        if uprn in uprn_coords:
            lat, lng = uprn_coords[uprn]
            updates.append({"id": prop_id, "lat": lat, "lng": lng})

    if updates:
        for i in range(0, len(updates), BATCH_SIZE):
            batch = updates[i:i + BATCH_SIZE]
            with engine.begin() as conn:
                conn.execute(
                    text("""
                        UPDATE properties
                        SET location = ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography
                        WHERE id = :id
                    """),
                    batch,
                )
        print(f"Updated locations for {len(updates):,} properties.")
    else:
        print("No location updates needed.")


def step4_propagate_uprn(engine):
    """Step 4: Copy UPRN from matched EPC records to properties that don't have one."""
    print("\n=== Step 4: Propagate UPRN from EPC to properties ===")

    with engine.connect() as conn:
        result = conn.execute(text("""
            UPDATE properties p
            SET uprn = e.uprn
            FROM (
                SELECT DISTINCT ON (property_id) property_id, uprn
                FROM epc_certificates
                WHERE property_id IS NOT NULL AND uprn IS NOT NULL
                ORDER BY property_id, lodgement_date DESC
            ) e
            WHERE p.id = e.property_id
              AND p.uprn IS NULL
        """))
        print(f"Propagated UPRN to {result.rowcount:,} properties.")


def run_matching(uprn_csv: str | None = None, fuzzy_only: bool = False):
    engine = create_engine(
        settings.database_url.replace("+asyncpg", "+psycopg2"),
        pool_size=4,
    )

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("Connected to database.")

    # Print current state
    with engine.connect() as conn:
        total_props = conn.execute(text("SELECT COUNT(*) FROM properties")).scalar()
        total_epc = conn.execute(text("SELECT COUNT(*) FROM epc_certificates")).scalar()
        matched_epc = conn.execute(text("SELECT COUNT(*) FROM epc_certificates WHERE property_id IS NOT NULL")).scalar()
        located_props = conn.execute(text("SELECT COUNT(*) FROM properties WHERE location IS NOT NULL")).scalar()
        print(f"\nCurrent state:")
        print(f"  Properties: {total_props:,} ({located_props:,} with location)")
        print(f"  EPC certificates: {total_epc:,} ({matched_epc:,} already matched)")

    uprn_coords = load_uprn_coordinates(engine, uprn_csv) if uprn_csv else {}

    if not fuzzy_only:
        step1_uprn_match(engine)

    step2_postcode_match(engine)
    step4_propagate_uprn(engine)
    step3_update_property_locations(engine, uprn_coords)

    # Final stats
    with engine.connect() as conn:
        matched_epc = conn.execute(text("SELECT COUNT(*) FROM epc_certificates WHERE property_id IS NOT NULL")).scalar()
        total_epc = conn.execute(text("SELECT COUNT(*) FROM epc_certificates")).scalar()
        located_props = conn.execute(text("SELECT COUNT(*) FROM properties WHERE location IS NOT NULL")).scalar()
        total_props = conn.execute(text("SELECT COUNT(*) FROM properties")).scalar()
        print(f"\nFinal state:")
        print(f"  EPC matched: {matched_epc:,}/{total_epc:,} ({matched_epc/total_epc*100:.1f}%)" if total_epc else "  No EPC records")
        print(f"  Properties with location: {located_props:,}/{total_props:,} ({located_props/total_props*100:.1f}%)" if total_props else "  No properties")

    engine.dispose()


def main():
    parser = argparse.ArgumentParser(description="Match properties to EPC via UPRN + fuzzy address")
    parser.add_argument("--uprn-csv", help="Path to UPRN CSV with coordinates (UPRN, LATITUDE, LONGITUDE)")
    parser.add_argument("--fuzzy-only", action="store_true", help="Skip UPRN exact match, only do fuzzy")
    args = parser.parse_args()
    run_matching(uprn_csv=args.uprn_csv, fuzzy_only=args.fuzzy_only)


if __name__ == "__main__":
    main()
