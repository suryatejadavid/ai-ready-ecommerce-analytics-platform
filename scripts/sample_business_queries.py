import duckdb

DB_PATH = "data/warehouse/ecommerce.duckdb"

conn = duckdb.connect(DB_PATH)

queries = {
    "Top categories by revenue": """
        SELECT
            category,
            ROUND(SUM(total_revenue), 2) AS revenue
        FROM main_analytics.fct_revenue_daily
        GROUP BY category
        ORDER BY revenue DESC
        LIMIT 5
    """,

    "Best campaigns by conversion rate": """
        SELECT
            campaign,
            ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate
        FROM main_analytics.fct_product_funnel_daily
        GROUP BY campaign
        ORDER BY avg_conversion_rate DESC
        LIMIT 5
    """,

    "Highest negative review categories": """
        SELECT
            category,
            ROUND(AVG(negative_review_rate), 4) AS avg_negative_review_rate,
            SUM(total_reviews) AS reviews
        FROM main_analytics.fct_customer_feedback_daily
        GROUP BY category
        ORDER BY avg_negative_review_rate DESC
        LIMIT 5
    """
}

for title, query in queries.items():
    print(f"\n--- {title} ---")
    print(conn.execute(query).fetchdf())

conn.close()