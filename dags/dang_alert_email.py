from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

from scripts import sendemail   

with DAG(
    dag_id="send_email_dag",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
) as dag:

    send_email_task = PythonOperator(
        task_id="send_email_task",
        python_callable=sendemail.send_email   
    )
