"""Render the one-page dashboard PNG from the tables written by analysis.py."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

NAVY, BLUE, LIGHT, ORANGE, GREY = "#1f3864", "#2e75b6", "#8faadc", "#c55a11", "#595959"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#c9c9c9",
    "axes.labelcolor": "#404040",
    "axes.labelsize": 8.5,
    "axes.titlesize": 10,
    "axes.titleweight": "bold",
    "axes.titlecolor": NAVY,
    "axes.titlepad": 6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#ececec",
    "grid.linewidth": 0.8,
    "xtick.color": "#595959",
    "ytick.color": "#595959",
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
})

OUT = "outputs"
kpis = json.load(open(f"{OUT}/kpis.json"))["kpis"]
monthly = pd.read_csv(f"{OUT}/monthly_revenue.csv", parse_dates=["month"])
countries = pd.read_csv(f"{OUT}/revenue_by_country.csv")
products = pd.read_csv(f"{OUT}/top_products_revenue.csv")
segment = pd.read_csv(f"{OUT}/customer_segments.csv").set_index("segment")
season = pd.read_csv(f"{OUT}/seasonality.csv")
hist = pd.read_csv(f"{OUT}/order_value_hist.csv")

fig = plt.figure(figsize=(17, 10.5), dpi=150)
fig.patch.set_facecolor("white")

fig.add_artist(Rectangle((0, 0.902), 1, 0.098, transform=fig.transFigure,
                         facecolor=NAVY, edgecolor="none"))
fig.text(0.028, 0.955, "RETAIL SALES PERFORMANCE", color="white", fontsize=23,
         fontweight="bold", va="center")
fig.text(0.028, 0.921, "Online retail order book, December 2009 - December 2011   |   "
         "public dataset: UCI Online Retail II (CC BY 4.0)",
         color="#c9d6ea", fontsize=10.5, va="center")
fig.text(0.972, 0.938, "Data analysis portfolio project", color="#c9d6ea",
         fontsize=10, ha="right", va="center")

cards = [
    ("Revenue analysed", f"GBP {kpis['revenue']/1e6:,.1f}m"),
    ("Orders", f"{kpis['orders']:,}"),
    ("Identified customers", f"{kpis['customers']:,}"),
    ("Average order value", f"GBP {kpis['avg_order_value']:,.0f}"),
    ("Returns rate", f"{kpis['return_rate']*100:.1f}%"),
]
left, width, gap = 0.028, 0.18, 0.009
for i, (label, value) in enumerate(cards):
    x = left + i * (width + gap)
    fig.add_artist(Rectangle((x, 0.782), width, 0.09, transform=fig.transFigure,
                             facecolor="#f2f6fb", edgecolor="#d7e2f0"))
    fig.text(x + 0.012, 0.853, label.upper(), color=GREY, fontsize=8.2, va="center")
    fig.text(x + 0.012, 0.807, value, color=NAVY, fontsize=16.5, fontweight="bold", va="center")

gs = fig.add_gridspec(4, 2, left=0.085, right=0.678, top=0.755, bottom=0.075,
                      height_ratios=[1.15, 1, 1, 0.85], hspace=0.85, wspace=0.46)

ax = fig.add_subplot(gs[0, :])
ax.plot(monthly["month"], monthly["revenue"] / 1e6, color=BLUE, linewidth=2)
ax.fill_between(monthly["month"], monthly["revenue"] / 1e6, color=LIGHT, alpha=0.45)
ax.set_title("Monthly revenue: steady growth with a November-December peak")
ax.set_ylabel("GBP millions")
ax.margins(x=0.01)

ax = fig.add_subplot(gs[1, 0])
c = countries.head(8).iloc[::-1]
ax.barh(c["country"], c["revenue"] / 1e6, color=BLUE)
ax.set_title("Revenue by market (top 8)")
ax.set_xlabel("GBP millions")
ax.set_xlim(0, (c["revenue"].max() / 1e6) * 1.2)
for y, (v, s) in enumerate(zip(c["revenue"] / 1e6, c["share"])):
    ax.text(v, y, f" {s*100:.1f}%", va="center", fontsize=7.5, color=GREY)

ax = fig.add_subplot(gs[1, 1])
p = products.head(8).iloc[::-1]
ax.barh([d[:26].title() for d in p["description"]], p["revenue"] / 1e3, color=ORANGE)
ax.set_xlim(0, p["revenue"].max() / 1e3 * 1.05)
ax.set_title("Best-selling products by revenue")
ax.set_xlabel("GBP thousands")

ax = fig.add_subplot(gs[2, 0])
ax.bar(hist["bin_left"], hist["count"], width=45, color=LIGHT, edgecolor=BLUE, linewidth=0.3)
ax.axvline(kpis["avg_order_value"], color=ORANGE, linestyle="--", linewidth=1.6)
ax.set_title("Order value distribution (orders below GBP 3,000)")
ax.set_xlabel("Order value (GBP)")
ax.set_ylabel("Orders")
ax.text(kpis["avg_order_value"] * 1.08, hist["count"].max() * 0.86,
        f"mean GBP {kpis['avg_order_value']:,.0f}", color=ORANGE, fontsize=7.5)

ax = fig.add_subplot(gs[2, 1])
vals = [segment.loc["One-time buyers", "revenue_share"] * 100,
        segment.loc["Repeat buyers", "revenue_share"] * 100]
ax.bar(["One-time\nbuyers", "Repeat\nbuyers"], vals, color=[LIGHT, NAVY], width=0.55)
ax.set_title("Repeat buyers carry the revenue")
ax.set_ylabel("% of revenue")
ax.set_ylim(0, 132)
for i, v in enumerate(vals):
    cust = [segment.loc["One-time buyers", "customer_share"],
            segment.loc["Repeat buyers", "customer_share"]][i] * 100
    ax.text(i, v + 4, f"{v:.0f}% of revenue\n{cust:.0f}% of customers",
            ha="center", fontsize=7.8, color=GREY)

ax = fig.add_subplot(gs[3, :])
names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
colors = [ORANGE if m in (11, 12) else BLUE for m in season["month_no"]]
ax.bar([names[i - 1] for i in season["month_no"]], season["avg_revenue"] / 1e6, color=colors)
ax.set_title("Average revenue by calendar month: Q4 is the trading peak")
ax.set_ylabel("GBP millions")

# right-hand insight panel
fig.add_artist(Rectangle((0.712, 0.075), 0.26, 0.68, transform=fig.transFigure,
                         facecolor="#f7f9fc", edgecolor="#dbe4f0"))
fig.text(0.727, 0.727, "WHAT THE NUMBERS SAY", color=NAVY, fontsize=11.5,
         fontweight="bold", va="center")
notes = [
    ("85.7% UK",
     "The home market dominates. Ireland,\nthe Netherlands and Germany are\n"
     "the next three markets and the\nrealistic growth targets."),
    ("96.8% repeat",
     "Almost all revenue comes from\ncustomers who order more than\n"
     "once, so retention beats\nacquisition volume here."),
    ("7.1% returned",
     "Returned and cancelled lines are\na material cost that deserves a\n"
     "monthly review, not a year-end\nreconciliation."),
    ("Weekday only",
     "No weekend trading and no orders\nbefore 07:00: this is a business\n"
     "customer pattern, so staffing and\ncampaigns follow weekdays."),
    ("GBP 509 average",
     "Half of all orders sit below\nGBP 303, while the top 10% run\n"
     "past GBP 925. A small set of\nlarge accounts drives the total."),
]
y = 0.685
for head, text in notes:
    fig.text(0.727, y, head, color=ORANGE, fontsize=10, fontweight="bold", va="top")
    fig.text(0.727, y - 0.028, text, color="#333333", fontsize=8.6, va="top",
             linespacing=1.45)
    y -= 0.128

fig.text(0.028, 0.028, "Source: UCI Machine Learning Repository, Online Retail II "
         "(CC BY 4.0). Code, charts and wording are original. Figures describe a public "
         "dataset, not any employer's results.", color=GREY, fontsize=8)

fig.savefig("dashboard/retail_sales_dashboard.png", facecolor="white")
print("saved dashboard/retail_sales_dashboard.png")
