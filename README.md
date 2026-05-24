# AI-Ready E-commerce Analytics Platform with Local LLM NL-to-SQL Agent

## Overview

This project is a local, end-to-end **AI-ready data engineering platform** that simulates how modern data teams build governed analytics products for both business users and AI agents.

The platform ingests **structured CSV data**, **semi-structured JSONL clickstream events**, and **unstructured customer review text**, loads them into a local DuckDB warehouse, transforms them with dbt into staging and analytics marts, validates data quality with dbt tests, and exposes trusted metrics through a Streamlit dashboard and a local LLM-powered natural-language-to-SQL agent.

Unlike a basic ETL project, this project focuses on modern data engineering concepts:

- ELT architecture
- Lakehouse-style raw/staging/mart layers
- Multi-source ingestion
- Semi-structured and unstructured data processing
- dbt data modeling and testing
- Semantic metadata layer
- Local LLM-powered NL-to-SQL
- SQL validation and table-level guardrails
- Execution-feedback retry loop
- Text-to-SQL evaluation framework

---

## Results at a Glance

- Built a local ELT-based analytics platform over structured, semi-structured, and unstructured ecommerce data.
- Modeled raw, staging, and analytics layers using DuckDB and dbt.
- Created revenue, funnel, and customer-feedback marts for business analytics.
- Added dbt data quality tests for uniqueness, nulls, accepted values, referential integrity, and metric validity.
- Built a local LLM-powered NL-to-SQL agent using Ollama and Llama 3.2.
- Added SQLGlot guardrails to block unsafe SQL and hallucinated tables.
- Implemented an execution-feedback retry loop for failed SQL.
- Evaluated Text-to-SQL quality across reference business questions:
  - SQL validity: 100%
  - Execution success: 100%
  - Result accuracy: 87.5%
  - Average latency: ~2.4 seconds

---

## Why This Project Matters

Modern data engineering is no longer just about moving data from source to warehouse. Data engineers are increasingly responsible for building **trusted, AI-ready data products** that can support dashboards, self-service analytics, machine learning, and LLM agents.

This project demonstrates how to build a governed analytics layer where:

1. Raw data is preserved in a bronze/raw layer.
2. Cleaned and standardized data is modeled in a silver/staging layer.
3. Business-ready metrics are served from a gold/analytics layer.
4. A semantic layer helps an LLM understand business concepts, tables, metrics, and dimensions.
5. SQL guardrails prevent unsafe or hallucinated LLM-generated queries.
6. An evaluation harness measures how accurately the LLM answers business questions.

---

## Architecture

```mermaid
flowchart TD
    A[Structured CSV Data<br/>Users, Products, Orders] --> D[DuckDB Raw Layer]
    B[Semi-structured JSONL Events<br/>Clickstream Metadata] --> D
    C[Unstructured JSONL Reviews<br/>Customer Feedback Text] --> D

    D --> E[dbt Staging Layer<br/>Clean + Standardize]
    E --> F[dbt Analytics Marts<br/>Revenue, Funnel, Feedback]

    F --> G[dbt Data Quality Tests]
    F --> H[Semantic Layer YAML]

    H --> I[Local LLM NL-to-SQL Agent<br/>Ollama + Llama 3.2]
    I --> J[SQLGlot Guardrails<br/>SELECT-only + Table Allowlist]
    J --> K[DuckDB Query Execution]
    K --> L[Streamlit Dashboard]

    I --> M[Execution Feedback Retry Loop]
    I --> N[Text-to-SQL Evaluation Harness]
```

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data Generation | Python, Faker, pandas |
| Storage/Warehouse | DuckDB |
| Transformation | dbt Core, dbt-duckdb |
| Data Quality | dbt generic tests, dbt singular tests |
| Semantic Layer | YAML metadata |
| LLM Runtime | Ollama, Llama 3.2 |
| SQL Guardrails | SQLGlot |
| Dashboard | Streamlit |
| Evaluation | Custom Text-to-SQL evaluation harness |
| Orchestration Convenience | Makefile |

---

## Data Sources

The project simulates a realistic multi-source ecommerce environment.

### Structured Data

| File | Description |
|---|---|
| `users.csv` | User profile and acquisition data |
| `products.csv` | Product catalog data |
| `orders.csv` | Order transaction data |

### Semi-structured Data

| File | Description |
|---|---|
| `events.jsonl` | Clickstream events with nested metadata such as device, campaign, experiment ID, and session ID |

### Unstructured Data

| File | Description |
|---|---|
| `customer_reviews.jsonl` | Customer review text used to derive sentiment and issue flags |

---

## Data Model

### Raw / Bronze Layer

Raw source data is loaded into DuckDB with minimal transformation.

- `raw.users`
- `raw.products`
- `raw.orders`
- `raw.events`
- `raw.customer_reviews`

### Staging / Silver Layer

The staging layer standardizes column names, casts data types, flattens JSON metadata, and derives basic text features.

- `stg_users`
- `stg_products`
- `stg_orders`
- `stg_events`
- `stg_customer_reviews`

### Analytics / Gold Layer

The analytics layer contains business-ready marts for dashboarding and LLM querying.

| Model | Grain | Purpose |
|---|---|---|
| `dim_users` | One row per user | User dimension |
| `dim_products` | One row per product | Product dimension |
| `fct_orders` | One row per order | Enriched order fact table |
| `fct_revenue_daily` | One row per date/category/country/channel | Revenue and order metrics |
| `fct_product_funnel_daily` | One row per date/category/campaign/device/experiment | Product funnel metrics |
| `fct_customer_feedback_daily` | One row per date/category/brand/sentiment | Review, rating, and issue metrics |

---

## Key Metrics Created

### Revenue Metrics

- Total revenue
- Total orders
- Purchasing users
- Average order value
- Revenue per purchasing user
- Revenue by category
- Revenue by country
- Revenue by acquisition channel

### Product Funnel Metrics

- Product views
- Add-to-carts
- Checkout starts
- Purchases
- View-to-cart rate
- Conversion rate
- Cart abandonment rate
- Campaign performance
- Device performance
- Experiment performance

### Customer Feedback Metrics

- Total reviews
- Average rating
- Positive reviews
- Neutral reviews
- Negative reviews
- Negative review rate
- Delivery issue count
- Product quality issue count
- Support issue count

---

## Local LLM NL-to-SQL Agent

The project includes a local natural-language-to-SQL agent powered by **Ollama + Llama 3.2**.

Business users can ask questions such as:

- Which product categories made the most money?
- Show revenue by country.
- Show sales trends over time.
- Which campaigns have the best conversion rate?
- Which devices have the highest cart abandonment?
- Where are customers complaining the most?
- Which brands have the most product quality issues?

The LLM does not directly access raw data. Instead, it receives curated semantic metadata describing available analytics marts, business use cases, columns, dimensions, and metrics.

---

## SQL Guardrails

LLM-generated SQL is not trusted blindly.

The query runner validates every generated query before execution.

Guardrails include:

- Only `SELECT` queries are allowed.
- Destructive commands such as `DROP`, `DELETE`, `UPDATE`, `ALTER`, and `TRUNCATE` are blocked.
- Only approved analytics tables can be queried.
- Raw and staging tables are blocked from LLM access.
- Hallucinated table names are rejected.
- SQL is parsed and validated using SQLGlot before execution.

Example:

If the LLM hallucinates a table like:

```sql
SELECT *
FROM main_analytics.fct_revenue_summary;
```

the validator blocks it because the table is not in the allowlist.

---

## Execution Feedback Retry Loop

The agent includes a retry loop for failed SQL.

Flow:

```text
User question
    ↓
LLM generates SQL
    ↓
SQL validation / DuckDB execution
    ↓
If query fails, send failed SQL + error message back to LLM
    ↓
LLM generates corrected SQL
    ↓
Corrected SQL is validated again
    ↓
Safe query is executed
```

This helps fix common SQL issues such as:

- Missing aggregation with `GROUP BY`
- Wrong date column usage
- Invalid column names
- Hallucinated tables
- SQL syntax issues

---

## Text-to-SQL Evaluation

The project includes a custom Text-to-SQL evaluation harness with reference SQL test cases.

Evaluation metrics:

| Metric | Description |
|---|---|
| SQL validity rate | Percentage of generated queries that pass SQL validation |
| Execution success rate | Percentage of generated queries that execute successfully |
| Result accuracy | Percentage of generated query results that match reference SQL outputs |
| Average latency | Average time taken per LLM query |

Latest evaluation result:

| Metric | Result |
|---|---|
| SQL validity rate | 100% |
| Execution success rate | 100% |
| Result accuracy | 87.5% |
| Average latency | ~2.4 seconds |

Note: LLM evaluation results may vary slightly depending on local hardware, model version, generated synthetic data, and prompt updates.

This evaluation loop helps identify failure patterns and improve the agent through better prompts, semantic metadata, examples, and retry logic.

---

## Dashboard

The Streamlit dashboard includes:

- Business KPI summary
- Revenue analytics
- Revenue trend
- Product funnel analytics
- Conversion rate by campaign
- Cart abandonment by campaign
- Customer feedback analytics
- Negative review trends
- Natural-language analytics demo
- Template Agent and Local LLM Agent modes

Recommended screenshots to add:

## Screenshots

### Dashboard KPI Summary

![Dashboard KPI Summary](assets/dashboard_kpi_summary.png)

### Revenue Analytics

![Revenue Analytics](assets/revenue_analytics.png)

### NL-to-SQL Demo

![NL-to-SQL Demo](assets/nl_to_sql_demo.png)


```text
assets/dashboard_kpi_summary.png
assets/revenue_analytics.png
assets/nl_to_sql_demo.png
assets/evaluation_results.png
```

---

## Project Structure

```text
ai_ready_ecommerce_platform/
├── agent/
│   ├── __init__.py
│   ├── ollama_agent.py
│   ├── query_runner.py
│   ├── semantic_layer.yml
│   └── template_agent.py
│
├── app/
│   ├── __init__.py
│   └── streamlit_app.py
│
├── data/
│   ├── raw/
│   └── warehouse/
│
├── evals/
│   ├── text_to_sql_eval.yml
│   └── eval_results.csv
│
├── models/
│   ├── staging/
│   └── marts/
│
├── scripts/
│   ├── generate_raw_data.py
│   ├── load_raw_to_duckdb.py
│   ├── evaluate_llm_agent.py
│   └── data_quality_summary.py
│
├── tests/
├── dbt_project.yml
├── requirements.txt
├── Makefile
└── README.md
```

---

## Prerequisites

- Python 3.9+
- dbt Core / dbt-duckdb
- Ollama installed locally
- Llama 3.2 model pulled through Ollama
- Make installed for convenience commands

---

## How to Run

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Raw Data

```bash
python scripts/generate_raw_data.py
```

### 4. Load Raw Data into DuckDB

```bash
python scripts/load_raw_to_duckdb.py
```

### 5. Run dbt Models

```bash
dbt run
```

### 6. Run dbt Tests

```bash
dbt test
```

### 7. Start Dashboard

```bash
streamlit run app/streamlit_app.py
```

---

## Makefile Commands

For convenience, the project includes a Makefile.

```bash
make pipeline
```

Runs:

```text
Generate raw data → Load DuckDB → dbt run → dbt test
```

Other commands:

```bash
make dashboard
make ask-template
make ask-llm
make eval
make quality-summary
```

---

## Local LLM Setup

Install Ollama, then pull Llama 3.2:

```bash
ollama pull llama3.2:3b
```

Run the local LLM agent:

```bash
make ask-llm
```

Example question:

```text
Which product categories made the most money?
```

---

## Run Evaluation

```bash
make eval
```

Example output:

```text
TEXT-TO-SQL EVALUATION SUMMARY
============================================================
Total test cases: 8
SQL validity rate: 100.00%
Execution success rate: 100.00%
Result accuracy: 87.50%
Average latency: 2.43s
```

---

## Data Quality Checks

The project includes dbt tests for:

- Not-null constraints
- Primary key uniqueness
- Accepted categorical values
- Referential integrity
- Non-negative revenue
- Valid conversion rates
- Valid cart abandonment rates
- Valid ratings
- Valid negative review rates

Run:

```bash
dbt test
```

Run data quality summary:

```bash
make quality-summary
```

---

## What This Project Demonstrates

This project demonstrates hands-on experience with:

- Building ELT pipelines
- Designing raw, staging, and analytics layers
- Modeling fact and dimension tables
- Processing structured, semi-structured, and unstructured data
- Building dbt transformations and tests
- Creating governed analytics marts
- Designing semantic metadata for LLM agents
- Building local LLM-powered NL-to-SQL workflows
- Adding SQL validation and guardrails
- Handling LLM hallucinations
- Adding execution-feedback retry logic
- Evaluating Text-to-SQL quality with reference queries
- Building a business-facing analytics dashboard

---

## Future Improvements

Potential production upgrades:

- Add Docker support
- Add GitHub Actions CI/CD
- Add model comparison: Llama vs Qwen Coder vs SQLCoder
- Export gold marts to Parquet for a stronger lakehouse pattern
- Add OpenLineage or DataHub for lineage
- Add Great Expectations or Soda for additional data observability
- Add FastAPI endpoint for NL-to-SQL serving
- Add authentication and role-based access control
- Deploy dashboard to Streamlit Community Cloud

---

## Short Project Summary

This project shows how a modern data engineering platform can serve both traditional BI use cases and AI-powered analytics by combining governed dbt marts, semantic metadata, local LLM-based SQL generation, SQL guardrails, evaluation, and dashboarding.
