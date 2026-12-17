---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    exports: Files
  out:
    orders: Table
    source: Json
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: read_exports.py
---

# read_exports

Finds every `Retail.OrderHistory.<n>.csv` in `exports`, at any depth, loose
or inside a `.zip`, and reads the newest: the one whose latest `Order Date`
is latest, the later path in byte order on a tie. `source` names that file,
how many rows it kept and dropped, and its first and last order date.

`orders` has one row per item ordered: `order_id`, `order_date` (ISO 8601 in UTC),
`month` (`YYYY-MM` in UTC), `currency`, `total_owed`, `quantity` and
`product_name`. Rows whose `Order Status` is `Cancelled` are dropped. A row
whose `Total Owed` is not a number, or whose `Order Date` can't be read, is
dropped and counted in `source`. A column the file lacks fails the block with
the column's name rather than a guess. No matching file fails the block with
"No Amazon order history found. Add the zip Amazon emailed you to
amazon_orders."
