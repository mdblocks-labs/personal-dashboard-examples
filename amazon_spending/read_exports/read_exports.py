"""read_exports.py — the newest Amazon order history in a folder of exports."""

import csv
import io
import re
import zipfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import pyarrow as pa

NAME = re.compile(r"Retail\.OrderHistory\.\d+\.csv")
AMOUNT = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
COLUMNS = {
    "order_id": "Order ID",
    "order_date": "Order Date",
    "currency": "Currency",
    "total_owed": "Total Owed",
    "quantity": "Quantity",
    "product_name": "Product Name",
    "status": "Order Status",
}
NOT_FOUND = "No Amazon order history found. Add the zip Amazon emailed you to amazon_orders."
MAX_ZIP_DEPTH = 3

SCHEMA = pa.schema([
    ("order_id", pa.string()),
    ("order_date", pa.string()),
    ("month", pa.string()),
    ("currency", pa.string()),
    ("total_owed", pa.float64()),
    ("quantity", pa.int64()),
    ("product_name", pa.string()),
])


def run(exports):
    found = []
    for rel, path in exports:
        with open(path, "rb") as f:
            data = f.read()
        found.extend(_candidates(rel, data, 0))
    if not found:
        raise RuntimeError(NOT_FOUND)
    parsed = [(name, _parse(name, data)) for name, data in found]
    # The newest: the latest Order Date, then the later path in byte order.
    name, result = max(parsed, key=lambda p: (p[1]["latest"] or datetime.min.replace(tzinfo=timezone.utc),
                                              p[0].encode()))
    rows = result["rows"]
    rows.sort(key=lambda r: (r["order_date"], r["order_id"]))
    for r in rows:
        r["order_date"] = r["order_date"].strftime("%Y-%m-%dT%H:%M:%SZ")
    source = {
        "file": name,
        "exports_found": len(found),
        "rows": len(rows),
        "first_order": rows[0]["order_date"][:10] if rows else None,
        "last_order": rows[-1]["order_date"][:10] if rows else None,
        "cancelled": result["cancelled"],
        "unreadable_amounts": result["unreadable_amounts"],
        "unreadable_dates": result["unreadable_dates"],
    }
    return {"orders": pa.Table.from_pylist(rows, schema=SCHEMA), "source": source}


def _candidates(name, data, depth):
    """The order history CSVs in one file: itself, or inside it when it is a zip."""
    base = name.rsplit("/", 1)[-1]
    if NAME.fullmatch(base):
        return [(name, data)]
    if base.lower().endswith(".zip") and depth < MAX_ZIP_DEPTH:
        try:
            archive = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile:
            return []
        out = []
        for info in sorted(archive.infolist(), key=lambda i: i.filename.encode()):
            if not info.is_dir():
                out.extend(_candidates(f"{name}/{info.filename}", archive.read(info), depth + 1))
        return out
    return []


def _parse(name, data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    missing = [h for h in COLUMNS.values() if h not in (reader.fieldnames or [])]
    if missing:
        raise RuntimeError(
            f"{name} has no column {', '.join(repr(m) for m in missing)}. "
            "Amazon may have renamed it; this dashboard needs updating to read the file."
        )
    rows, cancelled, bad_amount, bad_date = [], 0, 0, 0
    latest = None
    for raw in reader:
        if raw[COLUMNS["status"]].strip().lower() == "cancelled":
            cancelled += 1
            continue
        amount = _amount(raw[COLUMNS["total_owed"]])
        if amount is None:
            bad_amount += 1
            continue
        when = _date(raw[COLUMNS["order_date"]])
        if when is None:
            bad_date += 1
            continue
        latest = when if latest is None or when > latest else latest
        rows.append({
            "order_id": raw[COLUMNS["order_id"]].strip(),
            "order_date": when,
            "month": when.strftime("%Y-%m"),
            "currency": raw[COLUMNS["currency"]].strip().upper(),
            "total_owed": float(amount),
            "quantity": _quantity(raw[COLUMNS["quantity"]]),
            "product_name": raw[COLUMNS["product_name"]].strip(),
        })
    return {"rows": rows, "latest": latest, "cancelled": cancelled,
            "unreadable_amounts": bad_amount, "unreadable_dates": bad_date}


def _amount(text):
    text = text.strip()
    if not AMOUNT.fullmatch(text):
        return None
    try:
        return Decimal(text.replace(",", ""))
    except InvalidOperation:
        return None


def _date(text):
    try:
        when = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when.astimezone(timezone.utc).replace(microsecond=0)


def _quantity(text):
    try:
        return int(Decimal(text.strip()))
    except (InvalidOperation, ValueError):
        return 0
