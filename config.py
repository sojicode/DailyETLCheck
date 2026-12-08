"""Project-level configuration used by the Airflow DAG"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Airflow connection ID for the source warehouse.
DATABASE_CONN_ID = os.getenv("DATABASE_CONN_ID", "warehouse_default")

# Report output directory can be overridden by env var for deployments.
REPORT_OUTPUT_DIR = Path(os.getenv("REPORT_OUTPUT_DIR", str(BASE_DIR / "reports")))

# SQL template used by the DAG query task.
SQL_FILE = BASE_DIR / "daily_sales.sql"