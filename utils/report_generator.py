"""helpers for building and formatting the daily ETL report."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping

REPORT_HEADERS = ["Date", "Records Loaded", "Failed Records", "Runtime"]

def format_runtime(seconds: int | float | None) -> str:
    """Return a compact, human-readable duration"""
    total_seconds = int(seconds or 0)
    minutes, remainder = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m {remainder}s"
    if minutes:
        return f"{minutes}m {remainder}s"
    return f"{remainder}"

def create_csv_report(rows: Iterable[Mapping[str, Any]], report_date: date, output_dir: Path) -> Path:
    """Write datebase rows to a dated CSV report and return its absolute path"""
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / f"etl_report_{report_date.isoformat()}.csv"

    with report_path.open("w", newline="", encoding="utf-8") as report_file:
        writer = csv.DictWriter(report_file, fieldnames=REPORT_HEADERS)
        writer.writeheader()
        for row in rows:
            row_date = row["date"]
            writer.writerow(
                {
                    "Date": row_date.isofomat() if hasattr(row_date, "isoformat") else row_date,
                    "Records Loaded": int(row.get("records_loaded") or 0),
                    "Failed Records": int(row.get("failed_records") or 0),
                    "Runtime": format_runtime(int(row.get("runtime_seconds") or 0)),
                }
            )
    return report_path

def build_summary(rows: Iterable[Mapping[str, Any]], report_date: date) -> dict[str, Any]:
    """Calculate notification-friendly totals from report rows"""
    materialized_rows = list(rows)
    loaded = sum(int(row.get("records_loaded") or 0) for row in materialized_rows)
    failed = sum(int(row.get("failed_records") or 0) for row in materialized_rows)
    runtime_seconds = sum(int(row.get("runtime_seconds") or 0) for row in materialized_rows)
    attempts = loaded + failed
    failure_rate = (failed / attempts * 100) if attempts else 0.0

    return {
        "report_date": report_date.isoformat(),
        "records_loaded": loaded,
        "failed_records": failed,
        "runtime_seconds": runtime_seconds,
        "runtime": format_runtime(runtime_seconds),
        "failure_rate": round(failure_rate, 2),
        "row_count": len(materialized_rows),
    }

def summary_message(summary: dict[str, Amy], report_path: str) -> str:
    """Build a consise, channer-neutral notification body."""
    return (
        f"Daily ETL report for {summary['report_date']}\n"
        f"• Records loaded: {summary['records_loaded']:,}\n"
        f"• Failed records: {summary['failed_records']:,} ({summary['failure_rate']:.2f}%)\n"
        f"• Runtime (s): {summary['runtime']}\n"
        f"• CSV: {report_path}"
    )


