# OKF & OpenAPI Architecture

## Why Combine OKF with OpenAPI?

OpenAPI (`3.1.0`) defines **how** to call endpoints and what JSON schemas they return, but it does not encode analytical context—such as which summary endpoint to prefer over raw transactions, which fields are nullable, or how to compute consistent monthly KPIs.

**Open Knowledge Format (OKF v0.2)** fills that gap using plain Markdown files with YAML frontmatter:
- **Human-readable & diffable:** Works in any editor or Git repository without bespoke tooling.
- **Agent-parseable:** Agents can traverse `index.md` and follow standard Markdown links to load only the context they need (**progressive disclosure**).

## Progressive Disclosure Flow

1. **Discovery (`index.md`):** The agent reads the root index to understand available datasets, APIs, and metrics.
2. **Endpoint & Schema Lookup (`apis/` & `datasets/`):** When a question requires live data, the agent checks `book-sales-api.md`, `books.md`, or `sales.md` for exact query parameters (`year`, `month`) and nullable fields.
3. **Metric Consistency (`metrics/`):** `sales-summaries.md` directs the agent to prefer `/summary/*` endpoints for totals, rankings, MoM, and YoY growth before pulling raw `/sales` rows.
4. **Historical Snapshots (`reports/`):** Monthly `type: report` files store pre-computed KPIs, breakdowns, and top transactions so agents can compare historical months without re-querying raw transaction rows.

## Tooling Layers

| Layer | File | Role |
| :--- | :--- | :--- |
| Contract | `openapi.json` | Machine-readable OpenAPI `3.1.0` definition of all 18 paths and schemas. |
| Knowledge | `bundle/` | OKF Markdown encoding what the contract cannot say: which endpoints to prefer, nullable fields, KPI rules. |
| Generator | `scripts/generate_okf_report.py` | Pulls live API data and freezes it as `type: report` snapshots (monthly/quarterly/annual, Markdown or JSON). |
| Curator | `scripts/mcp_server.py` | MCP server `okf-wiki` that edits and audits `bundle/`, keeping links and frontmatter valid. |

The CLI freezes knowledge; the MCP server maintains it; `openapi.json` stays the source of truth for the wire format.
