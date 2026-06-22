# 📊 Sales Performance Dashboard — Business Insights Report

> **Dataset:** Superstore Sales (5,000 orders | 2021–2024)  
> **Scope:** Revenue, Profitability, Customer Behaviour, Product Mix, Regional Performance  
> **Prepared by:** Sales Analytics Team  
> **Last Updated:** 2025

---

## Executive Summary

The Superstore recorded **$5.1M in total revenue** and **$537K in profit** (10.5% margin) across 5,000 orders from 800 unique customers over four years (2021–2024). Revenue has grown year-over-year, but margin pressure from discounting and high shipping costs in certain categories remain key strategic concerns.

---

## 1. Revenue & Growth Trends

### Findings
- **Consistent YoY Growth:** Revenue grew steadily from 2021 to 2024, with 2024 representing the strongest year.
- **Seasonality:** Q4 (Oct–Dec) consistently generates the highest revenue — holiday and budget-flush cycles drive spending spikes.
- **Q1 Dip:** Every year shows a revenue trough in January/February, recovering through spring.

### Business Insight
> **Seasonal promotions should be concentrated in Q3 (pre-holiday)** to maximise Q4 conversion. Q1 slowdowns present an opportunity for loyalty campaigns and clearance offers to maintain cash flow.

---

## 2. Category Performance

| Category         | Revenue Share | Margin | Insight |
|-----------------|--------------|--------|---------|
| Technology      | ~45%         | ~12%   | Highest volume but margin compressed by discounts |
| Furniture       | ~30%         | ~8%    | Lowest margins; heavy items drive shipping cost |
| Office Supplies | ~25%         | ~18%   | Best margin; high-frequency repeat purchases |

### Business Insight
> **Office Supplies punch above their weight on profitability.** Increasing share of wallet in this category (subscription bundles, bulk order incentives) would improve overall margins without heavy investment. Furniture pricing and discount policies need urgent review — several sub-categories operate at near-zero or negative margins.

---

## 3. Sub-Category Deep Dive

**Top Performers (Revenue):**
- Phones, Computers, Chairs — highest absolute revenue contributors.

**Margin Leaders:**
- Paper, Binders, Fasteners — 20–45% margins.

**Margin Laggards:**
- Certain Furniture sub-categories show margins below 5%, especially when discounts ≥20% are applied.

### Business Insight
> **Chairs and Tables generate strong revenue but thin margins.** A pricing audit on Furniture promotions is recommended. Consider minimum margin thresholds in the discount approval workflow.

---

## 4. Regional Analysis

| Region  | Revenue  | Margin | Key State |
|---------|---------|--------|-----------|
| West    | Highest | ~11%   | California |
| East    | 2nd     | ~11%   | New York   |
| Central | 3rd     | ~10%   | Texas      |
| South   | Lowest  | ~10%   | Florida    |

### Business Insight
> **The West and East coasts drive ~60% of revenue.** Central and South regions are underpenetrated relative to population. Targeted campaigns in Texas, Florida, and Georgia — high-growth markets — could shift the revenue mix and reduce geographic concentration risk.

---

## 5. Customer Segmentation

### Segment Breakdown
| Segment      | Revenue Share | AOV    | Margin |
|-------------|--------------|--------|--------|
| Consumer     | ~50%         | ~$950  | ~10%   |
| Corporate    | ~30%         | ~$1,100| ~11%   |
| Home Office  | ~20%         | ~$1,050| ~10%   |

### Business Insight
> **Corporate customers deliver the highest Average Order Value and slightly better margins.** A B2B growth strategy — dedicated account management, volume discounts with margin floors, and corporate procurement integrations — would have outsized revenue impact.

---

## 6. RFM Customer Analysis

The RFM model segments 800 customers across six tiers:

| Segment           | Typical Behaviour              | Recommended Action                    |
|-------------------|-------------------------------|---------------------------------------|
| Champions         | Buy often, recently, big       | Loyalty rewards, early access          |
| Loyal             | Buy often, not recently        | Win-back campaigns, exclusive offers   |
| New Customers     | Bought recently, few orders    | Onboarding sequence, cross-sell        |
| Potential Loyalists | Moderate recency/frequency   | Nurture with personalised offers       |
| At Risk           | Used to buy, gone quiet        | Re-engagement email flow               |
| Lost              | Long dormant, high value       | Survey + high-value reactivation offer |

### Business Insight
> **Champions and Loyal customers likely represent the top 20% driving ~80% of revenue (Pareto principle applies).** Prioritising retention of these segments is more cost-effective than equivalent new customer acquisition spend. RFM scoring should feed into CRM automation.

---

## 7. Discount Impact Analysis

| Discount Level | Revenue | Avg Margin |
|---------------|---------|-----------|
| 0%            | Highest | ~15%+     |
| 10%           | High    | ~10%      |
| 20%           | Medium  | ~5%       |
| 30%+          | Lower   | Negative  |

### Business Insight
> **Discounts above 20% consistently produce negative or near-zero profit margins.** Approximately 10% of orders carry discounts ≥30% — these are loss-making transactions. A discount governance policy with tiered approval thresholds would recover significant margin. The data shows that orders with 0% discount generate the strongest AOV and margin simultaneously, suggesting discounting is not always driving incremental volume.

---

## 8. Shipping & Operations

| Mode           | Share | Avg Ship Days | Profitability |
|---------------|-------|--------------|---------------|
| Standard Class | ~55%  | ~5 days      | Best          |
| Second Class   | ~20%  | ~3 days      | Good          |
| First Class    | ~15%  | ~2 days      | Moderate      |
| Same Day       | ~10%  | 0–1 days     | Thinnest      |

### Business Insight
> **Same Day shipping is heavily used in high-cost markets and erodes profit margins.** Nudging customers toward Standard or Second Class via small incentives (e.g., free gift wrap for Standard) would reduce shipping cost as a % of revenue. Shipping cost as a percentage of sales is highest in Furniture — freight optimisation or vendor renegotiation could improve unit economics here.

---

## 9. Key Risks Identified

| Risk | Evidence | Severity |
|------|---------|---------|
| Discount Leakage | 10%+ orders at ≥30% discount, negative margin | 🔴 High |
| Furniture Margin Erosion | Sub-5% margins in multiple sub-categories | 🔴 High |
| Geographic Concentration | West + East = ~60% revenue | 🟡 Medium |
| Customer Churn | "At Risk" + "Lost" segments visible in RFM | 🟡 Medium |
| Q1 Revenue Dip | Seasonal trough every January | 🟢 Low |

---

## 10. Strategic Recommendations

1. **Implement Discount Guardrails** — Set minimum margin floors (e.g., 8%) in the order management system; require manager approval for any discount >20%.

2. **Double Down on Office Supplies** — Create subscription/auto-replenishment offerings for Paper, Binders, and Fasteners to grow the highest-margin category.

3. **Build a Corporate Sales Motion** — Corporate segment has the highest AOV and margin; assign dedicated account executives to top 50 corporate customers.

4. **Launch Regional Expansion in South & Central** — Texas, Florida, Georgia, and Illinois are high-population, underpenetrated markets with growth headroom.

5. **Activate RFM-Based CRM Flows** — Use Champions for referral programs; deploy automated win-back sequences for At Risk and Lost segments.

6. **Shipping Mode Optimisation** — Default to Standard Class for non-urgent orders; consider a "Save $X by choosing Standard" prompt at checkout.

7. **Furniture Pricing Audit** — Review cost structure and pricing for Chairs and Tables; consider dropping loss-making SKUs or renegotiating supplier contracts.

---

## Appendix: Methodology

- **Data Source:** Superstore Sales Dataset (Kaggle-style, 5,000 orders)
- **Analysis Tools:** Python (pandas, numpy, matplotlib), SQL (SQLite/DuckDB)
- **RFM Scoring:** Quintile-based (1–5 scale), snapshot date = day after last order
- **Margin Calculation:** `Profit / Sales × 100`
- **Charts Generated:** 12 visualisations covering all key dimensions

---

*This report was generated automatically by the Sales Performance Dashboard pipeline.*  
*For methodology queries, refer to `queries/sales_analysis_queries.sql` and `dashboard/sales_dashboard.py`.*
