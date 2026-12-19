"""Retail sales analysis - UCI Online Retail II (CC BY 4.0).

Answers six practical questions a retail analyst would ask of a two-year
order book, writes tidy result tables to outputs/ and one PNG per chart to
charts/. All code is original; the data is public and cited in the README.

Run:  python analysis.py --data-dir data --out-dir outputs
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PALETTE = ["#1f4e79", "#2e75b6", "#8faadc", "#c55a11", "#f4b183", "#548235"]
plt.rcParams.update({
    "figure.dpi": 130,
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.titleweight": "bold",
    "axes.edgecolor": "#bbbbbb",
    "axes.labelcolor": "#333333",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#e6e6e6",
    "grid.linewidth": 0.7,
})


def load(data_dir: str) -> pd.DataFrame:
    frames = []
    for name in ("retail_0.csv", "retail_1.csv"):
        path = os.path.join(data_dir, name)
        if not os.path.exists(path):
            raise SystemExit(f"missing {path}; run prepare_data.py first")
        frames.append(pd.read_csv(path))
    df = pd.concat(frames, ignore_index=True)
    df.columns = [c.strip() for c in df.columns]
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate", "StockCode"])
    df["Invoice"] = df["Invoice"].astype(str).str.strip()
    df["Description"] = df["Description"].fillna("").str.strip()
    df["Country"] = df["Country"].fillna("Unknown").str.strip()
    df["is_return"] = df["Invoice"].str.upper().str.startswith("C") | (df["Quantity"] < 0)
    df["line_value"] = df["Quantity"] * df["Price"]
    return df


NON_PRODUCT_CODES = {"POST", "D", "M", "DOT", "C2", "S", "B", "BANK CHARGES",
                     "AMAZONFEE", "CRUK", "PADS", "SP1002"}
NON_PRODUCT_WORDS = ("manual", "postage", "carriage", "discount", "bank charges",
                     "amazon fee", "adjust", "damaged", "found", "missing", "sample")


def drop_non_product_lines(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove postage, manual adjustments, discounts and stock write-offs so the
    product and market rankings describe merchandise only."""
    code_ok = ~frame["StockCode"].str.upper().isin(NON_PRODUCT_CODES)
    text = frame["Description"].str.lower()
    word_ok = ~text.apply(lambda s: any(w in s for w in NON_PRODUCT_WORDS))
    return frame[code_ok & word_ok]


def analyse(df: pd.DataFrame, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    sales = drop_non_product_lines(df[~df["is_return"] & (df["Price"] > 0) & (df["Quantity"] > 0)].copy())
    returns = df[df["is_return"] & (df["Price"] > 0)].copy()

    sales["month"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    monthly = sales.groupby("month")["line_value"].sum().reset_index()
    monthly.columns = ["month", "revenue"]

    orders = sales.groupby("Invoice").agg(value=("line_value", "sum"),
                                          customer=("Customer ID", "first"),
                                          country=("Country", "first"))
    revenue = sales["line_value"].sum()
    return_value = returns["line_value"].abs().sum()

    countries = (sales.groupby("Country")["line_value"].sum()
                 .sort_values(ascending=False).reset_index())
    countries.columns = ["country", "revenue"]
    countries["share"] = countries["revenue"] / revenue

    products = (sales.groupby(["StockCode", "Description"])["line_value"].sum()
                .sort_values(ascending=False).head(15).reset_index())
    products.columns = ["stock_code", "description", "revenue"]

    units = (sales.groupby(["StockCode", "Description"])["Quantity"].sum()
             .sort_values(ascending=False).head(15).reset_index())
    units.columns = ["stock_code", "description", "units"]

    known = orders.dropna(subset=["customer"])
    per_customer = known.groupby("customer").agg(orders=("value", "size"),
                                                 revenue=("value", "sum"))
    one_off = per_customer[per_customer["orders"] == 1]
    repeat = per_customer[per_customer["orders"] > 1]
    segment = pd.DataFrame({
        "segment": ["One-time buyers", "Repeat buyers"],
        "customers": [len(one_off), len(repeat)],
        "revenue": [one_off["revenue"].sum(), repeat["revenue"].sum()],
    })
    segment["customer_share"] = segment["customers"] / segment["customers"].sum()
    segment["revenue_share"] = segment["revenue"] / segment["revenue"].sum()

    ov = orders["value"].clip(lower=0.01)
    order_stats = {
        "orders": int(len(orders)),
        "mean": float(ov.mean()),
        "median": float(ov.median()),
        "p90": float(ov.quantile(0.90)),
        "p99": float(ov.quantile(0.99)),
        "over_1000_share": float((ov > 1000).mean()),
    }

    season = (sales.assign(month_no=sales["InvoiceDate"].dt.month)
              .groupby("month_no")["line_value"].sum().div(sales["InvoiceDate"].dt.year.nunique())
              .reset_index())
    season.columns = ["month_no", "avg_revenue"]

    weekday = (sales.assign(dow=sales["InvoiceDate"].dt.day_name())
               .groupby("dow")["line_value"].sum().reset_index())
    order_dow = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday["dow"] = pd.Categorical(weekday["dow"], order_dow, ordered=True)
    weekday = weekday.sort_values("dow")

    kpis = {
        "revenue": float(revenue),
        "orders": int(len(orders)),
        "customers": int(known["customer"].nunique()),
        "avg_order_value": float(revenue / len(orders)),
        "return_value": float(return_value),
        "return_rate": float(return_value / (revenue + return_value)),
        "countries": int(sales["Country"].nunique()),
        "products": int(sales["StockCode"].nunique()),
        "period_start": str(sales["InvoiceDate"].min().date()),
        "period_end": str(sales["InvoiceDate"].max().date()),
        "uk_share": float(countries.loc[countries["country"] == "United Kingdom", "share"].iloc[0]),
        "repeat_revenue_share": float(segment.loc[segment["segment"] == "Repeat buyers", "revenue_share"].iloc[0]),
        "repeat_customer_share": float(segment.loc[segment["segment"] == "Repeat buyers", "customer_share"].iloc[0]),
        "orders_over_1000_share": order_stats["over_1000_share"],
        "peak_month": int(season.loc[season["avg_revenue"].idxmax(), "month_no"]),
        "top_country_non_uk": countries[countries["country"] != "United Kingdom"]["country"].iloc[0],
    }

    monthly.to_csv(os.path.join(out_dir, "monthly_revenue.csv"), index=False)
    countries.to_csv(os.path.join(out_dir, "revenue_by_country.csv"), index=False)
    products.to_csv(os.path.join(out_dir, "top_products_revenue.csv"), index=False)
    units.to_csv(os.path.join(out_dir, "top_products_units.csv"), index=False)
    segment.to_csv(os.path.join(out_dir, "customer_segments.csv"), index=False)
    season.to_csv(os.path.join(out_dir, "seasonality.csv"), index=False)
    weekday.to_csv(os.path.join(out_dir, "weekday_revenue.csv"), index=False)
    edges = list(range(0, 3001, 50))
    counts = pd.cut(ov[ov < 3000], bins=edges, right=False).value_counts().sort_index()
    pd.DataFrame({"bin_left": edges[:-1], "count": counts.values.astype(int)}
                 ).to_csv(os.path.join(out_dir, "order_value_hist.csv"), index=False)
    with open(os.path.join(out_dir, "kpis.json"), "w") as fh:
        json.dump({"kpis": kpis, "order_value": order_stats}, fh, indent=2)

    return {"kpis": kpis, "monthly": monthly, "countries": countries,
            "products": products, "units": units, "segment": segment,
            "season": season, "weekday": weekday, "orders": ov, "order_stats": order_stats}


def charts(res: dict, chart_dir: str) -> None:
    os.makedirs(chart_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 3.4))
    m = res["monthly"]
    ax.plot(m["month"], m["revenue"] / 1e6, color=PALETTE[0], linewidth=1.8)
    ax.fill_between(m["month"], m["revenue"] / 1e6, color=PALETTE[2], alpha=0.35)
    ax.set_title("Monthly revenue, December 2009 - December 2011")
    ax.set_ylabel("Revenue (GBP millions)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/monthly_revenue.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    c = res["countries"].head(10).iloc[::-1]
    ax.barh(c["country"], c["revenue"] / 1e6, color=PALETTE[1])
    ax.set_title("Top 10 markets by revenue")
    ax.set_xlabel("Revenue (GBP millions)")
    for y, (val, share) in enumerate(zip(c["revenue"] / 1e6, c["share"])):
        ax.text(val, y, f" {share*100:.1f}%", va="center", fontsize=8, color="#444444")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/top_countries.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    p = res["products"].head(10).iloc[::-1]
    labels = [d[:34].title() for d in p["description"]]
    ax.barh(labels, p["revenue"] / 1e3, color=PALETTE[3])
    ax.set_title("Top 10 products by revenue")
    ax.set_xlabel("Revenue (GBP thousands)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/top_products.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ov = res["orders"]
    ax.hist(ov[ov < 3000], bins=60, color=PALETTE[1], edgecolor="white")
    ax.axvline(ov.median(), color=PALETTE[3], linestyle="--", linewidth=1.4)
    ax.set_title("Order value distribution (orders under GBP 3,000)")
    ax.set_xlabel("Order value (GBP)"); ax.set_ylabel("Orders")
    ax.text(ov.median() * 1.1, ax.get_ylim()[1] * 0.85,
            f"median GBP {ov.median():,.0f}", color=PALETTE[3], fontsize=8)
    fig.tight_layout(); fig.savefig(f"{chart_dir}/order_values.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 4))
    seg = res["segment"]
    bars = ax.bar(["One-time\nbuyers", "Repeat\nbuyers"],
                  seg["revenue_share"] * 100, color=[PALETTE[2], PALETTE[0]])
    for b, share, cust in zip(bars, seg["revenue_share"] * 100, seg["customer_share"] * 100):
        ax.text(b.get_x() + b.get_width() / 2, share + 1.5,
                f"{share:.0f}% of revenue\n({cust:.0f}% of customers)",
                ha="center", fontsize=8, color="#333333")
    ax.set_ylim(0, 100); ax.set_ylabel("% of revenue")
    ax.set_title("Revenue from repeat vs one-time buyers")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/repeat_vs_onetime.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    s = res["season"]
    names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    ax.bar([names[i-1] for i in s["month_no"]], s["avg_revenue"] / 1e6, color=PALETTE[1])
    ax.set_title("Average revenue by calendar month (seasonality)")
    ax.set_ylabel("Avg revenue (GBP m)")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/seasonality.png"); plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out-dir", default="outputs")
    ap.add_argument("--chart-dir", default="charts")
    args = ap.parse_args()

    df = load(args.data_dir)
    print(f"loaded {len(df):,} lines, {df['InvoiceDate'].min():%Y-%m-%d} to {df['InvoiceDate'].max():%Y-%m-%d}")
    res = analyse(df, args.out_dir)
    charts(res, args.chart_dir)
    print(json.dumps(res["kpis"], indent=2))
    print(json.dumps(res["order_stats"], indent=2))
    print(res["products"].head(10).to_string(index=False))
    print(res["countries"].head(8).to_string(index=False))


if __name__ == "__main__":
    main()
