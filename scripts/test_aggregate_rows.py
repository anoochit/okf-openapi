"""Self-check for aggregate_period_rows. Run: python scripts/test_aggregate_rows.py"""

from generate_okf_report import aggregate_period_rows

rows = [
    {"Book_Title": "A", "Author": "X", "Total_Quantity_Sold": 2, "Total_Revenue_THB": 100.0, "Sale_Month": 1},
    {"Book_Title": "A", "Author": "X", "Total_Quantity_Sold": 3, "Total_Revenue_THB": 250.5, "Sale_Month": 2},
    {"Book_Title": "B", "Author": "Y", "Total_Quantity_Sold": 1, "Total_Revenue_THB": 40.0, "Sale_Month": 1},
    {"Book_Title": "C", "Author": "X", "Total_Quantity_Sold": None, "Total_Revenue_THB": None, "Sale_Month": 1},
]

books = aggregate_period_rows(rows, ["Book_Title", "Author"])
assert len(books) == 3, books
by_name = {(r["Book_Title"], r["Author"]): r for r in books}
assert by_name[("A", "X")]["Total_Quantity_Sold"] == 5
assert by_name[("A", "X")]["Total_Revenue_THB"] == 350.5
assert by_name[("C", "X")]["Total_Quantity_Sold"] == 0
assert by_name[("C", "X")]["Total_Revenue_THB"] == 0.0

authors = aggregate_period_rows(rows, ["Author"])
assert len(authors) == 2, authors
by_author = {r["Author"]: r for r in authors}
assert by_author["X"]["Total_Quantity_Sold"] == 5  # A(2+3) + C(None)
assert by_author["X"]["Total_Revenue_THB"] == 350.5

# Monthly input (single row per key) must pass through unchanged in value.
monthly = aggregate_period_rows(rows[:1], ["Book_Title", "Author"])
assert monthly[0]["Total_Revenue_THB"] == 100.0

print("aggregate_period_rows OK")
