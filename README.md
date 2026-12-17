# Book & Sales OKF-OpenAPI

An **Open Knowledge Format (OKF v0.2)** knowledge bundle and snapshot generator connected to the **Book and Sales Data API** (`v0.1.0`, OpenAPI `3.1.0`).

It teaches AI agents how to discover, query, and interpret book catalog, sales transaction, and summary endpoints—and ships three tools: a Python CLI that exports monthly/quarterly/annual OKF `type: report` Markdown snapshots, a FastMCP `okf-wiki` server for curating the bundle, and `openapi.json` as the API contract behind the bundle.

## Project Structure

```text
.
├── openapi.json                  # Book and Sales Data API contract (OpenAPI 3.1.0, 18 paths)
├── opencode.json                 # MCP client config wiring scripts/mcp_server.py as `okf-wiki`
├── bundle/                       # OKF v0.2 knowledge bundle
│   ├── index.md                          # Entry point & agent routing guide
│   ├── AGENTS.md                         # Bundle-specific agent rules
│   ├── apis/book-sales-api.md            # OpenAPI 3.1.0 endpoint map
│   ├── datasets/books.md                 # BookBase catalog schema
│   ├── datasets/sales.md                 # SaleDetailBase transaction schema
│   ├── metrics/sales-summaries.md        # Summary endpoints & KPI rules
│   └── reports/                          # Generated snapshots (YYYY-MM, YYYY-QN, YYYY) + specials
├── docs/                         # Diátaxis technical documentation
│   ├── index.md
│   ├── tutorials/
│   ├── how-to/
│   ├── reference/
│   └── explanation/
└── scripts/
    ├── generate_okf_report.py    # Snapshot CLI (httpx)
    ├── mcp_server.py             # FastMCP `okf-wiki` server (stdio)
    ├── test_aggregate_rows.py    # Self-check for report row aggregation
    ├── pyproject.toml            # uv deps (fastmcp + httpx)
    └── README.md                 # Script usage, MCP tools, client config
```

## Quick Start

1. Install dependencies (Python 3.13+, [uv](https://docs.astral.sh/uv/)):
   ```bash
   cd scripts && uv sync && cd ..
   ```
   (or `pip install httpx` for the CLI alone)
2. Generate a single monthly OKF report:
   ```bash
   python scripts/generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 12
   ```
3. Generate all available periods, or roll up quarterly/annual:
   ```bash
   python scripts/generate_okf_report.py --base-url http://localhost:8000 --all
   python scripts/generate_okf_report.py --base-url http://localhost:8000 --cadence quarterly --year 2026 --quarter 4
   python scripts/generate_okf_report.py --base-url http://localhost:8000 --cadence annual --year 2026 --format both
   ```
4. Run the aggregation self-check:
   ```bash
   python scripts/test_aggregate_rows.py
   ```

Full flag table: [scripts/README.md](scripts/README.md) and [docs/reference/cli-and-bundle-structure.md](docs/reference/cli-and-bundle-structure.md).

## MCP Server (`okf-wiki`)

`scripts/mcp_server.py` exposes the bundle as an MCP server over stdio: browse (`list_pages`, `read_page`, `search_pages`), edit (`create_page`, `edit_page`, `update_frontmatter`, `delete_page`), and validate (`audit_wiki`, `sync_report_index`) pages under `bundle/`.

```bash
python scripts/mcp_server.py
```

Already wired via [opencode.json](opencode.json):

```json
{
  "mcp": {
    "okf-wiki": {
      "type": "local",
      "command": ["python", "scripts/mcp_server.py"],
      "enabled": true
    }
  }
}
```

Tool reference and curation workflow: [scripts/README.md](scripts/README.md).

## Documentation

See [docs/index.md](docs/index.md) for the full technical documentation organized using the Diátaxis framework:
- **Tutorial:** [Getting Started](docs/tutorials/getting-started.md)
- **How-to Guide:** [Generate Monthly OKF Reports](docs/how-to/generate-monthly-reports.md)
- **Reference:** [CLI & OKF Bundle Reference](docs/reference/cli-and-bundle-structure.md)
- **Explanation:** [OKF & OpenAPI Architecture](docs/explanation/okf-and-openapi-architecture.md)
