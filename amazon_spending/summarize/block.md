---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    orders: Table
  out:
    months: Table
    items: Table
    summary: Table
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: summarize.py
---

# summarize

Totals `orders` by currency and calendar month. "This month" is the latest
month in the file, not today's, so a run depends only on its input.

- `months`: one row per currency and month, from that currency's first order
  to the latest month in the file, with `spent`, `orders` (distinct order
  IDs) and `items` (the sum of quantities); a month with no orders is 0.
- `items`: per currency, the 20 products with the most spent in the 12
  months ending with the latest month, ranked from 1.
- `summary`: one row per currency: the latest month, what was spent in it,
  the mean of the 12 months before it (fewer when the history is shorter,
  with the count in `months_averaged`), and the difference as an amount and
  a percentage. `average`, `difference` and `percent` are empty when there
  is no earlier month, and `percent` when the average is 0.

Amounts in different currencies are never added together.
