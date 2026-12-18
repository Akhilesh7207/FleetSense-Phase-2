
from pathlib import Path

import duckdb

from fleetsense.features import (
    add_calendar_features,
    add_lag_features,
    add_public_holiday_features,
    add_rolling_features,
)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "hourly_demand_2025-10.parquet"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "features_2025-10.parquet"
)


def build_features() -> None:
    """Build hourly demand features from the DuckDB Parquet source."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Hourly demand file not found: {INPUT_FILE}"
        )

    print("Reading hourly demand data using DuckDB...")

    # Read the hourly demand Parquet file through DuckDB.
    with duckdb.connect() as connection:
        df = connection.execute(
            """
            SELECT
                zone_id,
                pickup_hour,
                trip_count
            FROM read_parquet(?)
            ORDER BY zone_id, pickup_hour
            """,
            [str(INPUT_FILE)],
        ).fetchdf()

    print(f"Loaded {len(df):,} hourly records.")

    print("Adding lag features...")
    df = add_lag_features(df)

    print("Adding rolling features...")
    df = add_rolling_features(df)

    print("Adding calendar features...")
    df = add_calendar_features(df)

    print("Adding public-holiday features...")
    df = add_public_holiday_features(df)

    # Create the output directory if it does not exist.
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    print("Writing feature table to Parquet...")

    # Write the resulting feature table using DuckDB.
    with duckdb.connect() as connection:
        connection.register("feature_dataframe", df)
        connection.execute(
            """
            COPY feature_dataframe
            TO ?
            (FORMAT PARQUET, COMPRESSION ZSTD)
            """,
            [str(OUTPUT_FILE)],
        )

    print("\nFeature pipeline completed successfully!")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Total records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Feature columns: {', '.join(df.columns)}")


if __name__ == "__main__":
    build_features()
