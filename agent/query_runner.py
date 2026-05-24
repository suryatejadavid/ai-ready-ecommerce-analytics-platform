import duckdb
import sqlglot
from sqlglot import exp

DB_PATH = "data/warehouse/ecommerce.duckdb"

ALLOWED_TABLES = {
    "main_analytics.fct_revenue_daily",
    "main_analytics.fct_product_funnel_daily",
    "main_analytics.fct_customer_feedback_daily",
    "main_analytics.dim_users",
    "main_analytics.dim_products",
    "main_analytics.fct_orders",
}

BLOCKED_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "TRUNCATE",
    "MERGE",
    "COPY",
    "EXPORT",
    "ATTACH",
    "DETACH",
]


def extract_table_name(table_expression) -> str:
    """
    Converts a SQLGlot table expression into schema.table format.
    Example: main_analytics.fct_revenue_daily
    """
    table_name = table_expression.name
    schema_name = table_expression.db

    if schema_name:
        return f"{schema_name}.{table_name}"

    return table_name


def validate_sql(sql: str) -> bool:
    """
    Validates generated SQL before execution.

    Rules:
    1. Only SELECT queries are allowed.
    2. Dangerous keywords are blocked.
    3. Query can only use approved analytics tables.
    """

    upper_sql = sql.upper()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in upper_sql:
            raise ValueError(f"Blocked unsafe SQL keyword: {keyword}")

    parsed = sqlglot.parse_one(sql, dialect="duckdb")

    if not isinstance(parsed, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    used_tables = {
        extract_table_name(table)
        for table in parsed.find_all(exp.Table)
    }

    disallowed_tables = used_tables - ALLOWED_TABLES

    if disallowed_tables:
        raise ValueError(f"Query uses disallowed tables: {disallowed_tables}")

    return True


def run_query(sql: str):
    validate_sql(sql)

    conn = duckdb.connect(DB_PATH)
    df = conn.execute(sql).fetchdf()
    conn.close()

    return df


if __name__ == "__main__":
    test_sql = """
    SELECT
        category,
        ROUND(SUM(total_revenue), 2) AS revenue
    FROM main_analytics.fct_revenue_daily
    GROUP BY category
    ORDER BY revenue DESC
    LIMIT 5
    """

    result = run_query(test_sql)
    print(result)