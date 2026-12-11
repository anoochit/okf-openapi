# Getting Started

In this tutorial, you will explore the `bundle/` knowledge bundle and generate your first monthly OKF report from the **Book and Sales Data API**.

## Prerequisites

- Python 3.10+
- `httpx` installed (`pip install httpx`)
- A running instance of the **Book and Sales Data API** (for example, at `http://localhost:8000`)

## Step 1: Explore the OKF Bundle

Start at [bundle/index.md](../../bundle/index.md). Notice how it uses YAML frontmatter (`type: index`) and links to:
- [bundle/apis/book-sales-api.md](../../bundle/apis/book-sales-api.md) for endpoint discovery
- [bundle/datasets/books.md](../../bundle/datasets/books.md) and [bundle/datasets/sales.md](../../bundle/datasets/sales.md) for schemas
- [bundle/metrics/sales-summaries.md](../../bundle/metrics/sales-summaries.md) for KPI definitions

## Step 2: Generate Your First Monthly Snapshot

Run the report generator for a single month (e.g., December 2026):

```bash
python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --year 2026 --month 12
```

You should see:

```text
Wrote OKF report to bundle\reports\2026-12-sales-summary.md
```

## Step 3: Inspect the Generated Report

Open `bundle/reports/2026-12-sales-summary.md`. It contains:
- YAML frontmatter (`type: report`, `year`, `month`, `period`, `generated_at`)
- Headline KPIs (Transactions, Units Sold, Revenue THB, AOV, MoM Growth, YoY Growth)
- Performance tables by Book & Author and by Author
- Breakdowns by Currency and Payment Method
- Top 10 Transactions by THB Revenue
