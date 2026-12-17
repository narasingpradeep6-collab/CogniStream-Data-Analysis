
import polars as pl
from pathlib import Path


# 1. Locate project directory

PROJECT_DIR = Path(__file__).resolve().parent.parent


# 2. Define input and output file paths

INPUT_FILE = PROJECT_DIR / "data" / "raw" / "developer_activity.json"

OUTPUT_FILE = PROJECT_DIR / "data" / "processed" / "cleaned_activity.parquet"


# 3. Read raw dataset

df = pl.read_json(INPUT_FILE)

print("Raw dataset loaded successfully!")
print("Total records:", df.height)
print("Total columns:", df.width)
print("\nOriginal schema:")
print(df.schema)


# 4. Convert timestamp string into datetime

df = df.with_columns(
    pl.col("timestamp")
    .str.to_datetime(
        format="%Y-%m-%dT%H:%M:%S%.f%:z",
        strict=False
    )
    .alias("timestamp")
)

print("\nTimestamp converted successfully!")
print(df.select("timestamp").head(5))

print("\nUpdated schema:")
print(df.schema)


# 5. Remove duplicate events

records_before = df.height

df = df.unique(
    subset=["event_id"],
    keep="first"
)

records_after = df.height

duplicates_removed = records_before - records_after

print("\n========== DUPLICATE REMOVAL ==========")
print("Records before cleaning:", records_before)
print("Records after cleaning:", records_after)
print("Duplicates removed:", duplicates_removed)

# 6. Remove records with missing essential values

records_before = df.height

essential_columns = [
    "event_id",
    "developer_id",
    "source",
    "event_type",
    "timestamp",
    "project_id",
    "duration_seconds"
]

df = df.drop_nulls(
    subset=essential_columns
)

records_after = df.height

missing_records_removed = records_before - records_after

print("\n========== MISSING VALUE CLEANING ==========")
print("Records before cleaning:", records_before)
print("Records after cleaning:", records_after)
print("Records removed due to missing values:", missing_records_removed)



# 7. Standardize text columns

df = df.with_columns(
    pl.col("source").str.to_lowercase().str.strip_chars(),
    pl.col("event_type").str.to_lowercase().str.strip_chars(),
    pl.col("developer_id").str.strip_chars(),
    pl.col("project_id").str.strip_chars()
)

print("\n========== TEXT STANDARDIZATION ==========")
print("Text columns standardized successfully!")

print("\nUnique sources:")
print(df["source"].unique().sort())

print("\nUnique event types:")
print(df["event_type"].unique().sort())


# 8. Remove invalid duration records

records_before = df.height

df = df.filter(
    pl.col("duration_seconds") > 0
)

records_after = df.height

invalid_records_removed = records_before - records_after

print("\n========== DURATION VALIDATION ==========")
print("Records before validation:", records_before)
print("Records after validation:", records_after)
print("Invalid duration records removed:", invalid_records_removed)


# 9. Save cleaned dataset as Parquet

df.write_parquet(OUTPUT_FILE)

print("\n========== DATA SAVING ==========")
print("Cleaned dataset saved successfully!")
print("Output location:", OUTPUT_FILE)
print("Total cleaned records:", df.height)
print("Total columns:", df.width)


# 10. Verify the saved dataset

cleaned_df = pl.read_parquet(OUTPUT_FILE)

print("\n========== FINAL DATASET VERIFICATION ==========")
print("Verified records:", cleaned_df.height)
print("Verified columns:", cleaned_df.width)

print("\nFinal schema:")
print(cleaned_df.schema)

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
