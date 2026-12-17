
# CogniStream System Architecture

## 1. Data Sources
- GitHub activity
- Slack event metadata
- Jira activity
- IDE activity events

## 2. Data Ingestion
Python extraction scripts collect developer activity events.

## 3. Orchestration
Apache Airflow schedules and manages data extraction workflows.

## 4. Storage
ClickHouse stores timestamped developer activity events.

## 5. Processing
Python and Polars clean, transform and analyse activity data.

## 6. Backend
FastAPI provides analytics through API endpoints.

## 7. Frontend
React and Tremor.js provide interactive dashboards.

## 8. Analytics
- Uninterrupted flow sessions
- Context switching frequency
- Interruption patterns
- Focus-time indicators
- Cognitive-load proxy indicators
