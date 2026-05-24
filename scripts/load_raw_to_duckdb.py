import duckdb
from pathlib import Path

DB_PATH = "data/warehouse/ecommerce.duckdb"

Path("data/warehouse").mkdir(parents=True, exist_ok=True)

conn = duckdb.connect(DB_PATH)

conn.execute("CREATE SCHEMA IF NOT EXISTS raw")

# Structured CSV tables
conn.execute("""
CREATE OR REPLACE TABLE raw.users AS
SELECT *
FROM read_csv_auto('data/raw/users.csv')
""")

conn.execute("""
CREATE OR REPLACE TABLE raw.products AS
SELECT *
FROM read_csv_auto('data/raw/products.csv')
""")

conn.execute("""
CREATE OR REPLACE TABLE raw.orders AS
SELECT *
FROM read_csv_auto('data/raw/orders.csv')
""")

# Semi-structured JSONL clickstream events
conn.execute("""
CREATE OR REPLACE TABLE raw.events AS
SELECT
    event_id,
    user_id,
    product_id,
    event_type,
    CAST(event_time AS TIMESTAMP) AS event_time,
    metadata.device::VARCHAR AS device,
    metadata.campaign::VARCHAR AS campaign,
    metadata.experiment_id::VARCHAR AS experiment_id,
    metadata.session_id::VARCHAR AS session_id
FROM read_json_auto('data/raw/events.jsonl')
""")

# Unstructured customer review text
conn.execute("""
CREATE OR REPLACE TABLE raw.customer_reviews AS
SELECT
    review_id,
    user_id,
    product_id,
    CAST(review_time AS TIMESTAMP) AS review_time,
    rating,
    review_text
FROM read_json_auto('data/raw/customer_reviews.jsonl')
""")

tables = [
    "raw.users",
    "raw.products",
    "raw.orders",
    "raw.events",
    "raw.customer_reviews"
]

print("\nLoaded tables:")

for table in tables:
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {count} rows")

conn.close()

print("\nRaw load completed.")