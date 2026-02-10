"""Load census/indicator metrics from CSV into Supabase via PostgREST.

Reads metric CSVs with columns: Area code, Area name, <year columns>
Melts wide format to long format (area_code, metric_name, year, value)
Groups metrics into 6 categories.

Usage:
    python -m app.ingestion.census_csv /path/to/census/
    python -m app.ingestion.census_csv /path/to/census/ --category Education
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.ingestion.rest_client import IngestionRestClient

BATCH_SIZE = 5_000

# Categories and their CSV filenames
CATEGORIES: dict[str, list[str]] = {
    "Education": [
        "16 to 64yo with No Qualifications",
        "Further Education and Skills Participation",
        "Pupils at Expected Standards by End of Primary",
        "Early Years Literacy Level",
        "State funded Schools and Nursery Schools rated Good or Outstanding",
        "Early Years Communication and Language",
        "Further Education and Skills Achievements",
        "Persistent Absences for All Pupils",
        "Early Years Mathematics Level",
        "Level 3 or Above Qualifications",
        "GCSEs and Equivalent in English and Maths",
    ],
    "Economic": [
        "Active Enterprises",
        "Business Deaths",
        "Business Births",
        "Gross Value Added per Hour Worked",
        "High Growth Business",
    ],
    "Affluence": [
        "Gross Median Weekly Pay",
        "Gross Disposable Income",
        "Employment Rate",
        "Modelled Unemployment",
        "Economic Inactivity Rate",
    ],
    "Health and Wellbeing": [
        "Obesity Prevelance",
        "Male Health Span",
        "Happiness",
        "Average Anxiety",
        "Life Worthwhile",
        "Female Health Span",
        "Cigarette Smokers",
        "Cancer Diagnosis at Stage 1 and 2",
        "Satisfaction",
    ],
    "Infrastructure and Connectivity": [
        "5G Coverage",
        "Average Cycling to Work Time",
        "Average Travel to Work using Public Transport and Walking",
        "Gigabit Broadband Percentage",
        "Average Drive to Work Time",
        "4G Coverage",
    ],
    "Housing and Development": [
        "Additions to Housing Stock",
    ],
}

# Reverse lookup: metric name -> category
METRIC_TO_CATEGORY = {}
for cat, metrics in CATEGORIES.items():
    for m in metrics:
        METRIC_TO_CATEGORY[m] = cat
        METRIC_TO_CATEGORY[m + ".csv"] = cat

# Year column pattern: matches "2020", "2019-20", "2019-2020", "2017-18"
YEAR_PATTERN = re.compile(r"^\d{4}(-\d{2,4})?$")


def detect_category(filename: str) -> str | None:
    stem = Path(filename).stem
    return METRIC_TO_CATEGORY.get(stem) or METRIC_TO_CATEGORY.get(filename)


def determine_unit(metric_name: str) -> str:
    name_lower = metric_name.lower()
    if any(w in name_lower for w in ["rate", "percentage", "coverage", "proportion", "prevalence", "prevelance"]):
        return "percent"
    if any(w in name_lower for w in ["pay", "income", "gva", "cost"]):
        return "gbp"
    if any(w in name_lower for w in ["time", "span"]):
        return "years"
    if any(w in name_lower for w in ["count", "stock", "additions", "enterprises", "births", "deaths"]):
        return "count"
    if any(w in name_lower for w in ["score", "satisfaction", "happiness", "anxiety", "worthwhile"]):
        return "score"
    return "value"


def parse_year(val: str) -> int | None:
    """Extract the start year as an integer. '2017-18' -> 2017, '2020' -> 2020."""
    s = str(val).strip()
    if YEAR_PATTERN.match(s):
        return int(s[:4])
    return None


def process_csv(csv_path: str, category: str) -> pd.DataFrame | None:
    """Read a census metric CSV and melt to long format."""
    df = pd.read_csv(csv_path, low_memory=False, dtype=str)

    year_columns = [col for col in df.columns if YEAR_PATTERN.match(str(col).strip())]
    if not year_columns:
        print(f"  No year columns found in {csv_path}. Columns: {df.columns.tolist()}")
        return None

    code_col = None
    name_col = None
    for col in df.columns:
        col_lower = col.strip().lower()
        if col_lower in ("area code", "areacode", "code"):
            code_col = col
        elif col_lower in ("area name", "areaname", "name"):
            name_col = col

    if code_col is None:
        print(f"  No 'Area code' column found in {csv_path}. Columns: {df.columns.tolist()}")
        return None

    metric_name = Path(csv_path).stem

    id_vars = [code_col]
    if name_col:
        id_vars.append(name_col)

    df_long = df.melt(
        id_vars=id_vars,
        value_vars=year_columns,
        var_name="year_raw",
        value_name="value",
    )

    rename = {code_col: "area_code"}
    if name_col:
        rename[name_col] = "area_name"
    df_long = df_long.rename(columns=rename)

    df_long["metric_name"] = metric_name
    df_long["category"] = category
    df_long["unit"] = determine_unit(metric_name)

    # Parse year to integer (smallint in DB)
    df_long["year"] = df_long["year_raw"].apply(parse_year)
    df_long = df_long.dropna(subset=["year"])
    df_long["year"] = df_long["year"].astype(int)

    df_long["value"] = pd.to_numeric(df_long["value"], errors="coerce")
    df_long = df_long.dropna(subset=["value"])

    # Filter to E&W area codes
    df_long = df_long[
        df_long["area_code"].str.startswith("E", na=False)
        | df_long["area_code"].str.startswith("W", na=False)
    ]

    if "area_name" not in df_long.columns:
        df_long["area_name"] = None

    df_long["area_name"] = df_long["area_name"].where(
        df_long["area_name"].notna() & (df_long["area_name"] != ""), None
    )

    return df_long[["area_code", "area_name", "category", "metric_name", "year", "value", "unit"]]


def find_csv_files(path: str, category_filter: str | None = None) -> list[tuple[str, str]]:
    p = Path(path)
    results = []

    if p.is_file():
        stem = p.stem
        cat = detect_category(stem)
        if cat is None and category_filter:
            cat = category_filter
        if cat is None:
            print(f"Cannot determine category for '{stem}'. Use --category flag.")
            return []
        results.append((str(p), cat))
        return results

    if p.is_dir():
        csv_files = sorted(p.glob("*.csv"))
        for f in csv_files:
            cat = detect_category(f.stem)
            if cat is None and category_filter:
                cat = category_filter
            if cat is None:
                print(f"  Skipping unknown metric: {f.name}")
                continue
            if category_filter and cat != category_filter:
                continue
            results.append((str(f), cat))

    return results


def load_census(path: str, category_filter: str | None = None):
    client = IngestionRestClient(timeout=120.0)

    if not client.health():
        print("ERROR: Cannot connect to Supabase PostgREST.")
        return
    print("Connected to Supabase PostgREST.")

    csv_files = find_csv_files(path, category_filter)
    if not csv_files:
        print(f"No valid census CSVs found at {path}")
        return

    print(f"Found {len(csv_files)} metric CSV(s) to process.")

    total_inserted = 0

    for csv_path, category in tqdm(csv_files, desc="Processing metrics"):
        metric_name = Path(csv_path).stem
        print(f"\n  {metric_name} ({category})")

        df = process_csv(csv_path, category)
        if df is None or df.empty:
            print(f"  No data to insert for {metric_name}")
            continue

        records = df.to_dict("records")

        # Replace NaN/NaT with None for JSON serialization
        for rec in records:
            for k, v in rec.items():
                if pd.isna(v):
                    rec[k] = None

        # Upsert in batches via PostgREST
        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i:i + BATCH_SIZE]
            try:
                client.bulk_upsert(
                    "census_metrics",
                    batch,
                    on_conflict="area_code,metric_name,year",
                )
            except Exception as e:
                print(f"\n  Error on batch {i // BATCH_SIZE}: {e}")
                continue

        total_inserted += len(records)
        print(f"  Inserted {len(records):,} records for {metric_name}")

    print(f"\nDone. Inserted {total_inserted:,} census metric records.")

    # Verify
    total = client.count("census_metrics")
    print(f"Total census records in database: {total:,}")
    client.close()


def main():
    parser = argparse.ArgumentParser(description="Load census/indicator metrics via PostgREST")
    parser.add_argument("path", help="Path to census CSV file or directory of metric CSVs")
    parser.add_argument(
        "--category", "-c",
        choices=sorted(CATEGORIES.keys()),
        help="Filter to a specific category",
    )
    args = parser.parse_args()
    load_census(args.path, category_filter=args.category)


if __name__ == "__main__":
    main()
