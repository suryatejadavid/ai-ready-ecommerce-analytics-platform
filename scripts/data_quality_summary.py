import duckdb

DB_PATH = "data/warehouse/ecommerce.duckdb"

conn = duckdb.connect(DB_PATH)

checks = {
    "Total users": "SELECT COUNT(*) FROM main_staging.stg_users",
    "Total products": "SELECT COUNT(*) FROM main_staging.stg_products",
    "Total orders": "SELECT COUNT(*) FROM main_analytics.fct_orders",
    "Total events": "SELECT COUNT(*) FROM main_staging.stg_events",
    "Total reviews": "SELECT COUNT(*) FROM main_staging.stg_customer_reviews",

    "Duplicate users": """
        SELECT COUNT(*)
        FROM (
            SELECT user_id
            FROM main_staging.stg_users
            GROUP BY user_id
            HAVING COUNT(*) > 1
        )
    """,

    "Duplicate products": """
        SELECT COUNT(*)
        FROM (
            SELECT product_id
            FROM main_staging.stg_products
            GROUP BY product_id
            HAVING COUNT(*) > 1
        )
    """,

    "Negative order amounts": """
        SELECT COUNT(*)
        FROM main_analytics.fct_orders
        WHERE order_amount < 0
    """,

    "Invalid conversion rates": """
        SELECT COUNT(*)
        FROM main_analytics.fct_product_funnel_daily
        WHERE conversion_rate < 0 OR conversion_rate > 1
    """,

    "Invalid negative review rates": """
        SELECT COUNT(*)
        FROM main_analytics.fct_customer_feedback_daily
        WHERE negative_review_rate < 0 OR negative_review_rate > 1
    """
}

print("\nDATA QUALITY SUMMARY")
print("-" * 50)

for check_name, query in checks.items():
    result = conn.execute(query).fetchone()[0]
    print(f"{check_name}: {result}")

conn.close()