from datetime import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJECT = "/Users/reethukarnati/Documents/bank-early-warning"
PY = f"{PROJECT}/.venv/bin/python"     # your project's Python (pandas, duckdb)
DBT = f"{PROJECT}/.venv/bin/dbt"       # your project's dbt

with DAG(
    dag_id="bank_early_warning_pipeline",
    description="FDIC data -> DuckDB -> dbt risk score",
    start_date=datetime(2026, 1, 1),
    schedule="0 6 15 2,5,8,11 *",   # 6 AM on the 15th of Feb, May, Aug, Nov
    catchup=False,
    default_args={"retries": 1},
    tags=["bank-early-warning"],
) as dag:

    ingest_financials = BashOperator(
        task_id="ingest_financials",
        bash_command=f"{PY} ingest_fdic.py 2020 2023",
        cwd=PROJECT,
    )

    ingest_mergers = BashOperator(
        task_id="ingest_mergers",
        bash_command=f"{PY} step16_all_mergers.py 2020-01-01 2022-12-31",
        cwd=PROJECT,
    )



    ingest_institutions = BashOperator(
        task_id="ingest_institutions",
        bash_command=f"{PY} ingest_institutions.py",
        cwd=PROJECT,
    )
    load_raw = BashOperator(
        task_id="load_raw",
        bash_command=f"{PY} load_raw.py",
        cwd=PROJECT,
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{DBT} build",
        cwd=f"{PROJECT}/bank_dbt",
    )

    export_dashboard = BashOperator(
        task_id="export_dashboard",
        bash_command=f"{PY} export_dashboard_data.py",
        cwd=PROJECT,
    )

    ingest_financials >> ingest_institutions
    [ingest_institutions, ingest_mergers] >> load_raw >> dbt_build >> export_dashboard