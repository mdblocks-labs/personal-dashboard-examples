---
mdblocks: 1
title: Amazon spending
---

# Amazon spending

What you paid Amazon each month, the latest month against the 12 before it,
and what you spent the most on. Every number comes from the order history
you added and the run that read it.

## Add your order history

1. On Amazon, open **Privacy Central**, choose **Request Your Data**, then
   **Your Orders**, and submit. Amazon asks you to confirm by email.
2. Amazon emails a download link when the file is ready, usually within a
   few hours to a few days.
3. Download the zip. Open the `amazon_orders` dataset, choose **Add files**,
   and pick the zip without opening it.
4. Run `amazon_spending`. Come back here to see the results.

To update this page later, add a newer export the same way and run again.

## This month

The latest month in your history, what you spent in it, and the average of
the months before it (up to 12), in each currency you paid in.

```mdb-value summary
value: amazon_spending/summarize.summary
```

## By month

```mdb-chart by-month
{
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "data": {"name": "amazon_spending/summarize.months"},
  "transform": [
    {"window": [{"op": "row_number", "as": "recent"}],
     "groupby": ["currency"], "sort": [{"field": "month", "order": "descending"}]},
    {"filter": "datum.recent <= 24"}
  ],
  "facet": {"row": {"field": "currency", "type": "nominal", "title": null}},
  "spec": {
    "width": "container",
    "height": 180,
    "mark": {"type": "bar", "tooltip": true},
    "encoding": {
      "x": {"field": "month", "type": "ordinal", "title": null},
      "y": {"field": "spent", "type": "quantitative", "title": "Spent"}
    }
  },
  "resolve": {"scale": {"y": "independent"}}
}
```

## What you spent the most on

The 20 products you spent the most on in the last 12 months.

```mdb-value items
value: amazon_spending/summarize.items
display:
  columns: [currency, rank, product_name, spent, items]
```

## Every month

```mdb-value months
value: amazon_spending/summarize.months
display:
  sort: "-month"
```

## What these numbers leave out

Refunds, returns and digital orders such as Kindle books are in other files
of Amazon's export, so they are not here. Cancelled orders are left out.
Months are calendar months in UTC, so an order placed late on the last
evening of a month in the Americas can count toward the next month. The
page shows the newest export you added; it does not read your Amazon
account. Your order history stays on your computer.
