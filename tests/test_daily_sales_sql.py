from __future__ import annotations

import sqlite3

from config import SQL_FILE

def _to_sqlite_placeholder(sql_text: str) -> str:
    """Translate Python DB-API named placeholder to SQLite positional placeholder."""
    return sql_text.replace("%(report_date)s", "?")

def test_daily_sales_sql_aggregates_for_report_date() -> None:
    sql_text = SQL_FILE.read_text(encoding="utf-8")
    sql = _to_sqlite_placeholder(sql_text)

    conn = sqlite3.connect(":memory")
    try:
        conn.execute(
            """
            CREATE TABLE pipeline_run_metrics (
            run_date TEXT NOT NULL,
            records_loaded INTEGER NOT NULL,
            failed_records INTEGER NOT NULL,
            runtime_seconds INTEGER NOT NULL
            )
            """
        )

        conn.executemany(
            """
            INSERT INTO pipeline_run_metrics (run_date, records_loaded, failed_records, runtime_seconds)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("2026-07-19", 100, 1, 70),
                ("2026-07-19", 50, 2, 95),
                ("2026-07-19", 998, 9, 997),
            ],
        )

        row = conn.execute(sql, ("2026-07-19",)).fetchone()
        assert row == ("2026-07-19", 150, 3, 95)
    finally:
        conn.close()
