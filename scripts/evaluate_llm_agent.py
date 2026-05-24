import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import duckdb
import pandas as pd
import yaml

from agent.ollama_agent import generate_sql_with_retry
from agent.query_runner import validate_sql


DB_PATH = "data/warehouse/ecommerce.duckdb"
EVAL_PATH = "evals/text_to_sql_eval.yml"


def run_sql(sql: str) -> pd.DataFrame:
    conn = duckdb.connect(DB_PATH)
    df = conn.execute(sql).fetchdf()
    conn.close()
    return normalize_dataframe(df)


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize dataframes for comparison:
    - ignore column alias differences
    - round float columns
    - sort rows by all columns
    - reset index
    """
    if df.empty:
        return df

    df = df.copy()

    for col in df.select_dtypes(include=["float"]).columns:
        df[col] = df[col].round(4)

    # Ignore column alias differences by renaming columns positionally.
    df.columns = [f"col_{i}" for i in range(len(df.columns))]

    df = df.sort_values(by=list(df.columns)).reset_index(drop=True)

    return df


def dataframes_match(df1: pd.DataFrame, df2: pd.DataFrame) -> bool:
    try:
        pd.testing.assert_frame_equal(df1, df2, check_dtype=False)
        return True
    except AssertionError:
        return False


def load_eval_cases():
    with open(EVAL_PATH, "r") as file:
        data = yaml.safe_load(file)

    return data["test_cases"]


def evaluate():
    test_cases = load_eval_cases()

    results = []

    for case in test_cases:
        case_id = case["id"]
        question = case["question"]
        expected_sql = case["expected_sql"]

        print(f"\nRunning eval: {case_id}")
        print(f"Question: {question}")

        started_at = time.time()

        generated_sql = None
        is_valid_sql = False
        execution_success = False
        result_match = False
        error_message = ""

        try:
            generated_sql, attempts = generate_sql_with_retry(question, max_retries=1)
            validate_sql(generated_sql)
            is_valid_sql = True

            expected_df = run_sql(expected_sql)
            generated_df = run_sql(generated_sql)

            execution_success = True
            result_match = dataframes_match(expected_df, generated_df)

        except Exception as e:
            error_message = str(e)

        latency_seconds = round(time.time() - started_at, 2)

        results.append({
    "case_id": case_id,
    "question": question,
    "valid_sql": is_valid_sql,
    "execution_success": execution_success,
    "result_match": result_match,
    "latency_seconds": latency_seconds,
    "num_attempts": len(attempts) if "attempts" in locals() else 0,
    "was_retried": len(attempts) > 1 if "attempts" in locals() else False,
    "generated_sql": generated_sql,
    "error": error_message
})

        print(f"Valid SQL: {is_valid_sql}")
        print(f"Execution success: {execution_success}")
        print(f"Result match: {result_match}")
        print(f"Latency: {latency_seconds}s")

        if not result_match:
            print("\nGenerated SQL:")
            print(generated_sql)

            if error_message:
                print("\nError:")
                print(error_message) 

    results_df = pd.DataFrame(results)

    total = len(results_df)
    valid_sql_rate = results_df["valid_sql"].mean()
    execution_success_rate = results_df["execution_success"].mean()
    result_accuracy = results_df["result_match"].mean()
    avg_latency = results_df["latency_seconds"].mean()
    

    print("\n" + "=" * 60)
    print("TEXT-TO-SQL EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Total test cases: {total}")
    print(f"SQL validity rate: {valid_sql_rate:.2%}")
    print(f"Execution success rate: {execution_success_rate:.2%}")
    print(f"Result accuracy: {result_accuracy:.2%}")
    print(f"Average latency: {avg_latency:.2f}s")

    output_path = "evals/eval_results.csv"
    results_df.to_csv(output_path, index=False)

    print(f"\nSaved detailed results to {output_path}")


if __name__ == "__main__":
    evaluate()