generate:
	python scripts/generate_raw_data.py

load:
	python scripts/load_raw_to_duckdb.py

dbt-run:
	dbt run

dbt-test:
	dbt test

pipeline:
	python scripts/generate_raw_data.py
	python scripts/load_raw_to_duckdb.py
	dbt run
	dbt test

check-raw:
	python scripts/check_duckdb.py

check-staging:
	python scripts/check_staging.py

check-marts:
	python scripts/check_marts.py

quality-summary:
	python scripts/data_quality_summary.py

ask-template:
	python -m agent.template_agent

ask-llm:
	python -m agent.ollama_agent

eval:
	python scripts/evaluate_llm_agent.py

dashboard:
	streamlit run app/streamlit_app.py