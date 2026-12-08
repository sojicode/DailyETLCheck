"""Airflow DAG for the daily ETL-performance report"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.hooks.base import BaseHook
from airflow.models import Variable
from airflow.utils.dates import days_ago
from airflow.utils.email import send_email

AIRFLOW_PROJECT_DIR = Path(__file__).resolve().parent
if str(AIRFLOW_PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(AIRFLOW_PROJECT_DIR))

from config import  DATABASE_CONN_ID, REPORT_OUTPUT_DIR, SQL_FILE
from utils.report_generator import build_summary, create_csv_report, summary_message

@dag(
    dag_id="automated_daily_etl_report",
    description="Creates and delivers the previous day's ETL-performance report",
    schedule="0 8 * * *",
    start_date=days_ago(1),
    catchup=False,
    default_args={"owner": "data-engineering", "retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["reporting", "etl"]
)

def automated_daily_etl_report():
    def _resolve_report_date(data_interval_start):
        """Use Airflow context when available, otherwise default to previous UTC day."""
        if data_interval_start is not None:
            return data_interval_start.date()
        return (datetime.utcnow() - timedelta(days=1)).date()

    @task
    def fetch_metrics(data_interval_start=None) -> list[dict]:
        """Run the parameterized query for the DAG's logical report date."""
        report_date = _resolve_report_date(data_interval_start)
        sql = SQL_FILE.read_text(encoding="utf-8")
        connection = BaseHook.get_connection(DATABASE_CONN_ID)
        hook = connection.get_hook()
        rows = hook.get_records(sql, parameters={"report_date": report_date})
        columns = ["date" , "records_loaded", "failed_records", "runtime_seconds"]
        return [dict(zip(columns, row)) for row in rows]

    @task
    def generate_report(rows: list[dict], data_interval_start=None) -> dict:
        report_date = _resolve_report_date(data_interval_start)
        path = create_csv_report(rows, report_date, REPORT_OUTPUT_DIR)
        summary = build_summary(rows, report_date)
        return {"report_path": str(path), "summary": summary}

    @task
    def notify(report: dict) -> None:
        summary = report.get("summary", {})
        message = summary_message(summary, report.get("report_path", "N/A"))
        email = Variable.get("report_notification_email", default_var=None)
        webhook = Variable.get("report_slack_webhook", default_var=None)
        report_date =summary.get("report_date", "unknown")

        if email:
            send_email(to=email, subject=f"Daily ETL Report = {report_date}", html_content=message.replace("\n", "<br>"))
        if webhook:
            try:
                from airflow.providers.slack.hooks.slack_webhook import SlackWebhookHook

                SlackWebhookHook(slack_webhook_conn_id=None, webhook_token=webhook).send(text=message)
            except ImportError:
                print(f"No nofification destination configured. \n{message}")

    notify(generate_report(fetch_metrics()))

automated_daily_etl_report()