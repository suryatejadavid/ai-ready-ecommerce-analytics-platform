import re
import requests
import yaml

from agent.query_runner import run_query

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b"


def load_semantic_layer() -> dict:
    with open("agent/semantic_layer.yml", "r") as file:
        return yaml.safe_load(file)


def build_schema_context() -> str:
    semantic_layer = load_semantic_layer()

    context_lines = []

    for table_name, table_info in semantic_layer["tables"].items():
        context_lines.append(f"Table: {table_name}")
        context_lines.append(f"Description: {table_info.get('description', '')}")
        context_lines.append(f"Grain: {table_info.get('grain', '')}")

        context_lines.append("Use for:")
        for use_case in table_info.get("use_for", []):
            context_lines.append(f"- {use_case}")

        context_lines.append("Columns:")
        for column_name, column_description in table_info.get("columns", {}).items():
            context_lines.append(f"- {column_name}: {column_description}")

        context_lines.append("")

    return "\n".join(context_lines)


def clean_sql_response(response_text: str) -> str:
    """
    LLMs sometimes return Markdown like:
    ```sql
    SELECT ...
    ```
    This function extracts only the SQL.
    """
    text = response_text.strip()

    fenced_match = re.search(
        r"```(?:sql)?\s*(.*?)```",
        text,
        re.DOTALL | re.IGNORECASE
    )

    if fenced_match:
        text = fenced_match.group(1).strip()

    select_match = re.search(r"\bSELECT\b", text, re.IGNORECASE)

    if select_match:
        text = text[select_match.start():].strip()

    return text.rstrip(";") + ";"


def generate_sql_with_ollama(question: str) -> str:
    schema_context = build_schema_context()

    prompt = f"""
You are a senior analytics engineer helping non-technical business users query an ecommerce analytics platform.

Your task:
Generate ONE safe DuckDB SQL query to answer the user's business question.

CRITICAL RULES:
- Return SQL only.
- Do not explain.
- Use only SELECT queries.
- Use only these exact table names:
  1. main_analytics.fct_revenue_daily
  2. main_analytics.fct_product_funnel_daily
  3. main_analytics.fct_customer_feedback_daily
- Do not invent tables.
- Do not join to tables that are not listed above.
- Do not use dimension, summary, mapping, category, or lookup tables unless they are explicitly listed above.
- Always use fully qualified table names exactly as written.
- Use only the columns listed in the semantic layer.
- Prefer a single table query whenever possible.
- For sales, money, revenue, orders, average order value, or top categories, use main_analytics.fct_revenue_daily.
- For conversion, funnel, clicks, product views, cart abandonment, campaign performance, device performance, or experiment performance, use main_analytics.fct_product_funnel_daily.
- For reviews, ratings, complaints, customer feedback, sentiment, delivery issues, product quality issues, or support issues, use main_analytics.fct_customer_feedback_daily.
- If the user asks for best, top, highest, or most, sort descending and use LIMIT 10.
- If the user asks for trends, group by the relevant date column.
- If the question cannot be answered from the semantic layer, return:
  SELECT 'Question cannot be answered from available semantic layer' AS message;

Examples:

Question: Which product categories made the most money?
SQL:
SELECT
    category,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM main_analytics.fct_revenue_daily
GROUP BY category
ORDER BY total_revenue DESC
LIMIT 10;

Question: Which campaigns have the best conversion rate?
SQL:
SELECT
    campaign,
    ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate
FROM main_analytics.fct_product_funnel_daily
GROUP BY campaign
ORDER BY avg_conversion_rate DESC
LIMIT 10;

Question: Where are customers complaining the most?
SQL:
SELECT
    category,
    ROUND(AVG(negative_review_rate), 4) AS avg_negative_review_rate,
    SUM(total_reviews) AS total_reviews
FROM main_analytics.fct_customer_feedback_daily
GROUP BY category
ORDER BY avg_negative_review_rate DESC
LIMIT 10;

Aggregation rules:
- If the user asks "by category", "by country", "by campaign", "by device", or "by brand", GROUP BY that dimension.
- When grouping by a dimension, aggregate metrics using SUM or AVG.
- For total_revenue, total_orders, total_reviews, delivery_issue_count, product_quality_issue_count, and support_issue_count, use SUM().
- For conversion_rate, cart_abandonment_rate, avg_order_value, avg_rating, and negative_review_rate, use AVG().
- Do not select a metric directly with GROUP BY unless it is inside SUM(), AVG(), COUNT(), MIN(), or MAX().
- For revenue/sales trends, use order_date from main_analytics.fct_revenue_daily.
- For funnel trends, use event_date from main_analytics.fct_product_funnel_daily.
- For feedback/review trends, use review_date from main_analytics.fct_customer_feedback_daily.
- Do not multiply rates by 100 unless the user explicitly asks for percentage format.

Question: Show revenue by country.
SQL:
SELECT
    country,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM main_analytics.fct_revenue_daily
GROUP BY country
ORDER BY total_revenue DESC
LIMIT 10;

Question: Show sales trends over time.
SQL:
SELECT
    order_date,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM main_analytics.fct_revenue_daily
GROUP BY order_date
ORDER BY order_date;

Question: Which devices have the highest cart abandonment?
SQL:
SELECT
    device,
    ROUND(AVG(cart_abandonment_rate), 4) AS avg_cart_abandonment_rate
FROM main_analytics.fct_product_funnel_daily
GROUP BY device
ORDER BY avg_cart_abandonment_rate DESC
LIMIT 10;

Semantic layer:
{schema_context}

User question:
{question}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
        },
        timeout=120,
    )

    response.raise_for_status()

    raw_response = response.json()["response"]
    return clean_sql_response(raw_response)

def fix_sql_with_ollama(question: str, failed_sql: str, error_message: str) -> str:
    schema_context = build_schema_context()

    prompt = f"""
You are a senior analytics engineer fixing a failed DuckDB SQL query.

The original user question was:
{question}

The previous SQL failed:
{failed_sql}

The error message was:
{error_message}

Your task:
Return ONE corrected DuckDB SQL query.

CRITICAL RULES:
- Return SQL only.
- Do not explain.
- Use only SELECT queries.
- Use only these exact table names:
  1. main_analytics.fct_revenue_daily
  2. main_analytics.fct_product_funnel_daily
  3. main_analytics.fct_customer_feedback_daily
- Do not invent tables.
- Do not use raw or staging tables.
- Always use fully qualified table names exactly as written.
- Use only columns listed in the semantic layer.
- If grouping by a dimension, aggregate metrics with SUM or AVG.
- For total_revenue, total_orders, total_reviews, delivery_issue_count, product_quality_issue_count, and support_issue_count, use SUM().
- For conversion_rate, cart_abandonment_rate, avg_order_value, avg_rating, and negative_review_rate, use AVG().
- For revenue/sales trends, use order_date.
- For funnel trends, use event_date.
- For feedback/review trends, use review_date.
- Do not use INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, MERGE, COPY, EXPORT, ATTACH, or DETACH.

Semantic layer:
{schema_context}

Return the corrected SQL only.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
        },
        timeout=120,
    )

    response.raise_for_status()

    raw_response = response.json()["response"]
    return clean_sql_response(raw_response)

def generate_sql_with_retry(question: str, max_retries: int = 1):
    """
    Generate SQL using Ollama.
    If validation or execution fails, send the failed SQL and error back to the LLM
    and ask it to correct the query.

    Returns:
        final_sql: corrected SQL string
        attempts: list of attempt metadata
    """
    attempts = []

    sql = generate_sql_with_ollama(question)

    for attempt_number in range(max_retries + 1):
        try:
            # This validates and executes the query.
            run_query(sql)

            attempts.append({
                "attempt": attempt_number + 1,
                "sql": sql,
                "success": True,
                "error": None
            })

            return sql, attempts

        except Exception as error:
            error_message = str(error)

            attempts.append({
                "attempt": attempt_number + 1,
                "sql": sql,
                "success": False,
                "error": error_message
            })

            if attempt_number == max_retries:
                raise ValueError(
                    f"SQL failed after {max_retries + 1} attempts.\n"
                    f"Last SQL:\n{sql}\n\n"
                    f"Last error:\n{error_message}"
                )

            sql = fix_sql_with_ollama(
                question=question,
                failed_sql=sql,
                error_message=error_message
            )

if __name__ == "__main__":
    question = input("Ask a business question: ")

    sql, attempts = generate_sql_with_retry(question, max_retries=1)

    print("\nAttempts:")
    for attempt in attempts:
        print(f"\nAttempt {attempt['attempt']}")
        print(f"Success: {attempt['success']}")
        print("SQL:")
        print(attempt["sql"])

        if attempt["error"]:
            print("Error:")
            print(attempt["error"])

    print("\nFinal SQL:")
    print(sql)

    print("\nResult:")
    result = run_query(sql)
    print(result)

