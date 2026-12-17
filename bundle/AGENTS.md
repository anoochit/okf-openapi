# AGENTS.md

Instructions for AI agents working with this Open Knowledge Format (OKF) bundle for the **Book and Sales Data API** (`v0.1.0`, OpenAPI `3.1.0`).

## Bundle Structure

* `index.md` — Entry point, routing guide, and top-level agent rules.
* `apis/book-sales-api.md` — Complete endpoint map, query parameters, and response schemas.
* `datasets/books.md` — Master book catalog schema (`BookBase`, `GET /books`, `GET /books/{book_id}`).
* `datasets/sales.md` — Enriched transaction schema (`SaleDetailBase`, `GET /sales`).
* `metrics/sales-summaries.md` — Pre-computed KPIs, growth endpoints (`/summary/*`), and analytical rules.
* `reports/` — Pre-generated monthly (`YYYY-MM-sales-summary.md`) and annual (`YYYY-sales-summary.md`) sales reports (2022-09 through 2026-12).

## How to Use This Bundle

1. **Start at `index.md`**, then follow the routing guide to the relevant API, dataset, metric, or report file.
2. **Check `reports/` first for historical periods.** If the user asks for a monthly or annual summary already covered in `reports/`, read the corresponding report before querying the API.
3. **Prefer `/summary/*` endpoints for aggregations.** Use `/summary/growth`, `/summary/monthly_growth_rate`, `/summary/year_over_year`, `/summary/book_revenue_total`, `/summary/author_ranking`, `/summary/top_books`, `/summary/top_authors`, `/summary/by_currency`, `/summary/by_payment_method`, and `/summary/average_order_value` instead of recomputing totals from raw `/sales` rows.
4. **Scope `/summary/book_author` and `/summary/author` with `year`/`month` query params.** They accept optional `year` (1900-2100) and `month` (1-12) filters plus `limit`/`offset` pagination; filter by `Sale_Year`/`Sale_Month` in memory only for quarterly or annual scopes.
5. **Use `GET /sales?year=YYYY&month=M` for transaction-level detail.** Pull raw rows only when inspecting individual orders, `Original_Price`, `Exchange_Rate`, `Reference_Number`, or custom slices.

## Data & Schema Conventions

* **Primary revenue metric:** Use `Actual_Revenue_THB` (non-nullable) for revenue totals and comparisons.
* **Handle nullable fields safely:** `ISBN`, `ISBN_Ebook`, `Reference_Number`, `Original_Price`, `Estimated_Revenue_Original`, `Exchange_Rate`, `Currency_Code`, `Payment_Method`, `Sale_Year`, `Sale_Month`, `Previous_Month_Revenue`, `Growth_Rate_Percent`, `Previous_Year_Revenue`, and `YoY_Growth_Percent` may be `null`.
* **Report frontmatter:** Files in `reports/` use YAML frontmatter (`type: report`, `cadence: monthly | annual`, `year`, `month` if monthly, `period`, `source_api`, `generated_at`). Preserve this structure when generating or updating reports.
