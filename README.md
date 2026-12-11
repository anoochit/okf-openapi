# Book & Sales OKF-OpenAPI

An **Open Knowledge Format (OKF v0.2)** knowledge bundle and snapshot generator connected to the **Book and Sales Data API** (OpenAPI `3.1.0`).

It teaches AI agents how to discover, query, and interpret book catalog, sales transaction, and summary endpoints—and provides a Python CLI to export monthly OKF `type: report` Markdown snapshots.

## Project Structure

```text
.
├── bundle/                  # OKF v0.2 knowledge bundle
│   ├── index.md                     # Entry point & agent routing guide
│   ├── apis/
│   │   └── book-sales-api.md        # OpenAPI 3.1.0 endpoint map
│   ├── datasets/
│   │   ├── books.md                 # BookBase catalog schema
│   │   └── sales.md                 # SaleDetailBase transaction schema
│   ├── metrics/
│   │   └── sales-summaries.md       # Summary endpoints & KPI rules
│   └── reports/                     # Generated monthly OKF snapshots (YYYY-MM-sales-summary.md)
├── docs/                            # Diátaxis technical documentation
│   ├── index.md
│   ├── tutorials/
│   ├── how-to/
│   ├── reference/
│   └── explanation/
└── scripts/
    └── generate_okf_monthly_report.py
```

## Quick Start

1. Install dependencies:
   ```bash
   pip install httpx
   ```
2. Generate a single monthly OKF report:
   ```bash
   python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --year 2026 --month 12
   ```
3. Or generate reports for all available periods:
   ```bash
   python scripts/generate_okf_monthly_report.py --base-url http://localhost:8000 --all
   ```

## Documentation

See [docs/index.md](docs/index.md) for the full technical documentation organized using the Diátaxis framework:
- **Tutorial:** [Getting Started](docs/tutorials/getting-started.md)
- **How-to Guide:** [Generate Monthly OKF Reports](docs/how-to/generate-monthly-reports.md)
- **Reference:** [CLI & OKF Bundle Reference](docs/reference/cli-and-bundle-structure.md)
- **Explanation:** [OKF & OpenAPI Architecture](docs/explanation/okf-and-openapi-architecture.md)
