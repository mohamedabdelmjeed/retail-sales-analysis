# Retail Sales Analysis: a two-year online order book

An end-to-end analysis of a real, public retail transaction dataset: loading and
cleaning 1.07 million order lines, answering the questions a retail manager
actually asks, and turning the answers into charts and a one-page dashboard.

**Dataset:** [UCI Machine Learning Repository - Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
**Licence:** CC BY 4.0 (Creative Commons Attribution 4.0 International)
**Period covered:** 1 December 2009 to 9 December 2011

This is an analysis of a public dataset. It is not the internal data of any
company, and the figures below describe that dataset, not any employer's
results.

![Retail sales dashboard](dashboard/retail_sales_dashboard.png)

## The questions

1. How does revenue move across the two years, and where are the peaks?
2. Which markets and which products actually carry the revenue?
3. Who buys: one-time customers or repeat buyers?
4. What does a typical order look like, and how skewed is order value?
5. How much revenue comes back as returns and cancellations?
6. When in the year does the business earn its money?

## What the data says

| Headline | Value |
| --- | --- |
| Revenue analysed (merchandise only) | **GBP 20.1 million** |
| Orders | **39,526** |
| Identified customers | **5,852** |
| Average order value | **GBP 509** (median GBP 303) |
| Returns and cancellations | **7.1%** of gross sales value |
| United Kingdom share of revenue | **85.7%** |
| Revenue from repeat buyers | **96.8%** (from 72% of customers) |

- **The business is a UK wholesaler with a long tail of small export markets.**
  The UK is 85.7% of revenue. Ireland (3.1%), the Netherlands (2.7%), Germany
  (1.9%) and France (1.6%) are the next four, and together they are smaller than
  the gap left by any single large account.
- **Retention, not acquisition, drives the top line.** Customers who order more
  than once are 72% of identified customers but 96.8% of revenue. Losing a
  repeat account costs far more than winning a new small one.
- **Order values are heavily skewed.** The median order is GBP 303 while the top
  10% start at GBP 925 and the top 1% pass GBP 4,100. A handful of large accounts
  moves the monthly total.
- **Q4 is the trading year.** Average November revenue is more than double the
  average February, and the two Decembers in the data are the highest points on
  the trend line.
- **Returns are material.** 7.1% of gross sales value is returned or cancelled,
  which is large enough to track monthly rather than once a year.
- **This is a business-to-business pattern.** There is no weekend trading and no
  order before 07:00, so staffing, delivery slots and campaigns follow weekdays.

## Charts

| File | What it shows |
| --- | --- |
| `charts/monthly_revenue.png` | Monthly revenue across the two years |
| `charts/top_countries.png` | Revenue by market |
| `charts/top_products.png` | Best-selling products by revenue |
| `charts/order_values.png` | Order value distribution |
| `charts/repeat_vs_onetime.png` | Repeat versus one-time buyers |
| `charts/seasonality.png` | Average revenue by calendar month |
| `dashboard/retail_sales_dashboard.png` | One-page dashboard with KPIs and six charts |

## Method

1. **Load** both yearly sheets and stack them into one frame.
2. **Clean:** drop rows without an invoice date or product code, separate
   cancellations (invoice numbers starting with `C`) and negative quantities from
   sales, drop non-positive prices, and remove non-merchandise lines (postage,
   manual adjustments, discounts, stock write-offs) so product and market
   rankings describe products only.
3. **Analyse:** revenue by month, market, product, customer and order; repeat
   versus one-time segmentation; order value percentiles; calendar-month
   seasonality.
4. **Present:** one PNG per question plus a dashboard page.

## Run it

```bash
pip install -r requirements.txt
python prepare_data.py     # downloads the workbook (~45 MB) and writes data/*.csv
python analysis.py         # writes outputs/*.csv, outputs/kpis.json and charts/*.png
python make_dashboard.py   # writes dashboard/retail_sales_dashboard.png
```

## Files

```
prepare_data.py     download and convert the public dataset
analysis.py         cleaning, metrics, result tables, charts
make_dashboard.py   one-page dashboard renderer
outputs/            tidy result tables and kpis.json
charts/             one PNG per chart
dashboard/          the dashboard page
```

## Credit

Data: Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository.
Licensed CC BY 4.0. All code, charts and wording in this repository are original
work written for this project.

Author: Mohamed Abdelmjeed
