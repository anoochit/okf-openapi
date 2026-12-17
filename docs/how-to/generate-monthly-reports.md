# How to Generate Monthly OKF Reports

Use [generate_okf_report.py](../../scripts/generate_okf_report.py) to export live API data into OKF `type: report` Markdown files.

## Generate a Single Month

Pass `--year` and `--month` (`1`–`12`):

```bash
python scripts/generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 11
```

This writes `bundle/reports/2026-11-sales-summary.md`.

## Generate All Available Months

Pass `--all` to query `GET /summary/growth`, discover every `(Sale_Year, Sale_Month)` pair, and generate a report for each period:

```bash
python scripts/generate_okf_report.py --base-url http://localhost:8000 --all
```

## Write Reports to a Custom Directory

Use `--out-dir` to override the default `bundle/reports` output path:

```bash
python scripts/generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 12 --out-dir ./custom-reports
```

## Generate Quarterly or Annual Rollups

Use `--cadence quarterly` (with `--quarter 1`–`4`) or `--cadence annual`:

```bash
# Quarterly OKF Markdown rollup (writes bundle/reports/2026-Q4-sales-summary.md)
python scripts/generate_okf_report.py --base-url http://localhost:8000 --cadence quarterly --year 2026 --quarter 4

# Annual rollup for all discovered years
python scripts/generate_okf_report.py --base-url http://localhost:8000 --cadence annual --all
```

## Export Raw JSON Backups

Use `--format json` (or `--format both`) to save raw API payloads and metadata alongside or instead of Markdown:

```bash
python scripts/generate_okf_report.py --base-url http://localhost:8000 --cadence annual --year 2026 --format json
```

## Register New Reports in the Bundle Index

Generated files are not listed automatically. Register them so agents can find them:

```bash
python scripts/mcp_server.py   # then call the sync_report_index tool
```

See [How to Curate the Bundle with MCP](curate-bundle-with-mcp.md).
