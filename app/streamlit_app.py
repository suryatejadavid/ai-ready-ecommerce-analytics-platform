import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import duckdb
import pandas as pd
import streamlit as st

from agent.template_agent import question_to_sql
from agent.query_runner import run_query
from agent.ollama_agent import generate_sql_with_retry

DB_PATH = "data/warehouse/ecommerce.duckdb"


st.set_page_config(
    page_title="AI-Ready E-commerce Analytics Platform",
    layout="wide"
)


@st.cache_data
def run_duckdb_query(query: str) -> pd.DataFrame:
    conn = duckdb.connect(DB_PATH)
    df = conn.execute(query).fetchdf()
    conn.close()
    return df


st.title("AI-Ready E-commerce Analytics Platform")

st.write(
    """
    This dashboard demonstrates a local ELT-based analytics platform using 
    structured CSV data, semi-structured JSONL clickstream events, and unstructured 
    customer review text. The data is transformed using dbt into governed analytics 
    marts and exposed through dashboards and a safe natural-language-to-SQL layer.
    """
)

st.divider()


# -----------------------------
# KPI SECTION
# -----------------------------

st.header("Business KPI Summary")

kpi_query = """
SELECT
    ROUND(SUM(total_revenue), 2) AS total_revenue,
    SUM(total_orders) AS total_orders,
    SUM(purchasing_users) AS purchasing_users,
    ROUND(AVG(avg_order_value), 2) AS avg_order_value
FROM main_analytics.fct_revenue_daily
"""

funnel_kpi_query = """
SELECT
    ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate,
    ROUND(AVG(cart_abandonment_rate), 4) AS avg_cart_abandonment_rate
FROM main_analytics.fct_product_funnel_daily
"""

feedback_kpi_query = """
SELECT
    SUM(total_reviews) AS total_reviews,
    ROUND(AVG(avg_rating), 2) AS avg_rating,
    ROUND(AVG(negative_review_rate), 4) AS avg_negative_review_rate
FROM main_analytics.fct_customer_feedback_daily
"""

kpi_df = run_duckdb_query(kpi_query)
funnel_kpi_df = run_duckdb_query(funnel_kpi_query)
feedback_kpi_df = run_duckdb_query(feedback_kpi_query)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"${kpi_df['total_revenue'][0]:,.2f}")
col2.metric("Total Orders", f"{int(kpi_df['total_orders'][0]):,}")
col3.metric("Avg Order Value", f"${kpi_df['avg_order_value'][0]:,.2f}")
col4.metric("Total Reviews", f"{int(feedback_kpi_df['total_reviews'][0]):,}")

col5, col6, col7 = st.columns(3)

col5.metric("Avg Conversion Rate", f"{funnel_kpi_df['avg_conversion_rate'][0] * 100:.2f}%")
col6.metric("Avg Cart Abandonment", f"{funnel_kpi_df['avg_cart_abandonment_rate'][0] * 100:.2f}%")
col7.metric("Avg Rating", f"{feedback_kpi_df['avg_rating'][0]:.2f}")


st.divider()


# -----------------------------
# REVENUE ANALYTICS
# -----------------------------

st.header("Revenue Analytics")

revenue_by_category_query = """
SELECT
    category,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM main_analytics.fct_revenue_daily
GROUP BY category
ORDER BY total_revenue DESC
"""

revenue_by_date_query = """
SELECT
    order_date,
    ROUND(SUM(total_revenue), 2) AS total_revenue
FROM main_analytics.fct_revenue_daily
GROUP BY order_date
ORDER BY order_date
"""

revenue_by_category_df = run_duckdb_query(revenue_by_category_query)
revenue_by_date_df = run_duckdb_query(revenue_by_date_query)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by Category")
    st.bar_chart(
        revenue_by_category_df,
        x="category",
        y="total_revenue"
    )

with col2:
    st.subheader("Revenue Trend")
    st.line_chart(
        revenue_by_date_df,
        x="order_date",
        y="total_revenue"
    )

st.dataframe(revenue_by_category_df, use_container_width=True)


st.divider()


# -----------------------------
# PRODUCT FUNNEL ANALYTICS
# -----------------------------

st.header("Product Funnel Analytics")

conversion_by_campaign_query = """
SELECT
    campaign,
    ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate,
    ROUND(AVG(cart_abandonment_rate), 4) AS avg_cart_abandonment_rate
FROM main_analytics.fct_product_funnel_daily
GROUP BY campaign
ORDER BY avg_conversion_rate DESC
"""

conversion_by_device_query = """
SELECT
    device,
    ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate,
    ROUND(AVG(cart_abandonment_rate), 4) AS avg_cart_abandonment_rate
FROM main_analytics.fct_product_funnel_daily
GROUP BY device
ORDER BY avg_conversion_rate DESC
"""

campaign_df = run_duckdb_query(conversion_by_campaign_query)
device_df = run_duckdb_query(conversion_by_device_query)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Conversion Rate by Campaign")
    chart_df = campaign_df[["campaign", "avg_conversion_rate"]]
    st.bar_chart(chart_df, x="campaign", y="avg_conversion_rate")

with col2:
    st.subheader("Cart Abandonment by Campaign")
    chart_df = campaign_df[["campaign", "avg_cart_abandonment_rate"]]
    st.bar_chart(chart_df, x="campaign", y="avg_cart_abandonment_rate")

st.subheader("Device Funnel Performance")
st.dataframe(device_df, use_container_width=True)


st.divider()


# -----------------------------
# CUSTOMER FEEDBACK ANALYTICS
# -----------------------------

st.header("Customer Feedback Analytics")

negative_reviews_query = """
SELECT
    category,
    ROUND(AVG(negative_review_rate), 4) AS avg_negative_review_rate,
    SUM(total_reviews) AS total_reviews,
    SUM(delivery_issue_count) AS delivery_issues,
    SUM(product_quality_issue_count) AS product_quality_issues,
    SUM(support_issue_count) AS support_issues
FROM main_analytics.fct_customer_feedback_daily
GROUP BY category
ORDER BY avg_negative_review_rate DESC
"""

feedback_df = run_duckdb_query(negative_reviews_query)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Negative Review Rate by Category")
    st.bar_chart(
        feedback_df,
        x="category",
        y="avg_negative_review_rate"
    )

with col2:
    st.subheader("Delivery Issues by Category")
    st.bar_chart(
        feedback_df,
        x="category",
        y="delivery_issues"
    )

st.subheader("Customer Feedback Summary")
st.dataframe(feedback_df, use_container_width=True)


st.divider()


# -----------------------------
# NATURAL LANGUAGE QUERY DEMO
# -----------------------------

st.header("Natural-Language Analytics Demo")

st.write(
    """
    This section uses the safe template-based NL-to-SQL layer. 
    In the next milestone, we will replace/extend this with a local LLM using Ollama.
    """
)
agent_mode = st.radio(
    "Choose query mode",
    ["Template Agent", "Local LLM Agent"],
    horizontal=True
)

example_questions = [
    "revenue by category",
    "revenue by country",
    "conversion by campaign",
    "cart abandonment by campaign",
    "negative reviews by category",
    "delivery issues by category"
]

question = st.selectbox(
    "Choose a business question",
    example_questions
)

custom_question = st.text_input(
    "Or type your own question",
    placeholder="Example: revenue by category"
)

final_question = custom_question if custom_question else question

attempts = []

if agent_mode == "Template Agent":
    generated_sql = question_to_sql(final_question)
else:
    generated_sql, attempts = generate_sql_with_retry(final_question, max_retries=1)

    st.subheader("Generated SQL")
    st.code(generated_sql, language="sql")
    if attempts:
        with st.expander("LLM SQL generation attempts"):
            for attempt in attempts:
                st.write(f"Attempt {attempt['attempt']} - Success: {attempt['success']}")
                st.code(attempt["sql"], language="sql")

            if attempt["error"]:
                st.error(attempt["error"])

    try:
        result_df = run_query(generated_sql)

        st.subheader("Result")
        st.dataframe(result_df, use_container_width=True)

    except Exception as e:
        st.error(f"Query failed validation or execution: {e}")


st.divider()

st.header("Architecture Summary")

st.code(
    """
Structured CSV data: users, products, orders
Semi-structured JSONL data: clickstream events with nested metadata
Unstructured JSONL data: customer reviews

Raw/Bronze layer: DuckDB raw schema
Silver layer: dbt staging models
Gold layer: dbt analytics marts
Quality layer: dbt generic and singular tests
Semantic layer: YAML metadata for LLM/table understanding
Serving layer: Streamlit dashboard + safe NL-to-SQL query runner
    """,
    language="text"
)