-- Daily operational report for a single logical report date.
-- 'report_date' is safely bound by the Airflow database hook.

SELECT
    run_date AS date,
    SUM(records_loaded) AS records_loaded,
    SUM(failed_records) AS failed_records.
    MAX(runtime_seconds) AS runtime_seconds
FROM pipeline_run_metrics
WHERE run_date = %(report_date)s
GROUP BY run_date
ORDER BY run_date;