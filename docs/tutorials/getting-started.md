# Getting Started

In this tutorial, you will explore the `bundle/` knowledge bundle and generate your first monthly OKF report from the **Book and Sales Data API**.

## Prerequisites

- Python 3.13+ with [uv](https://docs.astral.sh/uv/) — run `cd scripts && uv sync` (installs `fastmcp` + `httpx`); alternatively `pip install httpx` for the CLI alone
- A running instance of the **Book and Sales Data API** (for example, at `http://localhost:8000`)
- Optional: an MCP client for the `okf-wiki` curation server (see [How to Curate the Bundle with MCP](../how-to/curate-bundle-with-mcp.md))

## Step 1: Explore the OKF Bundle

Start at [bundle/index.md](../../bundle/index.md). Notice how it uses YAML frontmatter (`type: index`) and links to:
- [bundle/apis/book-sales-api.md](../../bundle/apis/book-sales-api.md) for endpoint discovery
- [bundle/datasets/books.md](../../bundle/datasets/books.md) and [bundle/datasets/sales.md](../../bundle/datasets/sales.md) for schemas
- [bundle/metrics/sales-summaries.md](../../bundle/metrics/sales-summaries.md) for KPI definitions

## Step 2: Generate Your First Monthly Snapshot

Run the report generator for a single month (e.g., December 2026):

```bash
python scripts/generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 12
```

You should see:

```text
Wrote OKF report to bundle\reports\2026-12-sales-summary.md
```

## Step 3: Inspect the Generated Report

Open `bundle/reports/2026-12-sales-summary.md`. It contains:
- YAML frontmatter (`type: report`, `cadence`, `year`, `month`, `period`, `generated_at`)
- Headline KPIs (Transactions, Units Sold, Revenue THB, AOV, MoM Growth, YoY Growth)
- Performance tables by Book & Author and by Author
- Breakdowns by Currency and Payment Method
- Top 10 Transactions by THB Revenue

## Step 4: Validate the Generator Logic

```bash
python scripts/test_aggregate_rows.py
```

Prints `aggregate_period_rows OK` when per-month summary rows merge correctly.
