# Daily ETL Report DAG

This project contains an Airflow DAG that runs a daily ETL-performance report, writes a CSV, and sends a notification.

## Files

- `daily_report.py`: Airflow DAG definition.
- `daily_sales.sql`: Parameterized SQL template for daily metrics.
- `config.py`: Runtime config for connection ID, SQL file path, and output directory.
- `utils/report_generator.py`: CSV + summary helper functions.
- `smoke_test_report_generator.py`: Tiny local smlke test for helper functions.

## Quick Try

1. Run helper smoke test (no Airflow scheduler required):

```zsh
python3 smoke_test_report_generator.py
```

2. Optional syntax check for DAG file:

```zsh
python3 -m py_compile daily_report.py
```

## Environment Overrides

- `DATABASE_CONN_ID` (default: `warehouse_default`)
- `REPORT_OUTPUT_DIR` (default: `/.reports`)

Set these in your Airflow deployment as needed.