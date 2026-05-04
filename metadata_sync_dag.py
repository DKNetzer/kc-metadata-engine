from airflow import DAG
# CHANGED: New Airflow 3 import path for BashOperator
from airflow.providers.standard.operators.bash import BashOperator
from datetime import datetime, timedelta

# Default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# The absolute path to your git repo
BASE_PATH = "/Users/dkn/Documents/GIT/Knowledge Catalog POC/kc-metadata-engine"

with DAG(
    'kc_metadata_sync_orchestrator',
    default_args=default_args,
    description='Syncs Git-based glossary to Dataplex Catalog across environments',
    schedule=None, # CHANGED: "schedule_interval" is now just "schedule"
    catchup=False,
    tags=['knowledge-catalog', 'governance'],
) as dag:

    # Task 1: Sync Dev Environment
    sync_dev = BashOperator(
        task_id='sync_dev_metadata',
        bash_command=f'python3 "{BASE_PATH}/sync_metadata.py" --env dev',
    )

    # Task 2: Sync Test Environment
    sync_test = BashOperator(
        task_id='sync_test_metadata',
        bash_command=f'python3 "{BASE_PATH}/sync_metadata.py" --env test',
    )

    # Task 3: Sync Prod Environment
    sync_prod = BashOperator(
        task_id='sync_prod_metadata',
        bash_command=f'python3 "{BASE_PATH}/sync_metadata.py" --env prod',
    )

    # Define the workflow: Dev -> Test -> Prod
    sync_dev >> sync_test >> sync_prod