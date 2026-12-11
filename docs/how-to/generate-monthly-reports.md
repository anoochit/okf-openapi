# How to Generate Monthly OKF Reports

Use [generate_okf_monthly_report.py](../../scripts/generate_okf_monthly_report.py) to export live API data into OKF `type: report` Markdown files.

## Generate a Single Month

Pass `--year` and `--month` (`1`–`12`):

```bash
python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --year 2026 --month 11
```

This writes `bundle/reports/2026-11-sales-summary.md`.

## Generate All Available Months

Pass `--all` to query `GET /summary/growth`, discover every `(Sale_Year, Sale_Month)` pair, and generate a report for each period:

```bash
python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --all
```

## Write Reports to a Custom Directory

Use `--out-dir` to override the default `bundle/reports` output path:

```bash
python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --year 2026 --month 12 --out-dir ./custom-reports
```
