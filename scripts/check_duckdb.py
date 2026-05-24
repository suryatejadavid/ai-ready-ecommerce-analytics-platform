import duckdb

DB_PATH = "data/warehouse/ecommerce.duckdb"

conn = duckdb.connect(DB_PATH)

queries = {
    "users": "SELECT * FROM raw.users LIMIT 5",
    "products": "SELECT * FROM raw.products LIMIT 5",
    "orders": "SELECT * FROM raw.orders LIMIT 5",
    "events": "SELECT * FROM raw.events LIMIT 5",
    "customer_reviews": "SELECT * FROM raw.customer_reviews LIMIT 5",
}

for name, query in queries.items():
    print(f"\n--- {name.upper()} ---")
    print(conn.execute(query).fetchdf())

conn.close()