---
type: Dataset
title: Sales Transactions
description: Enriched sales transactions with joined book metadata returned by GET /sales using the SaleDetailBase schema.
schema: SaleDetailBase
endpoint: GET /sales
primary_key: Transaction_ID
tags: [dataset, sales, transactions]
---

# Sales Transactions (`SaleDetailBase`)

Transaction records already joined with [Books Catalog](books.md) metadata via `LEFT JOIN`.

## Query Parameters
* `year` (integer `1900-2100`, optional): Pass an integer (e.g., `2026`) to scope analysis to a single year.
* `month` (integer `1-12`, optional): Pass an integer `1` through `12` alongside `year` to scope analysis to a single month.
* `limit` (integer `1-10000`, optional): Max rows to return; omit for all rows.
* `offset` (integer `>=0`, default `0`): Rows to skip. Page with `limit`/`offset` until a short page is returned before treating results as complete.

## Fields
| Field | Type | Nullable | Analytical Role |
| :--- | :--- | :--- | :--- |
| `Transaction_ID` | integer | No | Unique sale transaction ID. |
| `Reference_Number` | string | Yes | External/order reference code. |
| `Quantity` | integer | No | Units sold in the transaction. |
| `Original_Price` | number | Yes | Unit or list price in original currency. |
| `Estimated_Revenue_Original` | number | Yes | Estimated revenue in original currency. |
| `Actual_Revenue_THB` | number | No | Realized revenue in Thai Baht (primary revenue metric). |
| `Exchange_Rate` | number | Yes | FX rate applied to convert to THB. |
| `Currency_Code` | string | Yes | Transaction currency (e.g., `THB`, `USD`). |
| `Payment_Method` | string | Yes | Payment channel used. |
| `Sale_Year` | integer | Yes | Calendar year of sale. |
| `Sale_Month` | integer | Yes | Calendar month (`1-12`) of sale. |
| `Book_ID` | integer | No | Foreign key to [Books Catalog](books.md). |
| `Book_Title` | string | No | Joined book title. |
| `Author` | string | No | Joined author name. |
| `ISBN` | string | Yes | Joined physical ISBN. |
| `ISBN_Ebook` | string | Yes | Joined e-book ISBN. |
