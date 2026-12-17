---
type: API Reference
title: Book and Sales Data API
description: OpenAPI 3.1.0 endpoint map, query parameters, and response schemas for Book and Sales Data API v0.1.0.
openapi_version: 3.1.0
api_version: 0.1.0
sources:
  - path: ../../openapi.json
tags: [openapi, api, endpoints]
---

# Book and Sales Data API Reference

## Core & Catalog Endpoints
* `GET /` — Root welcome / health check.
* `GET /health` — API and database availability check.
* `GET /books` — Full book catalog sorted alphabetically by `Book_Title` (`BookBase[]`).
  * `limit` (integer `1-10000`, optional): Max rows to return (omitted = all).
  * `offset` (integer `>=0`, default `0`): Rows to skip.
* `GET /books/{book_id}` — Single book record by integer `book_id` (`BookBase`).

## Transaction Endpoint
* `GET /sales` — Sales transactions enriched with book metadata via `LEFT JOIN` (`SaleDetailBase[]`).
  * `year` (integer `1900-2100`, optional): Filter by sale year.
  * `month` (integer `1-12`, optional): Filter by sale month.
  * `limit` (integer `1-10000`, optional): Max rows to return (omitted = all).
  * `offset` (integer `>=0`, default `0`): Rows to skip.

## Summary Report Endpoints
* `GET /summary/growth` — Monthly totals (`Total_Quantity_Sold`, `Total_Revenue_THB`) across all books (`MonthlySummaryBase[]`); optional `year` filter.
* `GET /summary/monthly_growth_rate` — Chronological MoM revenue and `Growth_Rate_Percent` (`MonthlyGrowthRateBase[]`).
* `GET /summary/year_over_year` — Same-month YoY revenue/quantity comparison and `YoY_Growth_Percent` (`YearOverYearBase[]`).
* `GET /summary/book_author` — Monthly `Total_Quantity_Sold` and `Total_Revenue_THB` per `Book_Title` and `Author` (`BookSummaryBase[]`).
  * `year` (integer `1900-2100`, optional): Filter by sale year.
  * `month` (integer `1-12`, optional): Filter by sale month.
  * `limit` (integer `1-10000`, optional) / `offset` (integer `>=0`, default `0`): Pagination (omitted `limit` = all rows).
* `GET /summary/author` — Monthly `Total_Quantity_Sold` and `Total_Revenue_THB` per `Author` (`AuthorSummaryBase[]`).
  * `year` (integer `1900-2100`, optional): Filter by sale year.
  * `month` (integer `1-12`, optional): Filter by sale month.
  * `limit` (integer `1-10000`, optional) / `offset` (integer `>=0`, default `0`): Pagination (omitted `limit` = all rows).
* `GET /summary/book_revenue_total` — Lifetime cumulative revenue per book, descending (`BookRevenueTotalBase[]`).
* `GET /summary/book_performance` — Per-book `Total_Quantity_Sold`, `Total_Revenue_THB`, `Transaction_Count`, and `Avg_Revenue_Per_Transaction` (`BookPerformanceBase[]`).
* `GET /summary/author_ranking` — Ranked authors by revenue with `Rank`, `Total_Quantity_Sold`, `Total_Revenue_THB`, `Book_Count`, and `Avg_Revenue_Per_Book` (`AuthorRankingBase[]`).
* `GET /summary/top_books` — Top books by revenue (`TopPerformerBase[]`); `limit` (`1-50`, default `5`).
* `GET /summary/top_authors` — Top authors by revenue (`TopPerformerBase[]`); `limit` (`1-50`, default `5`).
* `GET /summary/by_currency` — Breakdown by `Currency_Code` with `Total_Revenue_Original` and `Total_Revenue_THB` (`CurrencySummaryBase[]`).
* `GET /summary/by_payment_method` — Breakdown by `Payment_Method` (`PaymentMethodSummaryBase[]`).
* `GET /summary/average_order_value` — Overall `Total_Transactions`, `Total_Quantity_Sold`, `Total_Revenue_THB`, `Avg_Revenue_Per_Transaction`, and `Avg_Quantity_Per_Transaction` (`AverageOrderValueBase`).
