from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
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


def period_months(cadence: str, year: int, month: int | None = None, quarter: int | None = None) -> list[int]:
    """Return the list of 1-based months covered by the requested cadence."""
    if cadence == "monthly":
        if month is None:
            raise ValueError("month is required for monthly cadence")
        return [month]
    if cadence == "quarterly":
        if quarter is None:
            raise ValueError("quarter is required for quarterly cadence")
        start = (quarter - 1) * 3 + 1
        return [start, start + 1, start + 2]
    if cadence == "annual":
        return list(range(1, 13))
    raise ValueError(f"Unsupported cadence: {cadence}")


def period_label_for(cadence: str, year: int, month: int | None = None, quarter: int | None = None) -> str:
    """Return the canonical period label (YYYY-MM, YYYY-QN, or YYYY)."""
    if cadence == "monthly":
        return f"{year:04d}-{month:02d}"
    if cadence == "quarterly":
        return f"{year:04d}-Q{quarter}"
    return f"{year:04d}"


def fetch_snapshot_data(
    base_url: str,
    cadence: str,
    year: int,
    month: int | None = None,
    quarter: int | None = None,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Query the Book and Sales Data API for the requested cadence and return raw + aggregated data."""
    months = period_months(cadence, year, month=month, quarter=quarter)
    month_set = set(months)
    headers = {"Accept": "application/json"}
    summary_params: dict[str, Any] = {"year": year}
    if cadence == "monthly":
        summary_params["month"] = month
    with httpx.Client(
        base_url=base_url.rstrip("/"), headers=headers, timeout=timeout
    ) as client:
        sales: list[dict[str, Any]] = fetch_json(
            client, "/sales", params={"year": year}
        )
        if cadence != "annual":
            sales = [s for s in sales if s.get("Sale_Month") in month_set]
        book_author_rows: list[dict[str, Any]] = fetch_json(
            client, "/summary/book_author", params=summary_params
        )
        author_rows: list[dict[str, Any]] = fetch_json(
            client, "/summary/author", params=summary_params
        )
        mom_rows: list[dict[str, Any]] = fetch_json(
            client, "/summary/monthly_growth_rate"
        )
        yoy_rows: list[dict[str, Any]] = fetch_json(client, "/summary/year_over_year")

    period_books = [
        r for r in book_author_rows if r.get("Sale_Year") == year and r.get("Sale_Month") in month_set
    ]
    period_authors = [
        r for r in author_rows if r.get("Sale_Year") == year and r.get("Sale_Month") in month_set
    ]
    period_mom = [
        r for r in mom_rows if r.get("Sale_Year") == year and r.get("Sale_Month") in month_set
    ]
    period_yoy = [
        r for r in yoy_rows if r.get("Sale_Year") == year and r.get("Sale_Month") in month_set
    ]

    return {
        "metadata": {
            "cadence": cadence,
            "period": period_label_for(cadence, year, month=month, quarter=quarter),
            "year": year,
            "month": month,
            "quarter": quarter,
            "months": months,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "base_url": base_url.rstrip("/"),
        },
        "sales": sales,
        "summaries": {
            "book_author": period_books,
            "author": period_authors,
            "monthly_growth_rate": period_mom,
            "year_over_year": period_yoy,
        },
    }


def aggregate_period_rows(
    rows: list[dict[str, Any]], key_fields: list[str]
) -> list[dict[str, Any]]:
    """Merge per-month summary rows into one row per key, summing quantity and revenue."""
    merged: dict[tuple[Any, ...], dict[str, Any]] = {}
    for r in rows:
        key = tuple(r.get(f) for f in key_fields)
        slot = merged.setdefault(
            key,
            {f: r.get(f) for f in key_fields}
            | {"Total_Quantity_Sold": 0, "Total_Revenue_THB": 0.0},
        )
        slot["Total_Quantity_Sold"] += int(r.get("Total_Quantity_Sold") or 0)
        slot["Total_Revenue_THB"] += float(r.get("Total_Revenue_THB") or 0.0)
    return list(merged.values())


def build_okf_report_from_data(data: dict[str, Any]) -> str:
    """Render an OKF type: report Markdown document from fetched snapshot data."""
    meta = data["metadata"]
    cadence: str = meta["cadence"]
    period_label: str = meta["period"]
    generated_at: str = meta["generated_at"]
    sales: list[dict[str, Any]] = data["sales"]
    summaries = data["summaries"]

    mom = summaries["monthly_growth_rate"][0] if len(summaries["monthly_growth_rate"]) == 1 else {}
    yoy = summaries["year_over_year"][0] if len(summaries["year_over_year"]) == 1 else {}

    month_books = sorted(
        aggregate_period_rows(summaries["book_author"], ["Book_Title", "Author"]),
        key=lambda r: r.get("Total_Revenue_THB") or 0.0,
        reverse=True,
    )
    month_authors = sorted(
        aggregate_period_rows(summaries["author"], ["Author"]),
        key=lambda r: r.get("Total_Revenue_THB") or 0.0,
        reverse=True,
    )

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

    cadence_title = cadence.capitalize()
    year = meta["year"]
    month = meta.get("month")
    quarter = meta.get("quarter")

    lines: list[str] = [
        "---",
        "type: report",
        f"cadence: {cadence}",
        f"title: {cadence_title} Sales Summary ({period_label})",
        f"year: {year}",
    ]
    if month is not None:
        lines.append(f"month: {month}")
    if quarter is not None:
        lines.append(f"quarter: {quarter}")
    lines.extend([
        f"period: {period_label}",
        "source_api: Book and Sales Data API (0.1.0)",
        f"generated_at: {generated_at}",
        "---",
        "",
        f"# {cadence_title} Sales Report — {period_label}",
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
        "## Performance by Book",
        "| Book Title | Author | Units Sold | Revenue (THB) |",
        "| :--- | :--- | ---: | ---: |",
    ])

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


def build_okf_report(
    base_url: str,
    year: int,
    month: int,
    timeout: float = 30.0,
) -> str:
    """Query the Book and Sales Data API and build an OKF monthly report."""
    data = fetch_snapshot_data(
        base_url=base_url, cadence="monthly", year=year, month=month, timeout=timeout
    )
    return build_okf_report_from_data(data)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Query Book and Sales Data API and save OKF reports or raw JSON backups."
    )
    parser.add_argument(
        "--base-url", required=True, help="Base URL of the API (e.g., http://localhost:8000)"
    )
    parser.add_argument(
        "--cadence",
        choices=["monthly", "quarterly", "annual"],
        default="monthly",
        help="Snapshot cadence (default: monthly)",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json", "both"],
        default="markdown",
        help="Output format: OKF Markdown report, raw JSON backup, or both (default: markdown)",
    )
    parser.add_argument("--year", type=int, help="Sale year (e.g., 2026)")
    parser.add_argument(
        "--month", type=int, choices=range(1, 13), help="Sale month (1-12, for monthly cadence)"
    )
    parser.add_argument(
        "--quarter", type=int, choices=range(1, 5), help="Sale quarter (1-4, for quarterly cadence)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Generate snapshots for all periods returned by GET /summary/growth",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("bundle/reports"),
        help="Output directory for generated snapshots",
    )
    args = parser.parse_args()

    targets: list[tuple[int, int | None, int | None]] = []
    if args.all:
        periods = discover_periods(args.base_url)
        if not periods:
            print("No periods found from GET /summary/growth")
            return
        if args.cadence == "monthly":
            targets = [(y, m, None) for y, m in periods]
        elif args.cadence == "quarterly":
            quarters = sorted({(y, (m - 1) // 3 + 1) for y, m in periods})
            targets = [(y, None, q) for y, q in quarters]
        else:
            years = sorted({y for y, _ in periods})
            targets = [(y, None, None) for y in years]
    elif args.cadence == "monthly":
        if args.year is None or args.month is None:
            parser.error("monthly cadence requires --all or both --year and --month")
        targets = [(args.year, args.month, None)]
    elif args.cadence == "quarterly":
        if args.year is None or args.quarter is None:
            parser.error("quarterly cadence requires --all or both --year and --quarter")
        targets = [(args.year, None, args.quarter)]
    else:
        if args.year is None:
            parser.error("annual cadence requires --all or --year")
        targets = [(args.year, None, None)]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for year, month, quarter in targets:
        data = fetch_snapshot_data(
            base_url=args.base_url,
            cadence=args.cadence,
            year=year,
            month=month,
            quarter=quarter,
        )
        label = data["metadata"]["period"]
        if args.format in ("markdown", "both"):
            markdown = build_okf_report_from_data(data)
            md_file = args.out_dir / f"{label}-sales-summary.md"
            md_file.write_text(markdown, encoding="utf-8")
            print(f"Wrote OKF report to {md_file}")
        if args.format in ("json", "both"):
            json_file = args.out_dir / f"{label}-sales-summary.json"
            json_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"Wrote raw JSON backup to {json_file}")


if __name__ == "__main__":
    main()
