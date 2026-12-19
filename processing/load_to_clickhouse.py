import os
from dotenv import load_dotenv

load_dotenv()
import polars as pl
import clickhouse_connect
import json
from pathlib import Path

# Locate project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load cleaned dataset
file_path = PROJECT_ROOT / "data" / "processed" / "cleaned_activity.parquet"
df = pl.read_parquet(file_path)

print("Cleaned dataset loaded:", df.height, "records")

# Connect to ClickHouse
client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST"),
    port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
    username=os.getenv("CLICKHOUSE_USER"),
    password=os.getenv("CLICKHOUSE_PASSWORD"),
    database=os.getenv("CLICKHOUSE_DATABASE")
    
)

# Prepare records
rows = []

for row in df.iter_rows(named=True):
    row["metadata"] = json.dumps(row["metadata"])
    rows.append([
        row["event_id"],
        row["developer_id"],
        row["source"],
        row["event_type"],
        row["timestamp"],
        row["project_id"],
        row["duration_seconds"],
        row["metadata"]
    ])

# Insert records
client.insert(
    "developer_activity",
    rows,
    column_names=[
        "event_id",
        "developer_id",
        "source",
        "event_type",
        "timestamp",
        "project_id",
        "duration_seconds",
        "metadata"
    ]
)

print("Successfully loaded", len(rows), "records into ClickHouse!")

client.close()
