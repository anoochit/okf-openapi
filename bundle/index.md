---
type: index
title: Book and Sales Data Knowledge Base
description: Entry point and routing guide for querying and analyzing the Book and Sales Data API (v0.1.0).
source_api: Book and Sales Data API (v0.1.0)
openapi_spec: ../resources/openapi.json
tags: [books, sales, analytics, openapi]
---

# Book & Sales Analytics Knowledge Base

Use this OKF bundle to inspect catalog metadata, query monthly transactions, and read pre-computed sales summaries from the **Book and Sales Data API** (`v0.1.0`, OpenAPI `3.1.0`).

## Routing Guide
* **Endpoints & Parameters:** [Book and Sales API](apis/book-sales-api.md)
* **Book Catalog (`BookBase`):** [Books Dataset](datasets/books.md)
* **Monthly Transactions (`SaleDetailBase`):** [Sales Transactions Dataset](datasets/sales.md)
* **Aggregations & Trends:** [Sales Summaries & Metrics](metrics/sales-summaries.md)

## Quick Rules for Agents
1. Prefer `/summary/*` endpoints for totals, rankings, growth rates, and currency/payment breakdowns before pulling raw `/sales` rows.
2. Call `GET /sales?year=YYYY&month=M` when inspecting individual transactions, discounts/FX rates (`Original_Price`, `Exchange_Rate`, `Actual_Revenue_THB`), or custom slices.
3. Treat nullable fields (`ISBN`, `ISBN_Ebook`, `Reference_Number`, `Original_Price`, `Estimated_Revenue_Original`, `Exchange_Rate`, `Currency_Code`, `Payment_Method`, `Sale_Year`, `Sale_Month`, `Previous_Month_Revenue`, `Growth_Rate_Percent`, `Previous_Year_Revenue`, `YoY_Growth_Percent`) safely during analysis.
