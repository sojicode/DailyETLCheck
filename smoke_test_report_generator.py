"""Small smoke test for report generation helpers."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from utils.report_generator import build_summary, create_csv_report, summary_message

def main() -> None:
    rows = [
        {
            "date": "2026-07-19",
            "records_loaded": 120,
            "failed_records": 2,
            "runtime_seconds": 91,
        }
    ]
    report_date = date(2026, 7, 19)
    report_path = create_csv_report(rows, report_date, output_dir=Path("reports"))
    summary = build_summary(rows, report_date)
    message = summary_message(summary, str(report_path))

    print(message)

if __name__ == "__main__":
    main()