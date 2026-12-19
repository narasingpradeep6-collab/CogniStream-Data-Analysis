
import os
import clickhouse_connect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create ClickHouse connection
client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST"),
    port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
    username=os.getenv("CLICKHOUSE_USER"),
    password=os.getenv("CLICKHOUSE_PASSWORD"),
    database=os.getenv("CLICKHOUSE_DATABASE")
)

# Test connection
result = client.query("SELECT version()")

print("Connected to ClickHouse successfully!")
print("ClickHouse version:", result.result_rows[0][0])

client.close()
