# Personal dashboards for mdBlocks

Charts over the files services let you download about yourself, run on your
own computer with [mdBlocks](https://mdblocks.com). Each dashboard is a
workflow, a page and a dataset. Nothing is fetched and nothing leaves your
computer.

| Dashboard | What it shows | The file it reads |
|---|---|---|
| [Amazon spending](amazon_spending/) | What you paid each month, the latest month against the 12 before it, and what you spent the most on | Amazon's *Your Orders* data export |

## Try one

You need mdBlocks 0.1.22 or later.

In the mdBlocks app, get the dashboard from the Hub, open its dataset, choose
**Add files** and pick the file the service gave you, then run the workflow
and open its page. Each workflow's `block.md` says how to get the file.

From a terminal, in a copy of this repository:

```sh
mdb data add amazon_orders "Your Orders.zip"
mdb run amazon_spending --preset amazon_spending/presets/default.yaml
```

To see a dashboard before your file arrives, run it with its sample, an
invented order history: `mdb run amazon_spending --preset sample`. The test
cases read invented exports too: `mdb test amazon_spending`.
