"""Optional Airflow 2.10 DAG. Worker needs a project checkout and a dedicated venv."""
from datetime import datetime, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG("rx_warehouse", start_date=datetime(2025,1,1,tzinfo=timezone.utc),
         schedule=None, catchup=False, max_active_runs=1) as dag:
    tasks = [
        BashOperator(
            task_id=name,
            bash_command='cd "$RX_LAB" && source .venv/bin/activate && '
                         f'python -m scripts.release --root artifacts/airflow --batch {number}',
            retries=0,
        )
        for number, name in enumerate(["baseline","corrections","historical_backfill"], 1)
    ]
    tasks[0] >> tasks[1] >> tasks[2]
