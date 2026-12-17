# How to Curate the Bundle with MCP

[scripts/mcp_server.py](../../scripts/mcp_server.py) is a [FastMCP](https://gofastmcp.com) server (`okf-wiki`) that edits the OKF bundle in `bundle/` over stdio. Every path passed to a tool is relative to `bundle/` (e.g. `reports/2026-12-sales-summary.md`); anything resolving outside the bundle is rejected.

## Run the Server

```bash
python scripts/mcp_server.py
```

Wire it into an MCP client ([opencode.json](../../opencode.json) already does):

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

Requires `fastmcp` (`cd scripts && uv sync`).

## Tools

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
| `sync_report_index` | Register report files on disk missing from `reports/index.md` (idempotent). |

## Curation Flow

1. `audit_wiki` — read errors/warnings (broken links, missing frontmatter, unlisted reports).
2. `create_page` / `edit_page` / `update_frontmatter` — fix or add content.
3. `sync_report_index` — register newly generated reports in `reports/index.md`.
4. `audit_wiki` again — confirm `ok: true`.

After generating reports with the CLI, always run `sync_report_index` so new files show up in the bundle's report index.
