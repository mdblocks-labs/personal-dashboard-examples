"""summarize.py — spending by currency and month, and the latest month against the year before."""

from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal

import pyarrow as pa

CENT = Decimal("0.01")
TOP = 20
WINDOW = 12

MONTHS = pa.schema([
    ("currency", pa.string()),
    ("month", pa.string()),
    ("spent", pa.float64()),
    ("orders", pa.int64()),
    ("items", pa.int64()),
])
SUMMARY = pa.schema([
    ("currency", pa.string()),
    ("month", pa.string()),
    ("spent", pa.float64()),
    ("average", pa.float64()),
    ("months_averaged", pa.int64()),
    ("difference", pa.float64()),
    ("percent", pa.float64()),
])
ITEMS = pa.schema([
    ("currency", pa.string()),
    ("rank", pa.int64()),
    ("product_name", pa.string()),
    ("spent", pa.float64()),
    ("items", pa.int64()),
    ("orders", pa.int64()),
])


class Tally:
    """What was spent, on how many distinct orders and items."""

    def __init__(self):
        self.spent = Decimal(0)
        self.orders: set[str] = set()
        self.items = 0

    def add(self, row):
        self.spent += Decimal(str(row["total_owed"]))
        self.orders.add(row["order_id"])
        self.items += row["quantity"] or 0


def run(orders):
    rows = orders.select(["order_id", "month", "currency", "total_owed", "quantity", "product_name"]).to_pylist()
    if not rows:
        return {"months": MONTHS.empty_table(), "items": ITEMS.empty_table(),
                "summary": SUMMARY.empty_table()}
    latest = max(r["month"] for r in rows)
    by_month: defaultdict[tuple[str, str], Tally] = defaultdict(Tally)
    first: dict[str, str] = {}
    for r in rows:
        by_month[(r["currency"], r["month"])].add(r)
        first[r["currency"]] = min(first.get(r["currency"], r["month"]), r["month"])

    months, summary = [], []
    for currency in sorted(first):
        span = _span(first[currency], latest)
        spent: dict[str, Decimal] = {}
        for month in span:
            cell = by_month.get((currency, month)) or Tally()
            spent[month] = cell.spent
            months.append({
                "currency": currency,
                "month": month,
                "spent": _money(cell.spent),
                "orders": len(cell.orders),
                "items": cell.items,
            })
        before = span[:-1][-WINDOW:]
        now = spent[latest]
        entry = {"currency": currency, "month": latest, "spent": _money(now), "average": None,
                 "months_averaged": len(before), "difference": None, "percent": None}
        if before:
            average = sum((spent[m] for m in before), Decimal(0)) / len(before)
            entry["average"] = _money(average)
            entry["difference"] = _money(now - average)
            if average:
                entry["percent"] = float(((now - average) / average * 100).quantize(Decimal("0.1"), ROUND_HALF_EVEN))
        summary.append(entry)

    window = set(_span(_shift(latest, -(WINDOW - 1)), latest))
    products: defaultdict[tuple[str, str], Tally] = defaultdict(Tally)
    for r in rows:
        if r["month"] in window:
            products[(r["currency"], r["product_name"])].add(r)
    items = []
    for currency in sorted(first):
        ranked = sorted(((name, c) for (cur, name), c in products.items() if cur == currency),
                        key=lambda p: (-p[1].spent, p[0]))[:TOP]
        for rank, (name, c) in enumerate(ranked, 1):
            items.append({"currency": currency, "rank": rank, "product_name": name,
                          "spent": _money(c.spent), "items": c.items, "orders": len(c.orders)})

    return {
        "months": pa.Table.from_pylist(months, schema=MONTHS),
        "items": pa.Table.from_pylist(items, schema=ITEMS),
        "summary": pa.Table.from_pylist(summary, schema=SUMMARY),
    }


def _money(amount: Decimal) -> float:
    return float(amount.quantize(CENT, ROUND_HALF_EVEN))


def _shift(month, by):
    year, mon = int(month[:4]), int(month[5:7])
    index = year * 12 + (mon - 1) + by
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def _span(start, end):
    out, month = [], start
    while month <= end:
        out.append(month)
        month = _shift(month, 1)
    return out
