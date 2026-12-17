
# ============================================================
# CogniStream - Cognitive Load Analysis Engine
# ============================================================

import polars as pl
from pathlib import Path


# 1. LOCATE PROJECT ROOT

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "cleaned_activity.parquet"
)


# 2. LOAD CLEANED DATASET

df = pl.read_parquet(DATA_PATH)

print("Cleaned dataset loaded successfully!")
print("Total events:", df.height)


# 3. DEFINE ACTIVITY CATEGORIES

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


# 4. CLASSIFY ACTIVITY EVENTS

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

print("\nActivity categories created successfully!")


# 5. CALCULATE DEVELOPER ACTIVITY INDICATORS

developer_activity = df.group_by(
    "developer_id"
).agg(

    pl.len().alias("total_events"),

    (
        pl.col("activity_category") == "development_work"
    ).sum().alias("development_events"),

    (
        pl.col("activity_category") == "collaboration"
    ).sum().alias("collaboration_events"),

    (
        pl.col("activity_category") == "interruption_signal"
    ).sum().alias("interruption_events"),

    (
        pl.col("event_type") == "context_switch"
    ).sum().alias("context_switch_events")

).sort("developer_id")


# 6. DISPLAY ACTIVITY INDICATORS

print("\n========== DEVELOPER ACTIVITY INDICATORS ==========")

print(developer_activity)


# 7. CALCULATE ACTIVITY RATIOS

developer_activity = developer_activity.with_columns(

    (
        pl.col("development_events")
        / pl.col("total_events")
        * 100
    ).round(2).alias("development_percentage"),

    (
        pl.col("collaboration_events")
        / pl.col("total_events")
        * 100
    ).round(2).alias("collaboration_percentage"),

    (
        pl.col("interruption_events")
        / pl.col("total_events")
        * 100
    ).round(2).alias("interruption_percentage")

)


# 8. DISPLAY ACTIVITY RATIOS

print("\n========== DEVELOPER ACTIVITY RATIOS ==========")

print(
    developer_activity.select(
        [
            "developer_id",
            "development_percentage",
            "collaboration_percentage",
            "interruption_percentage"
        ]
    )
)


# 9. COGNITIVE LOAD ANALYSIS COMPLETED


# 9. CALCULATE CATEGORY TRANSITIONS

# Sort activities by developer and timestamp
sorted_df = df.sort(
    ["developer_id", "timestamp"]
)

# Get previous activity category
sorted_df = sorted_df.with_columns(
    pl.col("activity_category")
    .shift(1)
    .over("developer_id")
    .alias("previous_category")
)

# Count transitions between different activity categories
transition_counts = (
    sorted_df
    .filter(pl.col("previous_category").is_not_null())
    .group_by("developer_id")
    .agg(
        (
            pl.col("activity_category")
            != pl.col("previous_category")
        ).sum().alias("category_transitions")
    )
)

# Join transition counts with developer activity metrics
developer_activity = developer_activity.join(
    transition_counts,
    on="developer_id",
    how="left"
)

# Calculate category transition percentage
developer_activity = developer_activity.with_columns(
    (
        pl.col("category_transitions")
        / (pl.col("total_events") - 1)
        * 100
    ).round(2).alias("context_switch_percentage")
)


# 10. CALCULATE COGNITIVE LOAD PROXY SCORE

developer_activity = developer_activity.with_columns(

    (
        pl.col("interruption_percentage") * 0.40
        +
        pl.col("context_switch_percentage") * 0.35
        +
        pl.col("collaboration_percentage") * 0.25
    ).round(2).alias("cognitive_load_score")

)


# 11. CLASSIFY COGNITIVE LOAD LEVEL

developer_activity = developer_activity.with_columns(

    pl.when(pl.col("cognitive_load_score") < 35)
    .then(pl.lit("Low"))

    .when(pl.col("cognitive_load_score") < 65)
    .then(pl.lit("Moderate"))

    .otherwise(pl.lit("High"))

    .alias("cognitive_load_level")

)


# 12. DISPLAY FINAL COGNITIVE LOAD RESULTS

print("\n========== COGNITIVE LOAD PROXY RESULTS ==========")

print(
    developer_activity.select(
        [
            "developer_id",
            "interruption_percentage",
            "context_switch_percentage",
            "collaboration_percentage",
            "cognitive_load_score",
            "cognitive_load_level"
        ]
    ).sort("developer_id")
)

print("\nCOGNITIVE LOAD ANALYSIS COMPLETED!")
