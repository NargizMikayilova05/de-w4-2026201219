import os, sys
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT = os.environ.get("W4_PROJECT", r"C:\Users\Jalal\Documents\de-w4-2026201219")
sys.path.insert(0, os.path.join(PROJECT, "src"))
os.chdir(PROJECT)

import extract, transform, load


def t_extract(ds, **_):
    extract.extract_day(ds)


def t_transform(ds, **_):
    silver = transform.build_silver(ds)
    transform.build_gold(silver, ds)


def t_load(ds, **_):
    load.load(ds)


with DAG(
    dag_id="week4_2026201219",
    start_date=datetime(2026, 11, 1),
    end_date=datetime(2026, 11, 7),
    schedule="@daily",
    catchup=True,
    default_args={"retries": 3, "retry_delay": timedelta(seconds=10)},
) as dag:
    e = PythonOperator(task_id="extract", python_callable=t_extract)
    t = PythonOperator(task_id="transform", python_callable=t_transform)
    l = PythonOperator(task_id="load", python_callable=t_load)
    e >> t >> l