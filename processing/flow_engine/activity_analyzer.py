
import polars as pl
from pathlib import Path


# 1. Locate the project directory

PROJECT_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "cleaned_activity.parquet"
)


# 2. Load cleaned dataset

df = pl.read_parquet(INPUT_FILE)

print("Cleaned dataset loaded successfully!")
print("Total events:", df.height)


# 3. Define event categories

development_events = [
    "coding_session",
    "commit",
    "pull_request_created",
    "pull_request_reviewed",
    "task_completed"
]

collaboration_events = [
    "issue_created",
    "issue_updated",
    "message_sent"
]

interruption_events = [
    "context_switch",
    "idle_period",
    "mention_received",
    "notification_received"
]


# 4. Assign categories to events

df = df.with_columns(
    pl.when(pl.col("event_type").is_in(development_events))
    .then(pl.lit("development_work"))

    .when(pl.col("event_type").is_in(collaboration_events))
    .then(pl.lit("collaboration"))

    .when(pl.col("event_type").is_in(interruption_events))
    .then(pl.lit("interruption_signal"))

    .otherwise(pl.lit("unknown"))
    .alias("activity_category")
)


# 5. Display activity distribution

print("\n========== ACTIVITY CATEGORY DISTRIBUTION ==========")

print(
    df.group_by("activity_category")
    .len()
    .sort("activity_category")
)


# 6. Display event distribution

print("\n========== EVENT TYPE DISTRIBUTION ==========")

print(
    df.group_by("event_type")
    .len()
    .sort("event_type")
)


print("\nACTIVITY CLASSIFICATION COMPLETED!")


# 7. Calculate developer-level analytics

developer_metrics = df.group_by("developer_id").agg(

    # Total activity events
    pl.len().alias("total_events"),

    # Number of coding sessions
    (pl.col("event_type") == "coding_session")
    .sum()
    .alias("coding_sessions"),

    # Estimated coding time in seconds
    pl.when(pl.col("event_type") == "coding_session")
    .then(pl.col("duration_seconds"))
    .otherwise(0)
    .sum()
    .alias("coding_time_seconds"),

    # Number of context switches
    (pl.col("event_type") == "context_switch")
    .sum()
    .alias("context_switches"),

    # Total interruption signals
    (pl.col("activity_category") == "interruption_signal")
    .sum()
    .alias("interruption_signals")

).sort("developer_id")


# 8. Display developer metrics

print("\n========== DEVELOPER ANALYTICS ==========")

print(developer_metrics)


print("\nDEVELOPER ANALYTICS COMPLETED!")


# 9. Calculate focus sessions

# Keep only coding activities
coding_df = df.filter(
    pl.col("event_type") == "coding_session"
)

# Sort activities by developer and timestamp
coding_df = coding_df.sort(
    ["developer_id", "timestamp"]
)

# Calculate time gap between consecutive coding events
coding_df = coding_df.with_columns(
    pl.col("timestamp")
    .diff()
    .over("developer_id")
    .dt.total_seconds()
    .alias("gap_seconds")
)

# Start a new session if the gap is greater than 15 minutes
coding_df = coding_df.with_columns(
    (
        pl.col("gap_seconds").is_null()
        | (pl.col("gap_seconds") > 900)
    )
    .cast(pl.Int32)
    .alias("new_session")
)

# Assign session IDs separately to each developer
coding_df = coding_df.with_columns(
    pl.col("new_session")
    .cum_sum()
    .over("developer_id")
    .alias("session_id")
)

# Group coding events into focus sessions
focus_sessions = coding_df.group_by(
    ["developer_id", "session_id"]
).agg(
    pl.len().alias("events_in_session"),

    pl.col("timestamp").min().alias("session_start"),

    pl.col("timestamp").max().alias("session_end"),

    pl.col("duration_seconds")
    .sum()
    .alias("focus_duration_seconds")
)

# Display individual focus sessions
print("\n========== FOCUS SESSION DETAILS ==========")

print(
    focus_sessions.sort(
        ["developer_id", "session_id"]
    )
)

# Calculate focus sessions for each developer
focus_summary = focus_sessions.group_by(
    "developer_id"
).agg(
    pl.len().alias("total_focus_sessions"),

    pl.col("focus_duration_seconds")
    .sum()
    .alias("total_focus_time_seconds")
)

print("\n========== FOCUS SESSION SUMMARY ==========")

print(
    focus_summary.sort("developer_id")
)

print("\nFOCUS SESSION ANALYSIS COMPLETED!")

# 10. CONTEXT SWITCHING ANALYSIS

# Sort all activities by developer and timestamp
sorted_df = df.sort(
    ["developer_id", "timestamp"]
)

# Get the previous activity category for each developer
sorted_df = sorted_df.with_columns(
    pl.col("activity_category")
    .shift(1)
    .over("developer_id")
    .alias("previous_category")
)

# Identify category changes
sorted_df = sorted_df.with_columns(
    (
        pl.col("activity_category")
        != pl.col("previous_category")
    )
    .fill_null(False)
    .alias("is_context_switch")
)

# Count context switches for each developer
context_switch_summary = sorted_df.group_by(
    "developer_id"
).agg(
    pl.col("is_context_switch")
    .sum()
    .alias("total_context_switches")
)

print("\n========== CONTEXT SWITCHING SUMMARY ==========")
print(context_switch_summary.sort("developer_id"))

# Find the most common category transitions
transition_summary = (
    sorted_df
    .filter(pl.col("previous_category").is_not_null())
    .filter(pl.col("is_context_switch"))
    .group_by(
        ["previous_category", "activity_category"]
    )
    .agg(
        pl.len().alias("transition_count")
    )
    .sort("transition_count", descending=True)
)

print("\n========== MOST COMMON ACTIVITY TRANSITIONS ==========")
print(transition_summary)

print("\nCONTEXT SWITCHING ANALYSIS COMPLETED!")
