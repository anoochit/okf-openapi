# Scripts

Python tooling for the OKF bundle in `../bundle/`.

## Requirements

* Python 3.13+
* [uv](https://docs.astral.sh/uv/) (or pip) — dependencies live in `pyproject.toml`

```bash
cd scripts
uv sync          # creates .venv with fastmcp + httpx
```

## OKF report generator

`generate_okf_report.py` exports monthly/annual OKF `type: report` Markdown snapshots
into `bundle/reports/`. Requires `httpx`.

```bash
python generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 12
python generate_okf_report.py --base-url http://localhost:8000 --all
```

## OKF wiki MCP server (`mcp_server.py`)

A [FastMCP](https://gofastmcp.com) server for curating and maintaining the OKF
knowledge bundle ("wiki") in `bundle/`. It speaks MCP over stdio, so any MCP
client can drive it.

```bash
uv run python mcp_server.py        # from scripts/
# or
python scripts/mcp_server.py       # from the repo root (with fastmcp installed)
```

### Tools

| Tool | Purpose |
| :--- | :--- |
| `list_pages` | List pages (optionally per section: `apis`, `datasets`, `metrics`, `reports`) with frontmatter summary. |
| `read_page` | Read a page's frontmatter and body. |
| `search_pages` | Case-insensitive full-text search across the bundle. |
| `create_page` | Create a page with OKF YAML frontmatter (reports are redirected to the generator). |
| `edit_page` | Exact snippet replacement (unique-match by default, `replace_all` optional). |
| `update_frontmatter` | Merge/remove frontmatter keys; body untouched. |
| `delete_page` | Delete a page (`index.md` and `AGENTS.md` are protected; reports inbound links). |
| `audit_wiki` | Validate frontmatter, report cadence/period vs filename, broken links, `reports/index.md` coverage, orphan pages. |
| `sync_report_index` | Register report files on disk that are missing from `reports/index.md` (keeps section order, idempotent). |

All paths passed to tools are relative to `bundle/`
(e.g. `reports/2026-12-sales-summary.md`); anything resolving outside the
bundle is rejected.

### Example MCP client config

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

### Typical curation flow

1. `audit_wiki` — see errors/warnings (broken links, missing frontmatter, unlisted reports).
2. `create_page` / `edit_page` / `update_frontmatter` — fix or add content.
3. `sync_report_index` — register newly generated reports in `reports/index.md`.
4. `audit_wiki` again — confirm `ok: true`.
