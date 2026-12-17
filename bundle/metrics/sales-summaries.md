---
type: Metric
title: Sales Summaries & Metrics
description: Pre-computed KPIs, growth rate endpoints, and analytical rules for the Book and Sales Data API.
endpoints:
  - GET /summary/growth
  - GET /summary/monthly_growth_rate
  - GET /summary/year_over_year
  - GET /summary/book_author
  - GET /summary/author
  - GET /summary/book_revenue_total
  - GET /summary/book_performance
  - GET /summary/author_ranking
  - GET /summary/top_books
  - GET /summary/top_authors
  - GET /summary/by_currency
  - GET /summary/by_payment_method
  - GET /summary/average_order_value
tags: [metrics, kpis, summaries, analytics]
---

# Sales Summaries & Metrics

Pre-computed aggregations and trend endpoints exposed by the [Book and Sales Data API](../apis/book-sales-api.md).

## Core KPIs & Endpoints
* **Monthly Revenue & Units:** `GET /summary/growth` (`MonthlySummaryBase[]`; optional `year` filter) returns `Total_Quantity_Sold` and `Total_Revenue_THB` per `Sale_Year` and `Sale_Month`.
* **Month-over-Month (MoM) Growth:** `GET /summary/monthly_growth_rate` (`MonthlyGrowthRateBase[]`) returns `Total_Revenue_THB`, `Previous_Month_Revenue`, and `Growth_Rate_Percent`.
* **Year-over-Year (YoY) Growth:** `GET /summary/year_over_year` (`YearOverYearBase[]`) returns `Total_Quantity_Sold`, `Total_Revenue_THB`, `Previous_Year_Revenue`, and `YoY_Growth_Percent`.
* **Average Order Value (AOV):** `GET /summary/average_order_value` (`AverageOrderValueBase`) returns `Total_Transactions`, `Total_Quantity_Sold`, `Total_Revenue_THB`, `Avg_Revenue_Per_Transaction`, and `Avg_Quantity_Per_Transaction`.
* **Book & Author Performance:**
  * `GET /summary/book_author` (`BookSummaryBase[]`) — Monthly `Total_Quantity_Sold` and `Total_Revenue_THB` per `Book_Title` and `Author`; optional `year`/`month` filters plus `limit`/`offset` pagination.
  * `GET /summary/author` (`AuthorSummaryBase[]`) — Monthly `Total_Quantity_Sold` and `Total_Revenue_THB` per `Author`; optional `year`/`month` filters plus `limit`/`offset` pagination.
  * `GET /summary/book_revenue_total` (`BookRevenueTotalBase[]`) — Lifetime cumulative revenue per book, descending.
  * `GET /summary/book_performance` (`BookPerformanceBase[]`) — Per-book `Transaction_Count` and `Avg_Revenue_Per_Transaction`.
  * `GET /summary/author_ranking` (`AuthorRankingBase[]`) — Ranked authors with `Rank`, `Book_Count`, and `Avg_Revenue_Per_Book`.
  * `GET /summary/top_books` and `GET /summary/top_authors` (`TopPerformerBase[]`; `limit` `1-50`, default `5`).
* **Channel & Currency Mix:**
  * `GET /summary/by_currency` (`CurrencySummaryBase[]`) — `Total_Revenue_Original` and `Total_Revenue_THB` per `Currency_Code`.
  * `GET /summary/by_payment_method` (`PaymentMethodSummaryBase[]`) — `Transaction_Count`, `Total_Quantity_Sold`, and `Total_Revenue_THB` per `Payment_Method`.

## Agent Analysis Rules
1. Use `GET /summary/monthly_growth_rate` and `GET /summary/year_over_year` for headline MoM and YoY comparisons instead of recalculating from raw `/sales` rows.
2. Scope `GET /summary/book_author` and `GET /summary/author` with the `year` and `month` query parameters (`month` only where a single month is needed; quarterly/annual scopes pass `year` and filter `Sale_Month` in memory). If `limit`/`offset` are used, page through until exhausted before ranking — an omitted `limit` returns all rows.
3. For transaction-level breakdowns (e.g., FX rates, `Original_Price`, or top individual orders), query `GET /sales?year=YYYY&month=M` as documented in [Sales Transactions](../datasets/sales.md).
