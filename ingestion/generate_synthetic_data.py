
import json
import random
import uuid

from datetime import datetime, timedelta, timezone
from pathlib import Path


# 1. Configuration

TOTAL_EVENTS = 500

DEVELOPERS = [
    "DEV001",
    "DEV002",
    "DEV003",
    "DEV004",
    "DEV005"
]

PROJECTS = [
    "PROJ001",
    "PROJ002",
    "PROJ003"
]

OUTPUT_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "raw"
    / "developer_activity.json"
)


# 2. Activity definitions

ACTIVITIES = {
    "github": [
        "commit",
        "pull_request_created",
        "pull_request_reviewed"
    ],

    "slack": [
        "message_sent",
        "mention_received",
        "notification_received"
    ],

    "jira": [
        "issue_created",
        "issue_updated",
        "task_completed"
    ],

    "ide": [
        "coding_session",
        "idle_period",
        "context_switch"
    ]
}


# 3. Generate one activity event

def generate_event():

    source = random.choice(list(ACTIVITIES.keys()))

    event_type = random.choice(ACTIVITIES[source])

    developer = random.choice(DEVELOPERS)

    project = random.choice(PROJECTS)

    start_time = datetime.now(timezone.utc) - timedelta(days=7)

    random_seconds = random.randint(0, 7 * 24 * 60 * 60)

    timestamp = start_time + timedelta(seconds=random_seconds)

    duration = random.randint(30, 3600)

    event = {
        "event_id": str(uuid.uuid4()),

        "developer_id": developer,

        "source": source,

        "event_type": event_type,

        "timestamp": timestamp.isoformat(),

        "project_id": project,

        "duration_seconds": duration,

        "metadata": {
            "generated": True,
            "activity_category": source
        }
    }

    return event


# 4. Generate the complete dataset

def generate_dataset():

    random.seed(42)

    events = []

    for _ in range(TOTAL_EVENTS):

        event = generate_event()

        events.append(event)

    # Sort events by timestamp

    events.sort(key=lambda x: x["timestamp"])

    return events


# 5. Save dataset as JSON

def save_dataset(events):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            events,
            file,
            indent=4
        )

    print("Synthetic data generated successfully!")

    print(f"Total events: {len(events)}")

    print(f"Output location: {OUTPUT_FILE}")


# 6. Main execution

if __name__ == "__main__":

    dataset = generate_dataset()

    save_dataset(dataset)
