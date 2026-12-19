
import os
import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()


def get_clickhouse_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DATABASE")
    )


def get_developer_summary():
    client = get_clickhouse_client()

    try:
        query = """
        SELECT
            developer_id,
            count() AS total_events,
            countIf(event_type IN (
                'coding_session', 'commit',
                'pull_request_created',
                'pull_request_reviewed', 'task_completed'
            )) AS development_events,
            countIf(event_type IN (
                'issue_created', 'issue_updated', 'message_sent'
            )) AS collaboration_events,
            countIf(event_type IN (
                'context_switch', 'idle_period',
                'mention_received', 'notification_received'
            )) AS interruption_events,
            countIf(event_type = 'context_switch')
                AS context_switch_events
        FROM developer_activity
        GROUP BY developer_id
        ORDER BY developer_id
        """

        result = client.query(query)

        return [
            dict(zip(result.column_names, row))
            for row in result.result_rows
        ]

    finally:
        client.close()


def get_cognitive_load():
    client = get_clickhouse_client()

    try:
        query = """
        SELECT developer_id, event_type
        FROM developer_activity
        ORDER BY developer_id, timestamp
        """

        result = client.query(query)
        developer_events = {}

        for developer_id, event_type in result.result_rows:
            developer_events.setdefault(developer_id, []).append(event_type)

        development_types = {
            "coding_session", "commit", "pull_request_created",
            "pull_request_reviewed", "task_completed"
        }

        collaboration_types = {
            "issue_created", "issue_updated", "message_sent"
        }

        interruption_types = {
            "context_switch", "idle_period",
            "mention_received", "notification_received"
        }

        output = []

        for developer_id, events in developer_events.items():
            categories = []

            for event in events:
                if event in development_types:
                    categories.append("development")
                elif event in collaboration_types:
                    categories.append("collaboration")
                elif event in interruption_types:
                    categories.append("interruption")

            total = len(categories)

            if total == 0:
                continue

            development = categories.count("development")
            collaboration = categories.count("collaboration")
            interruption = categories.count("interruption")

            transitions = sum(
                categories[i] != categories[i - 1]
                for i in range(1, total)
            )

            interruption_percentage = interruption / total * 100
            collaboration_percentage = collaboration / total * 100

            context_switch_percentage = (
                transitions / (total - 1) * 100
                if total > 1 else 0
            )

            score = (
                interruption_percentage * 0.40
                + context_switch_percentage * 0.35
                + collaboration_percentage * 0.25
            )

            if score < 35:
                level = "Low"
            elif score < 65:
                level = "Moderate"
            else:
                level = "High"

            output.append({
                "developer_id": developer_id,
                "cognitive_load_score": round(score, 2),
                "cognitive_load_level": level
            })

        return output

    finally:
        client.close()
