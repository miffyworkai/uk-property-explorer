"""Load EPC certificate data from CSV into Supabase.

Ports logic from sidequest/postcode_codes/epc_uprn_db.py:
- Reads combined EPC certificates CSV
- Filters to required columns
- Bulk inserts into epc_certificates table

Usage:
    python -m app.ingestion.epc_csv /path/to/combined_certificates.csv

Accepts any EPC CSV that has the standard MHCLG column names.
Can also process a directory of per-authority CSV files.
"""

import argparse
import os
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import settings

CHUNK_SIZE = 100_000

# Columns to extract from EPC data (matching epc_uprn_db.py EPC_COLUMNS)
EPC_COLUMNS = [
    "LMK_KEY", "POSTCODE", "ADDRESS1", "ADDRESS2", "ADDRESS3",
    "LOCAL_AUTHORITY_LABEL", "CONSTITUENCY_LABEL", "POSTTOWN",
    "BUILDING_REFERENCE_NUMBER", "CURRENT_ENERGY_RATING",
    "POTENTIAL_ENERGY_RATING", "CURRENT_ENERGY_EFFICIENCY",
    "POTENTIAL_ENERGY_EFFICIENCY", "PROPERTY_TYPE", "BUILT_FORM",
    "INSPECTION_DATE", "LOCAL_AUTHORITY", "CONSTITUENCY", "COUNTY",
    "LODGEMENT_DATE", "TRANSACTION_TYPE", "ENVIRONMENT_IMPACT_CURRENT",
    "ENVIRONMENT_IMPACT_POTENTIAL", "ENERGY_CONSUMPTION_CURRENT",
    "ENERGY_CONSUMPTION_POTENTIAL", "LIGHTING_COST_CURRENT",
    "LIGHTING_COST_POTENTIAL", "HEATING_COST_CURRENT",
    "HEATING_COST_POTENTIAL", "HOT_WATER_COST_CURRENT",
    "HOT_WATER_COST_POTENTIAL", "TOTAL_FLOOR_AREA", "ENERGY_TARIFF",
    "MAINS_GAS_FLAG", "FLOOR_LEVEL", "FLAT_TOP_STOREY",
    "FLAT_STOREY_COUNT", "MULTI_GLAZE_PROPORTION", "GLAZED_TYPE",
    "GLAZED_AREA", "EXTENSION_COUNT", "NUMBER_HABITABLE_ROOMS",
    "NUMBER_HEATED_ROOMS", "LOW_ENERGY_LIGHTING",
    "NUMBER_OPEN_FIREPLACES", "HOTWATER_DESCRIPTION",
    "HOT_WATER_ENERGY_EFF", "HOT_WATER_ENV_EFF",
    "WINDOWS_ENERGY_EFF", "WINDOWS_ENV_EFF", "WALLS_DESCRIPTION",
    "WALLS_ENERGY_EFF", "WALLS_ENV_EFF", "SECONDHEAT_DESCRIPTION",
    "ROOF_ENERGY_EFF", "ROOF_ENV_EFF", "MAINHEAT_DESCRIPTION",
    "MAINHEAT_ENERGY_EFF", "MAINHEAT_ENV_EFF",
    "MAINHEATC_ENERGY_EFF", "MAINHEATC_ENV_EFF",
    "LIGHTING_ENERGY_EFF", "LIGHTING_ENV_EFF",
    "SOLAR_WATER_HEATING_FLAG", "MECHANICAL_VENTILATION",
    "CONSTRUCTION_AGE_BAND", "LODGEMENT_DATETIME", "TENURE",
    "FIXED_LIGHTING_OUTLETS_COUNT", "LOW_ENERGY_FIXED_LIGHT_COUNT",
    "UPRN",
]

# Map EPC CSV columns to our DB column names
DB_COLUMN_MAP = {
    "LMK_KEY": "lmk_key",
    "POSTCODE": "postcode",
    "ADDRESS1": "address1",
    "ADDRESS2": "address2",
    "ADDRESS3": "address3",
    "POSTTOWN": "posttown",
    "CURRENT_ENERGY_RATING": "current_energy_rating",
    "POTENTIAL_ENERGY_RATING": "potential_energy_rating",
    "CURRENT_ENERGY_EFFICIENCY": "current_energy_efficiency",
    "POTENTIAL_ENERGY_EFFICIENCY": "potential_energy_efficiency",
    "ENVIRONMENT_IMPACT_CURRENT": "environment_impact_current",
    "ENVIRONMENT_IMPACT_POTENTIAL": "environment_impact_potential",
    "ENERGY_CONSUMPTION_CURRENT": "energy_consumption_current",
    "ENERGY_CONSUMPTION_POTENTIAL": "energy_consumption_potential",
    "PROPERTY_TYPE": "property_type",
    "BUILT_FORM": "built_form",
    "TOTAL_FLOOR_AREA": "total_floor_area",
    "FLOOR_LEVEL": "floor_level",
    "FLAT_TOP_STOREY": "flat_top_storey",
    "FLAT_STOREY_COUNT": "flat_storey_count",
    "EXTENSION_COUNT": "extension_count",
    "NUMBER_HABITABLE_ROOMS": "number_habitable_rooms",
    "NUMBER_HEATED_ROOMS": "number_heated_rooms",
    "NUMBER_OPEN_FIREPLACES": "number_open_fireplaces",
    "CONSTRUCTION_AGE_BAND": "construction_age_band",
    "TENURE": "tenure",
    "LIGHTING_COST_CURRENT": "lighting_cost_current",
    "LIGHTING_COST_POTENTIAL": "lighting_cost_potential",
    "HEATING_COST_CURRENT": "heating_cost_current",
    "HEATING_COST_POTENTIAL": "heating_cost_potential",
    "HOT_WATER_COST_CURRENT": "hot_water_cost_current",
    "HOT_WATER_COST_POTENTIAL": "hot_water_cost_potential",
    "ENERGY_TARIFF": "energy_tariff",
    "MAINS_GAS_FLAG": "mains_gas_flag",
    "MAINHEAT_DESCRIPTION": "mainheat_description",
    "MAINHEAT_ENERGY_EFF": "mainheat_energy_eff",
    "MAINHEAT_ENV_EFF": "mainheat_env_eff",
    "HOTWATER_DESCRIPTION": "hotwater_description",
    "HOT_WATER_ENERGY_EFF": "hot_water_energy_eff",
    "HOT_WATER_ENV_EFF": "hot_water_env_eff",
    "WALLS_DESCRIPTION": "walls_description",
    "WALLS_ENERGY_EFF": "walls_energy_eff",
    "WALLS_ENV_EFF": "walls_env_eff",
    "ROOF_ENERGY_EFF": "roof_energy_eff",
    "ROOF_ENV_EFF": "roof_env_eff",
    "WINDOWS_ENERGY_EFF": "windows_energy_eff",
    "WINDOWS_ENV_EFF": "windows_env_eff",
    "SECONDHEAT_DESCRIPTION": "secondheat_description",
    "LIGHTING_ENERGY_EFF": "lighting_energy_eff",
    "LIGHTING_ENV_EFF": "lighting_env_eff",
    "MULTI_GLAZE_PROPORTION": "multi_glaze_proportion",
    "GLAZED_TYPE": "glazed_type",
    "GLAZED_AREA": "glazed_area",
    "LOW_ENERGY_LIGHTING": "low_energy_lighting",
    "FIXED_LIGHTING_OUTLETS_COUNT": "fixed_lighting_outlets_count",
    "LOW_ENERGY_FIXED_LIGHT_COUNT": "low_energy_fixed_light_count",
    "SOLAR_WATER_HEATING_FLAG": "solar_water_heating_flag",
    "MECHANICAL_VENTILATION": "mechanical_ventilation",
    "LOCAL_AUTHORITY": "local_authority",
    "LOCAL_AUTHORITY_LABEL": "local_authority_label",
    "CONSTITUENCY": "constituency",
    "CONSTITUENCY_LABEL": "constituency_label",
    "COUNTY": "county",
    "INSPECTION_DATE": "inspection_date",
    "LODGEMENT_DATE": "lodgement_date",
    "LODGEMENT_DATETIME": "lodgement_datetime",
    "TRANSACTION_TYPE": "transaction_type",
    "UPRN": "uprn",
}

# Integer columns that need type coercion
INT_COLS = [
    "current_energy_efficiency", "potential_energy_efficiency",
    "environment_impact_current", "environment_impact_potential",
    "flat_storey_count", "extension_count", "number_habitable_rooms",
    "number_heated_rooms", "number_open_fireplaces", "low_energy_lighting",
    "fixed_lighting_outlets_count", "low_energy_fixed_light_count",
]

NUMERIC_COLS = [
    "energy_consumption_current", "energy_consumption_potential",
    "total_floor_area", "lighting_cost_current", "lighting_cost_potential",
    "heating_cost_current", "heating_cost_potential",
    "hot_water_cost_current", "hot_water_cost_potential",
]


def find_csv_files(path: str) -> list[str]:
    """Find all EPC certificate CSV files, handling both single file and directory."""
    p = Path(path)
    if p.is_file():
        return [str(p)]
    if p.is_dir():
        files = []
        for f in p.rglob("certificates.csv"):
            files.append(str(f))
        if not files:
            # Try any CSV
            files = [str(f) for f in p.rglob("*.csv")]
        return sorted(files)
    return []


def process_chunk(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and prepare a chunk for insertion."""
    # Only keep columns we have mappings for
    available = [c for c in EPC_COLUMNS if c in df.columns]
    df = df[available].copy()

    # Rename to DB column names
    rename_map = {k: v for k, v in DB_COLUMN_MAP.items() if k in df.columns}
    df = df.rename(columns=rename_map)

    # Drop rows without lmk_key
    df = df.dropna(subset=["lmk_key"])
    df = df[df["lmk_key"].str.strip() != ""]

    # Coerce types
    for col in INT_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Parse dates
    for date_col in ["inspection_date", "lodgement_date"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce").dt.date

    if "lodgement_datetime" in df.columns:
        df["lodgement_datetime"] = pd.to_datetime(df["lodgement_datetime"], errors="coerce")

    # Truncate single-char rating columns
    for col in ["current_energy_rating", "potential_energy_rating"]:
        if col in df.columns:
            df[col] = df[col].str.strip().str[:1].str.upper()

    # Clean UPRN
    if "uprn" in df.columns:
        df["uprn"] = df["uprn"].astype(str).str.replace(r"\.0$", "", regex=True)
        df.loc[df["uprn"].isin(["", "nan", "None"]), "uprn"] = None

    # Replace empty strings with None
    str_cols = df.select_dtypes(include=["object"]).columns
    df[str_cols] = df[str_cols].where(df[str_cols] != "", None)

    return df


def load_epc(path: str):
    engine = create_engine(
        settings.database_url.replace("+asyncpg", "+psycopg2"),
        pool_size=4,
    )

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("Connected to database.")

    csv_files = find_csv_files(path)
    if not csv_files:
        print(f"No CSV files found at {path}")
        return

    print(f"Found {len(csv_files)} CSV file(s) to process.")

    total_inserted = 0

    for csv_file in csv_files:
        print(f"\nProcessing: {csv_file}")

        for chunk in tqdm(
            pd.read_csv(csv_file, chunksize=CHUNK_SIZE, low_memory=False, dtype=str),
            desc=f"  Loading",
        ):
            df = process_chunk(chunk)
            if df.empty:
                continue

            # Build records
            db_cols = [v for v in DB_COLUMN_MAP.values() if v in df.columns]
            records = df[db_cols].to_dict("records")

            # Replace NaN/NaT with None
            for rec in records:
                for k, v in rec.items():
                    if pd.isna(v):
                        rec[k] = None

            if not records:
                continue

            # Build parameterized INSERT
            col_names = ", ".join(db_cols)
            placeholders = ", ".join(f":{col}" for col in db_cols)
            sql = text(f"""
                INSERT INTO epc_certificates ({col_names})
                VALUES ({placeholders})
                ON CONFLICT (lmk_key) DO NOTHING
            """)

            with engine.begin() as conn:
                conn.execute(sql, records)

            total_inserted += len(records)

    print(f"\nDone. Processed {total_inserted:,} EPC records.")

    with engine.connect() as conn:
        count = conn.execute(text("SELECT COUNT(*) FROM epc_certificates")).scalar()
        print(f"Total EPC certificates in database: {count:,}")

    engine.dispose()


def main():
    parser = argparse.ArgumentParser(description="Load EPC certificate data")
    parser.add_argument("path", help="Path to EPC CSV file or directory of certificate CSVs")
    args = parser.parse_args()
    load_epc(args.path)


if __name__ == "__main__":
    main()
