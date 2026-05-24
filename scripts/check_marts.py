import duckdb

DB_PATH = "data/warehouse/ecommerce.duckdb"

conn = duckdb.connect(DB_PATH)

tables = [
    "main_analytics.dim_users",
    "main_analytics.dim_products",
    "main_analytics.fct_orders",
    "main_analytics.fct_revenue_daily",
    "main_analytics.fct_product_funnel_daily",
    "main_analytics.fct_customer_feedback_daily"
]

for table in tables:
    print(f"\n--- {table} ---")
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"Row count: {count}")
    print(conn.execute(f"SELECT * FROM {table} LIMIT 5").fetchdf())

conn.close()