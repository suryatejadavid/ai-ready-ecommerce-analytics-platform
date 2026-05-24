import duckdb

DB_PATH = "data/warehouse/ecommerce.duckdb"

conn = duckdb.connect(DB_PATH)

tables = [
    "main_staging.stg_users",
    "main_staging.stg_products",
    "main_staging.stg_orders",
    "main_staging.stg_events",
    "main_staging.stg_customer_reviews"
]

for table in tables:
    print(f"\n--- {table} ---")
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"Row count: {count}")
    print(conn.execute(f"SELECT * FROM {table} LIMIT 3").fetchdf())

conn.close()