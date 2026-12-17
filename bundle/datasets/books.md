---
type: Dataset
title: Books Catalog
description: Master catalog of books returned by GET /books and GET /books/{book_id} using the BookBase schema.
schema: BookBase
endpoints:
  - GET /books
  - GET /books/{book_id}
primary_key: Book_ID
tags: [dataset, books, catalog]
---

# Books Catalog (`BookBase`)

Catalog of books sorted by `Book_Title` ascending on `GET /books`.

## Query Parameters
* `limit` (integer `1-10000`, optional): Max rows to return; omit for all rows.
* `offset` (integer `>=0`, default `0`): Rows to skip. Page with `limit`/`offset` until a short page is returned before treating results as complete.

## Fields
| Field | Type | Nullable | Notes |
| :--- | :--- | :--- | :--- |
| `Book_ID` | integer | No | Primary identifier; matches `Book_ID` in [Sales Transactions](sales.md). |
| `Book_Title` | string | No | Title of the book. |
| `Author` | string | No | Author name. |
| `ISBN` | string | Yes | Print / physical ISBN if present. |
| `ISBN_Ebook` | string | Yes | E-book ISBN if present. |
