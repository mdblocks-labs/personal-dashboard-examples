---
mdblocks: 1
kind: composite
ports:
  in:
    exports: Files
  out:
    orders: Table
    source: Json
    months: Table
    items: Table
    summary: Table
card:
  usage:
    - workflow
  field: Data processing / Reports / Dashboards
---

# amazon_spending

**How much am I spending on Amazon, and is this month more than usual?**
Add the order history Amazon emails you to the `amazon_orders` dataset, run
this workflow, and open the *Amazon spending* page. It shows what you paid
each month, the latest month against the average of the 12 before it, and
the products you spent the most on.

It reads the `Retail.OrderHistory` CSV inside Amazon's *Your Orders* export,
from the newest export the dataset holds. Months are calendar months in UTC,
and amounts in different currencies are never added together. It leaves out
cancelled orders, refunds and digital orders, which Amazon keeps in other
files. Both steps run on your computer and make no network call.

```mdb-wire
import read_exports
import summarize

@in.exports -> read_exports.exports
read_exports.orders -> summarize.orders

read_exports.orders -> @out.orders
read_exports.source -> @out.source
summarize.months -> @out.months
summarize.items -> @out.items
summarize.summary -> @out.summary
```

## Get your order history

1. Sign in to Amazon and open **Privacy Central**, then **Request Your Data**.
2. Choose **Your Orders** and submit the request. Amazon asks you to confirm
   it by email.
3. Amazon emails a download link when the file is ready, usually within a
   few hours to a few days, and at most a month later.
4. Download the zip and add it to `amazon_orders` without opening it: Add
   files on the dataset's page in the app, or `mdb data add amazon_orders
   <zip>`.

Then run the workflow with its `default` preset. To update the dashboard
later, request a new export and add it the same way; the run reads the
newest one.
