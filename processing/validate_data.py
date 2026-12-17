
import polars as pl
from pathlib import Path


# 1. Locate the project directory and dataset

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "data" / "raw" / "developer_activity.json"


# 2. Read JSON dataset using Polars

df = pl.read_json(INPUT_FILE)

print("\n========== DATASET INFORMATION ==========")

print("Total records:", df.height)
print("Total columns:", df.width)

print("\nSchema:")
print(df.schema)


# 3. Check required columns

required_columns = [
    "event_id",
    "developer_id",
    "source",
    "event_type",
    "timestamp",
    "project_id",
    "duration_seconds",
    "metadata"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

print("\nMissing columns:", missing_columns)


# 4. Check missing values in original dataset

print("\n========== MISSING VALUE CHECK ==========")

null_counts = df.select(
    pl.all().null_count()
)

print(null_counts)

has_missing_values = any(
    value > 0 for value in null_counts.row(0)
)


# 5. Check duplicate event IDs

duplicate_count = df.height - df["event_id"].n_unique()

print("\nDuplicate event IDs:", duplicate_count)


# 6. Check invalid activity sources

valid_sources = ["github", "slack", "jira", "ide"]

invalid_sources = df.filter(
    ~pl.col("source").is_in(valid_sources)
)

print("Invalid sources:", invalid_sources.height)


# 7. Check invalid durations

invalid_durations = df.filter(
    pl.col("duration_seconds") <= 0
)

print("Invalid durations:", invalid_durations.height)


# 8. Check timestamp validity

df = df.with_columns(
    pl.col("timestamp")
    .str.to_datetime(
        format="%Y-%m-%dT%H:%M:%S%.f%:z",
        strict=False
    )
    .alias("parsed_timestamp")
)

invalid_timestamps = df["parsed_timestamp"].null_count()

print("Invalid timestamps:", invalid_timestamps)


# 9. Activity source distribution

print("\n========== SOURCE DISTRIBUTION ==========")

print(
    df.group_by("source")
    .len()
    .sort("source")
)


# 10. Developer activity distribution

print("\n========== DEVELOPER DISTRIBUTION ==========")

print(
    df.group_by("developer_id")
    .len()
    .sort("developer_id")
)


# 11. Final validation result

if (
    not missing_columns
    and not has_missing_values
    and duplicate_count == 0
    and invalid_sources.height == 0
    and invalid_durations.height == 0
    and invalid_timestamps == 0
):
    print("\n====================================")
    print("DATA VALIDATION PASSED!")
    print("All validation checks are successful.")
    print("====================================")

else:
    print("\n====================================")
    print("DATA VALIDATION FAILED!")
    print("Please check the errors above.")
    print("====================================")
