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

## Fields
| Field | Type | Nullable | Notes |
| :--- | :--- | :--- | :--- |
| `Book_ID` | integer | No | Primary identifier; matches `Book_ID` in [Sales Transactions](sales.md). |
| `Book_Title` | string | No | Title of the book. |
| `Author` | string | No | Author name. |
| `ISBN` | string | Yes | Print / physical ISBN if present. |
| `ISBN_Ebook` | string | Yes | E-book ISBN if present. |
