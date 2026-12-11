from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx


def fetch_json(
    client: httpx.Client, path: str, params: dict[str, Any] | None = None
) -> Any:
    """Fetch JSON from an API endpoint and raise on HTTP error."""
    response = client.get(path, params=params)
    response.raise_for_status()
    return response.json()


def fmt_num(value: float | int | None, decimals: int = 2) -> str:
    """Format a number with thousands separators, or return N/A if None."""
    if value is None:
        return "N/A"
    if isinstance(value, int):
        return f"{value:,}"
    return f"{value:,.{decimals}f}"


def fmt_pct(value: float | int | None) -> str:
    """Format a percentage with sign, or return N/A if None."""
    if value is None:
        return "N/A"
    return f"{value:+.2f}%"


def find_period_record(
    rows: list[dict[str, Any]], year: int, month: int
) -> dict[str, Any] | None:
    """Find the first record matching Sale_Year and Sale_Month."""
    for row in rows:
        if row.get("Sale_Year") == year and row.get("Sale_Month") == month:
            return row
    return None


def build_okf_report(
    base_url: str,
    year: int,
    month: int,
    timeout: float = 30.0,
) -> str:
    """Query the Book and Sales Data API and build an OKF monthly report."""
    headers = {"Accept": "application/json"}
    with httpx.Client(
        base_url=base_url.rstrip("/"), headers=headers, timeout=timeout
    ) as client:
        sales: list[dict[str, Any]] = fetch_json(
            client, "/sales", params={"year": year, "month": month}
        )
        book_author_rows: list[dict[str, Any]] = fetch_json(
            client, "/summary/book_author"
        )
        author_rows: list[dict[str, Any]] = fetch_json(client, "/summary/author")
        mom_rows: list[dict[str, Any]] = fetch_json(
            client, "/summary/monthly_growth_rate"
        )
        yoy_rows: list[dict[str, Any]] = fetch_json(client, "/summary/year_over_year")

    mom = find_period_record(mom_rows, year, month) or {}
    yoy = find_period_record(yoy_rows, year, month) or {}

    month_books = [
        r for r in book_author_rows if r.get("Sale_Year") == year and r.get("Sale_Month") == month
    ]
    month_books.sort(key=lambda r: r.get("Total_Revenue_THB") or 0.0, reverse=True)

    month_authors = [
        r for r in author_rows if r.get("Sale_Year") == year and r.get("Sale_Month") == month
    ]
    month_authors.sort(key=lambda r: r.get("Total_Revenue_THB") or 0.0, reverse=True)

    total_transactions = len(sales)
    total_units = sum(int(s.get("Quantity") or 0) for s in sales)
    total_revenue_thb = sum(float(s.get("Actual_Revenue_THB") or 0.0) for s in sales)
    aov_thb = (total_revenue_thb / total_transactions) if total_transactions else 0.0

    currency_stats: dict[str, dict[str, float]] = defaultdict(
        lambda: {"tx": 0.0, "qty": 0.0, "orig": 0.0, "thb": 0.0}
    )
    payment_stats: dict[str, dict[str, float]] = defaultdict(
        lambda: {"tx": 0.0, "qty": 0.0, "thb": 0.0}
    )

    for s in sales:
        curr = s.get("Currency_Code") or "Unspecified"
        pay = s.get("Payment_Method") or "Unspecified"
        qty = float(s.get("Quantity") or 0)
        rev_thb = float(s.get("Actual_Revenue_THB") or 0.0)
        rev_orig = float(s.get("Estimated_Revenue_Original") or 0.0)

        currency_stats[curr]["tx"] += 1
        currency_stats[curr]["qty"] += qty
        currency_stats[curr]["orig"] += rev_orig
        currency_stats[curr]["thb"] += rev_thb

        payment_stats[pay]["tx"] += 1
        payment_stats[pay]["qty"] += qty
        payment_stats[pay]["thb"] += rev_thb

    top_sales = sorted(
        sales, key=lambda s: float(s.get("Actual_Revenue_THB") or 0.0), reverse=True
    )[:10]

    period_label = f"{year:04d}-{month:02d}"
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines: list[str] = [
        "---",
        "type: report",
        f"title: Monthly Sales Summary ({period_label})",
        f"year: {year}",
        f"month: {month}",
        f"period: {period_label}",
        "source_api: Book and Sales Data API (0.1.0)",
        f"generated_at: {generated_at}",
        "---",
        "",
        f"# Monthly Sales Report — {period_label}",
        "",
        "## Headline KPIs",
        "| Metric | Value | Notes |",
        "| :--- | :--- | :--- |",
        f"| Transactions | {fmt_num(total_transactions, 0)} | Count of records returned by `GET /sales` |",
        f"| Units Sold | {fmt_num(total_units, 0)} | Sum of `Quantity` |",
        f"| Revenue (THB) | {fmt_num(total_revenue_thb)} | Sum of `Actual_Revenue_THB` |",
        f"| Avg. Revenue / Transaction | {fmt_num(aov_thb)} | `Revenue (THB) / Transactions` |",
        f"| MoM Growth | {fmt_pct(mom.get('Growth_Rate_Percent'))} | Prev. month THB: {fmt_num(mom.get('Previous_Month_Revenue'))} |",
        f"| YoY Growth | {fmt_pct(yoy.get('YoY_Growth_Percent'))} | Prev. year THB: {fmt_num(yoy.get('Previous_Year_Revenue'))} |",
        "",
        "## Performance by Book & Author",
        "| Book Title | Author | Units Sold | Revenue (THB) |",
        "| :--- | :--- | ---: | ---: |",
    ]

    if month_books:
        for row in month_books:
            lines.append(
                f"| {row.get('Book_Title', '')} | {row.get('Author', '')} "
                f"| {fmt_num(row.get('Total_Quantity_Sold'), 0)} "
                f"| {fmt_num(row.get('Total_Revenue_THB'))} |"
            )
    else:
        lines.append("| _No book summary rows for this period_ | — | 0 | 0.00 |")

    lines.extend(
        [
            "",
            "## Performance by Author",
            "| Author | Units Sold | Revenue (THB) |",
            "| :--- | ---: | ---: |",
        ]
    )

    if month_authors:
        for row in month_authors:
            lines.append(
                f"| {row.get('Author', '')} "
                f"| {fmt_num(row.get('Total_Quantity_Sold'), 0)} "
                f"| {fmt_num(row.get('Total_Revenue_THB'))} |"
            )
    else:
        lines.append("| _No author summary rows for this period_ | 0 | 0.00 |")

    lines.extend(
        [
            "",
            "## Breakdown by Currency",
            "| Currency | Transactions | Units Sold | Est. Original Revenue | Actual Revenue (THB) |",
            "| :--- | ---: | ---: | ---: | ---: |",
        ]
    )

    if currency_stats:
        for curr, st in sorted(
            currency_stats.items(), key=lambda item: item[1]["thb"], reverse=True
        ):
            lines.append(
                f"| {curr} | {fmt_num(int(st['tx']), 0)} | {fmt_num(int(st['qty']), 0)} "
                f"| {fmt_num(st['orig'])} | {fmt_num(st['thb'])} |"
            )
    else:
        lines.append("| _No transactions_ | 0 | 0 | 0.00 | 0.00 |")

    lines.extend(
        [
            "",
            "## Breakdown by Payment Method",
            "| Payment Method | Transactions | Units Sold | Actual Revenue (THB) |",
            "| :--- | ---: | ---: | ---: |",
        ]
    )

    if payment_stats:
        for pay, st in sorted(
            payment_stats.items(), key=lambda item: item[1]["thb"], reverse=True
        ):
            lines.append(
                f"| {pay} | {fmt_num(int(st['tx']), 0)} | {fmt_num(int(st['qty']), 0)} "
                f"| {fmt_num(st['thb'])} |"
            )
    else:
        lines.append("| _No transactions_ | 0 | 0 | 0.00 |")

    lines.extend(
        [
            "",
            "## Top Transactions (by THB Revenue)",
            "| Transaction ID | Ref | Book Title | Qty | Currency | FX Rate | Revenue (THB) |",
            "| ---: | :--- | :--- | ---: | :--- | ---: | ---: |",
        ]
    )

    if top_sales:
        for s in top_sales:
            lines.append(
                f"| {s.get('Transaction_ID', '')} "
                f"| {s.get('Reference_Number') or '—'} "
                f"| {s.get('Book_Title', '')} "
                f"| {fmt_num(s.get('Quantity'), 0)} "
                f"| {s.get('Currency_Code') or '—'} "
                f"| {fmt_num(s.get('Exchange_Rate'), 4)} "
                f"| {fmt_num(s.get('Actual_Revenue_THB'))} |"
            )
    else:
        lines.append("| — | — | _No transactions in period_ | 0 | — | — | 0.00 |")

    lines.append("")
    return "\n".join(lines)


def discover_periods(base_url: str, timeout: float = 30.0) -> list[tuple[int, int]]:
    """Query GET /summary/growth to discover all (year, month) periods."""
    headers = {"Accept": "application/json"}
    with httpx.Client(
        base_url=base_url.rstrip("/"), headers=headers, timeout=timeout
    ) as client:
        rows: list[dict[str, Any]] = fetch_json(client, "/summary/growth")
    periods = sorted(
        {
            (int(r["Sale_Year"]), int(r["Sale_Month"]))
            for r in rows
            if r.get("Sale_Year") is not None and r.get("Sale_Month") is not None
        }
    )
    return periods


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Query Book and Sales Data API and save an OKF monthly Markdown report."
    )
    parser.add_argument(
        "--base-url", required=True, help="Base URL of the API (e.g., http://localhost:8000)"
    )
    parser.add_argument("--year", type=int, help="Sale year (e.g., 2026)")
    parser.add_argument(
        "--month", type=int, choices=range(1, 13), help="Sale month (1-12)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Generate reports for all (year, month) periods returned by GET /summary/growth",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("bundle/reports"),
        help="Output directory for OKF report Markdown files",
    )
    args = parser.parse_args()

    if args.all:
        periods = discover_periods(args.base_url)
        if not periods:
            print("No periods found from GET /summary/growth")
            return
    elif args.year is not None and args.month is not None:
        periods = [(args.year, args.month)]
    else:
        parser.error("Provide either --all or both --year and --month")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for year, month in periods:
        markdown = build_okf_report(
            base_url=args.base_url, year=year, month=month
        )
        out_file = args.out_dir / f"{year:04d}-{month:02d}-sales-summary.md"
        out_file.write_text(markdown, encoding="utf-8")
        print(f"Wrote OKF report to {out_file}")


if __name__ == "__main__":
    main()
