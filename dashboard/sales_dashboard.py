"""
Sales Performance Dashboard
============================
Run this script to:
  1. Load the Superstore Sales dataset
  2. Execute all analytics
  3. Generate a multi-tab Excel report
  4. Save all charts as PNG

Usage:
    python dashboard/sales_dashboard.py
"""

import os, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

warnings.filterwarnings("ignore")
plt.rcParams.update({
    "figure.facecolor": "#F8F9FA",
    "axes.facecolor":   "#FFFFFF",
    "axes.grid":        True,
    "grid.color":       "#E0E0E0",
    "grid.linewidth":   0.6,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
})

# ── Palette ────────────────────────────────────────────────────
PAL = {
    "blue":   "#2563EB",
    "green":  "#16A34A",
    "orange": "#EA580C",
    "purple": "#7C3AED",
    "red":    "#DC2626",
    "teal":   "#0891B2",
    "gray":   "#6B7280",
}
CAT_COLORS = ["#2563EB","#16A34A","#EA580C","#7C3AED","#0891B2","#CA8A04","#DC2626"]

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE, "data", "superstore_sales.csv")
OUT_DIR   = os.path.join(BASE, "reports")
CHART_DIR = os.path.join(OUT_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)


# ══════════════════════════════════════════════════════════════
# 1.  LOAD & ENRICH
# ══════════════════════════════════════════════════════════════
def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date","Ship Date"])
    df.columns = [c.strip().lower().replace(" ","_").replace("-","_") for c in df.columns]
    df["year"]       = df["order_date"].dt.year
    df["month"]      = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["quarter"]    = "Q" + df["order_date"].dt.quarter.astype(str)
    df["ship_days"]  = (df["ship_date"] - df["order_date"]).dt.days
    df["profit_margin"] = df["profit"] / df["sales"].replace(0, np.nan)
    print(f"✅  Loaded {len(df):,} rows | {df['year'].min()}–{df['year'].max()}")
    return df


# ══════════════════════════════════════════════════════════════
# 2.  ANALYTICS FUNCTIONS
# ══════════════════════════════════════════════════════════════
def kpi_overview(df):
    return {
        "Total Orders":      df["order_id"].nunique(),
        "Unique Customers":  df["customer_id"].nunique(),
        "Total Revenue":     df["sales"].sum(),
        "Total Profit":      df["profit"].sum(),
        "Profit Margin %":   df["profit"].sum() / df["sales"].sum() * 100,
        "Avg Order Value":   df.groupby("order_id")["sales"].sum().mean(),
        "Units Sold":        df["quantity"].sum(),
        "Avg Discount %":    df["discount"].mean() * 100,
    }

def yoy_growth(df):
    yr = df.groupby("year").agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique"), customers=("customer_id","nunique")
    ).reset_index()
    yr["rev_growth"]  = yr["revenue"].pct_change() * 100
    yr["prof_growth"] = yr["profit"].pct_change()  * 100
    return yr

def monthly_trend(df):
    return df.groupby("year_month").agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique")
    ).reset_index().sort_values("year_month")

def category_perf(df):
    return df.groupby("category").agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique"), units=("quantity","sum")
    ).assign(margin=lambda x: x["profit"]/x["revenue"]*100).reset_index()

def subcategory_perf(df):
    return df.groupby(["category","sub_category"]).agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        units=("quantity","sum"), avg_discount=("discount","mean")
    ).assign(margin=lambda x: x["profit"]/x["revenue"]*100).reset_index()

def region_perf(df):
    return df.groupby("region").agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique"), customers=("customer_id","nunique")
    ).assign(margin=lambda x: x["profit"]/x["revenue"]*100).reset_index()

def state_perf(df):
    return df.groupby(["state","region"]).agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique")
    ).assign(margin=lambda x: x["profit"]/x["revenue"]*100).reset_index()

def segment_perf(df):
    return df.groupby("segment").agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique"), customers=("customer_id","nunique")
    ).assign(margin=lambda x: x["profit"]/x["revenue"]*100,
             aov=lambda x: x["revenue"]/x["orders"]).reset_index()

def top_customers(df, n=20):
    return df.groupby(["customer_id","customer_name","segment","region"]).agg(
        revenue=("sales","sum"), profit=("profit","sum"),
        orders=("order_id","nunique")
    ).sort_values("revenue", ascending=False).head(n).reset_index()

def rfm_analysis(df):
    snap = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby(["customer_id","customer_name"]).agg(
        last_order=("order_date","max"),
        frequency=("order_id","nunique"),
        monetary=("sales","sum")
    ).reset_index()
    rfm["recency"] = (snap - rfm["last_order"]).dt.days
    rfm["r"] = pd.qcut(rfm["recency"],  5, labels=[5,4,3,2,1]).astype(int)
    rfm["f"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["m"] = pd.qcut(rfm["monetary"],  5, labels=[1,2,3,4,5]).astype(int)
    rfm["rfm_score"] = rfm["r"] + rfm["f"] + rfm["m"]
    def seg(row):
        if row.r >= 4 and row.f >= 4 and row.m >= 4: return "Champions"
        if row.r >= 3 and row.f >= 3:                return "Loyal"
        if row.r >= 4 and row.f <= 2:                return "New Customers"
        if row.r <= 2 and row.f >= 3:                return "At Risk"
        if row.r <= 2 and row.f <= 2:                return "Lost"
        return "Potential Loyalists"
    rfm["segment"] = rfm.apply(seg, axis=1)
    return rfm

def discount_impact(df):
    df2 = df.copy()
    df2["disc_bucket"] = pd.cut(df2["discount"],
        bins=[-0.01,0,0.1,0.2,0.3,0.4,0.5,1.0],
        labels=["0%","10%","20%","30%","40%","50%",">50%"])
    return df2.groupby("disc_bucket", observed=True).agg(
        rows=("sales","count"), revenue=("sales","sum"),
        profit=("profit","sum"), avg_margin=("profit_margin","mean")
    ).reset_index()

def shipping_perf(df):
    return df.groupby("ship_mode").agg(
        orders=("order_id","nunique"),
        avg_ship_days=("ship_days","mean"),
        revenue=("sales","sum"), profit=("profit","sum"),
        shipping_cost=("shipping_cost","sum")
    ).reset_index()


# ══════════════════════════════════════════════════════════════
# 3.  CHARTS
# ══════════════════════════════════════════════════════════════
def fmt_k(x, _=None):
    if x >= 1e6: return f"${x/1e6:.1f}M"
    if x >= 1e3: return f"${x/1e3:.0f}K"
    return f"${x:.0f}"

def save(fig, name):
    p = os.path.join(CHART_DIR, f"{name}.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"   📊  Saved {name}.png")


def chart_monthly_trend(trend):
    fig, ax1 = plt.subplots(figsize=(14,5))
    ax2 = ax1.twinx()
    ax1.fill_between(range(len(trend)), trend["revenue"], alpha=0.2, color=PAL["blue"])
    ax1.plot(range(len(trend)), trend["revenue"], color=PAL["blue"], lw=2.5, label="Revenue")
    ax2.plot(range(len(trend)), trend["profit"],  color=PAL["green"], lw=2, ls="--", label="Profit")
    step = max(1, len(trend)//16)
    ax1.set_xticks(range(0, len(trend), step))
    ax1.set_xticklabels(trend["year_month"].iloc[::step], rotation=45, ha="right", fontsize=8)
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_k))
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_k))
    ax1.set_ylabel("Revenue", color=PAL["blue"])
    ax2.set_ylabel("Profit",  color=PAL["green"])
    ax1.set_title("Monthly Revenue & Profit Trend", fontsize=14, fontweight="bold")
    lines1, lbl1 = ax1.get_legend_handles_labels()
    lines2, lbl2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1+lines2, lbl1+lbl2, loc="upper left")
    save(fig, "01_monthly_trend")


def chart_yoy(yoy):
    fig, axes = plt.subplots(1,2, figsize=(13,5))
    years = yoy["year"].astype(str)
    axes[0].bar(years, yoy["revenue"]/1e6, color=PAL["blue"], alpha=0.85, label="Revenue")
    axes[0].bar(years, yoy["profit"]/1e6,  color=PAL["green"], alpha=0.85, label="Profit")
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}M"))
    axes[0].set_title("Year-over-Year Revenue vs Profit", fontweight="bold")
    axes[0].legend()

    growth = yoy["rev_growth"].dropna()
    colors = [PAL["green"] if v>=0 else PAL["red"] for v in growth]
    axes[1].bar(years[1:], growth, color=colors, alpha=0.85)
    axes[1].axhline(0, color="black", lw=0.8)
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{x:.1f}%"))
    axes[1].set_title("Year-over-Year Revenue Growth %", fontweight="bold")
    fig.tight_layout()
    save(fig, "02_yoy_growth")


def chart_category(cat):
    fig, axes = plt.subplots(1,3, figsize=(15,5))
    c = cat.sort_values("revenue", ascending=False)

    axes[0].barh(c["category"], c["revenue"]/1e6, color=CAT_COLORS[:len(c)], alpha=0.88)
    axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}M"))
    axes[0].set_title("Revenue by Category", fontweight="bold")
    axes[0].invert_yaxis()

    wedges,texts,autotexts = axes[1].pie(
        c["revenue"], labels=c["category"], autopct="%1.1f%%",
        colors=CAT_COLORS[:len(c)], startangle=140, pctdistance=0.8)
    [a.set_fontsize(9) for a in autotexts]
    axes[1].set_title("Revenue Share", fontweight="bold")

    axes[2].barh(c["category"], c["margin"], color=[PAL["green"] if m>0 else PAL["red"] for m in c["margin"]], alpha=0.88)
    axes[2].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{x:.1f}%"))
    axes[2].set_title("Profit Margin by Category", fontweight="bold")
    axes[2].invert_yaxis()

    fig.tight_layout()
    save(fig, "03_category_performance")


def chart_subcategory(sub):
    fig, ax = plt.subplots(figsize=(12,7))
    s = sub.sort_values("revenue", ascending=True).tail(15)
    colors = [PAL["green"] if m>0 else PAL["red"] for m in s["margin"]]
    bars = ax.barh(s["sub_category"], s["revenue"]/1e3, color=colors, alpha=0.85)
    for bar, m in zip(bars, s["margin"]):
        ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
                f" {m:.1f}%", va="center", fontsize=8, color=PAL["gray"])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))
    ax.set_title("Revenue by Sub-Category (margin labeled)", fontsize=13, fontweight="bold")
    handles = [mpatches.Patch(color=PAL["green"],label="Positive Margin"),
               mpatches.Patch(color=PAL["red"],  label="Negative Margin")]
    ax.legend(handles=handles, loc="lower right")
    fig.tight_layout()
    save(fig, "04_subcategory_revenue")


def chart_region(reg):
    fig, axes = plt.subplots(1,2, figsize=(12,5))
    r = reg.sort_values("revenue", ascending=False)
    x = np.arange(len(r))
    w = 0.35
    axes[0].bar(x-w/2, r["revenue"]/1e6, w, label="Revenue", color=PAL["blue"],  alpha=0.85)
    axes[0].bar(x+w/2, r["profit"]/1e6,  w, label="Profit",  color=PAL["green"], alpha=0.85)
    axes[0].set_xticks(x); axes[0].set_xticklabels(r["region"])
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}M"))
    axes[0].set_title("Revenue & Profit by Region", fontweight="bold")
    axes[0].legend()

    axes[1].bar(r["region"], r["margin"], color=CAT_COLORS[:len(r)], alpha=0.85)
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{x:.1f}%"))
    axes[1].set_title("Profit Margin by Region", fontweight="bold")
    fig.tight_layout()
    save(fig, "05_region_performance")


def chart_segment(seg):
    fig, axes = plt.subplots(1,3, figsize=(15,5))
    s = seg.sort_values("revenue", ascending=False)

    axes[0].bar(s["segment"], s["revenue"]/1e6, color=CAT_COLORS[:3], alpha=0.85)
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}M"))
    axes[0].set_title("Revenue by Segment", fontweight="bold")

    axes[1].bar(s["segment"], s["aov"], color=CAT_COLORS[:3], alpha=0.85)
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}"))
    axes[1].set_title("Avg Order Value by Segment", fontweight="bold")

    axes[2].bar(s["segment"], s["margin"], color=[PAL["green"] if m>0 else PAL["red"] for m in s["margin"]], alpha=0.85)
    axes[2].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{x:.1f}%"))
    axes[2].set_title("Profit Margin by Segment", fontweight="bold")

    fig.tight_layout()
    save(fig, "06_segment_performance")


def chart_top_customers(top):
    fig, ax = plt.subplots(figsize=(11,7))
    t = top.sort_values("revenue", ascending=True).tail(15)
    ax.barh(t["customer_name"], t["revenue"]/1e3, color=PAL["blue"], alpha=0.85)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))
    ax.set_title("Top 15 Customers by Revenue", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "07_top_customers")


def chart_rfm(rfm):
    counts = rfm["segment"].value_counts()
    fig, axes = plt.subplots(1,2, figsize=(13,5))
    colors = ["#2563EB","#16A34A","#EA580C","#7C3AED","#0891B2","#CA8A04"]
    axes[0].pie(counts, labels=counts.index, autopct="%1.1f%%",
                colors=colors[:len(counts)], startangle=140, pctdistance=0.8)
    axes[0].set_title("RFM Customer Segments", fontweight="bold")

    seg_rev = rfm.groupby("segment")["monetary"].sum().sort_values(ascending=False)
    axes[1].bar(seg_rev.index, seg_rev/1e3, color=colors[:len(seg_rev)], alpha=0.85)
    axes[1].set_xticklabels(seg_rev.index, rotation=30, ha="right")
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))
    axes[1].set_title("Revenue by RFM Segment", fontweight="bold")
    fig.tight_layout()
    save(fig, "08_rfm_segments")


def chart_discount(disc):
    fig, axes = plt.subplots(1,2, figsize=(13,5))
    axes[0].bar(disc["disc_bucket"].astype(str), disc["revenue"]/1e3,
                color=PAL["blue"], alpha=0.85)
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))
    axes[0].set_title("Revenue by Discount Level", fontweight="bold")
    axes[0].set_xlabel("Discount %")

    margin_pct = disc["avg_margin"] * 100
    colors = [PAL["green"] if m>0 else PAL["red"] for m in margin_pct]
    axes[1].bar(disc["disc_bucket"].astype(str), margin_pct, color=colors, alpha=0.85)
    axes[1].axhline(0, color="black", lw=0.8)
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{x:.1f}%"))
    axes[1].set_title("Avg Profit Margin by Discount Level", fontweight="bold")
    axes[1].set_xlabel("Discount %")
    fig.tight_layout()
    save(fig, "09_discount_impact")


def chart_shipping(ship):
    fig, axes = plt.subplots(1,2, figsize=(12,5))
    axes[0].bar(ship["ship_mode"], ship["orders"], color=CAT_COLORS[:4], alpha=0.85)
    axes[0].set_title("Orders by Shipping Mode", fontweight="bold")
    axes[0].set_xticklabels(ship["ship_mode"], rotation=20, ha="right")

    axes[1].bar(ship["ship_mode"], ship["avg_ship_days"], color=CAT_COLORS[:4], alpha=0.85)
    axes[1].set_title("Avg Ship Days by Mode", fontweight="bold")
    axes[1].set_xticklabels(ship["ship_mode"], rotation=20, ha="right")
    fig.tight_layout()
    save(fig, "10_shipping_performance")


def chart_quarterly_heatmap(df):
    piv = df.pivot_table(index="quarter", columns="year", values="sales", aggfunc="sum") / 1e3
    fig, ax = plt.subplots(figsize=(10,4))
    im = ax.imshow(piv.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns)
    ax.set_yticks(range(len(piv.index)));   ax.set_yticklabels(piv.index)
    for i in range(len(piv.index)):
        for j in range(len(piv.columns)):
            ax.text(j, i, f"${piv.values[i,j]:.0f}K",
                    ha="center", va="center", fontsize=8, color="white" if piv.values[i,j]>piv.values.max()*0.6 else "black")
    plt.colorbar(im, ax=ax, label="Revenue ($K)")
    ax.set_title("Quarterly Revenue Heatmap", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "11_quarterly_heatmap")


def chart_top_states(states):
    top = states.sort_values("revenue", ascending=True).tail(15)
    fig, ax = plt.subplots(figsize=(10,7))
    colors = [PAL["green"] if m>0 else PAL["red"] for m in top["margin"]]
    bars = ax.barh(top["state"], top["revenue"]/1e3, color=colors, alpha=0.85)
    for bar, m in zip(bars, top["margin"]):
        ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
                f" {m:.1f}%", va="center", fontsize=8)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))
    ax.set_title("Top 15 States by Revenue (margin labeled)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "12_top_states")


# ══════════════════════════════════════════════════════════════
# 4.  EXCEL REPORT
# ══════════════════════════════════════════════════════════════
def write_excel(df, kpis, yoy, trend, cat, sub, reg, states, seg, topcust, rfm, disc, ship):
    path = os.path.join(OUT_DIR, "Sales_Performance_Report.xlsx")
    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        wb   = writer.book
        hdr  = wb.add_format({"bold":True,"bg_color":"#1E3A5F","font_color":"#FFFFFF","border":1,"font_size":11})
        num  = wb.add_format({"num_format":"#,##0","border":1})
        cur  = wb.add_format({"num_format":"$#,##0.00","border":1})
        pct  = wb.add_format({"num_format":"0.00%","border":1})
        cell = wb.add_format({"border":1})

        # ── KPI Summary ──
        ws = wb.add_worksheet("KPI Summary")
        ws.set_column("A:A", 28); ws.set_column("B:B", 20)
        ws.write("A1","KPI",hdr); ws.write("B1","Value",hdr)
        for i,(k,v) in enumerate(kpis.items(), start=1):
            ws.write(i, 0, k, cell)
            if "Revenue" in k or "Profit" in k or "Value" in k:
                ws.write(i, 1, v, cur)
            elif "%" in k:
                ws.write(i, 1, v/100, pct)
            else:
                ws.write(i, 1, v, num)

        def sheet(name, frame, fmts=None):
            frame.to_excel(writer, sheet_name=name, index=False)
            ws2 = writer.sheets[name]
            for col_idx, col in enumerate(frame.columns):
                ws2.set_column(col_idx, col_idx, max(14, len(str(col))+4))
                ws2.write(0, col_idx, col, hdr)

        sheet("YoY Trend",        yoy)
        sheet("Monthly Trend",    trend)
        sheet("Category",         cat)
        sheet("Sub-Category",     sub)
        sheet("Region",           reg)
        sheet("State",            states)
        sheet("Segment",          seg)
        sheet("Top Customers",    topcust)
        sheet("RFM Analysis",     rfm[["customer_id","customer_name","recency","frequency","monetary","r","f","m","rfm_score","segment"]])
        sheet("Discount Impact",  disc)
        sheet("Shipping",         ship)
        sheet("Raw Data",         df)

    print(f"   📥  Excel report → {path}")
    return path


# ══════════════════════════════════════════════════════════════
# 5.  MAIN
# ══════════════════════════════════════════════════════════════
def main():
    print("\n🚀  Sales Performance Dashboard — Starting…\n")

    df   = load_data()
    kpis = kpi_overview(df)
    print("\n📌  KPI Overview:")
    for k,v in kpis.items():
        if "Revenue" in k or "Profit" in k or "Value" in k:
            print(f"    {k:<22}: ${v:,.2f}")
        elif "%" in k:
            print(f"    {k:<22}: {v:.2f}%")
        else:
            print(f"    {k:<22}: {v:,.0f}")

    print("\n📊  Generating charts…")
    yoy    = yoy_growth(df)
    trend  = monthly_trend(df)
    cat    = category_perf(df)
    sub    = subcategory_perf(df)
    reg    = region_perf(df)
    states = state_perf(df)
    seg    = segment_perf(df)
    topcust= top_customers(df)
    rfm    = rfm_analysis(df)
    disc   = discount_impact(df)
    ship   = shipping_perf(df)

    chart_monthly_trend(trend)
    chart_yoy(yoy)
    chart_category(cat)
    chart_subcategory(sub)
    chart_region(reg)
    chart_segment(seg)
    chart_top_customers(topcust)
    chart_rfm(rfm)
    chart_discount(disc)
    chart_shipping(ship)
    chart_quarterly_heatmap(df)
    chart_top_states(states)

    print("\n📥  Building Excel report…")
    write_excel(df, kpis, yoy, trend, cat, sub, reg, states, seg, topcust, rfm, disc, ship)

    print("\n✅  Dashboard complete!  All outputs in /reports/")


if __name__ == "__main__":
    main()
