# 📊 Sales Performance Dashboard

> **End-to-end data analytics project** — from raw data to SQL queries, Python visualisations, Excel report, and business insights.  

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![pandas](https://img.shields.io/badge/pandas-2.x-blue?logo=pandas)
![SQL](https://img.shields.io/badge/SQL-SQLite%20%2F%20DuckDB-lightgrey?logo=sqlite)
![Excel](https://img.shields.io/badge/Excel-Report-green?logo=microsoft-excel)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📁 Project Structure

```
sales_performance_dashboard/
│
├── data/
│   ├── superstore_sales.csv       
│   └── generate_data.py            
│
├── queries/
│   └── sales_analysis_queries.sql  
│
├── dashboard/
│   └── sales_dashboard.py          
│
├── reports/
│   ├── charts/                     
│   ├── Sales_Performance_Report.xlsx 
│   └── Business_Insights_Report.md 
│
├── notebooks/                      
├── requirements.txt
└── README.md
```

---

## 🗂️ Dataset Overview

**Source:** Inspired by the Kaggle "Sample - Superstore" dataset  
**File:** `data/superstore_sales.csv`

| Column         | Type    | Description                                |
|----------------|---------|--------------------------------------------|
| Row ID         | int     | Unique row identifier                      |
| Order ID       | string  | Order reference (e.g. CA-2022-001234)     |
| Order Date     | date    | Date order was placed                      |
| Ship Date      | date    | Date order was shipped                     |
| Ship Mode      | string  | Same Day / First Class / Second / Standard |
| Customer ID    | string  | Unique customer reference                  |
| Customer Name  | string  | Full name of customer                      |
| Segment        | string  | Consumer / Corporate / Home Office         |
| Country        | string  | United States                              |
| City           | string  | City of delivery                           |
| State          | string  | US State                                   |
| Postal Code    | string  | 5-digit ZIP code                           |
| Region         | string  | West / East / Central / South              |
| Product ID     | string  | Unique product reference                   |
| Category       | string  | Technology / Furniture / Office Supplies   |
| Sub-Category   | string  | e.g. Phones, Chairs, Paper                 |
| Product Name   | string  | Product description                        |
| Brand          | string  | Brand/manufacturer                         |
| Sales          | float   | Revenue from this line item ($)            |
| Quantity       | int     | Units ordered                              |
| Discount       | float   | Discount fraction (0.0 – 0.5)             |
| Profit         | float   | Profit from this line item ($)             |
| Shipping Cost  | int     | Shipping cost ($)                          |

**Scale:** 5,000 orders | 800 unique customers | 4 years (2021–2024)

---

## 🔍 SQL Queries — What's Covered

The file `queries/sales_analysis_queries.sql` contains **25+ production-quality queries** across 8 sections:

| Section | Queries |
|---------|---------|
| 1. KPI Overview         | Total revenue, profit, orders, YoY growth |
| 2. Time-Series Analysis | Monthly trend, quarterly, day-of-week, rolling averages |
| 3. Product & Category   | Category mix, sub-category deep dive, top/bottom products |
| 4. Regional & Geo       | Region, state, city rankings, region × category matrix |
| 5. Customer Analysis    | Segment KPIs, top customers, frequency buckets, RFM segmentation |
| 6. Shipping & Ops       | Mode distribution, on-time analysis, shipping cost % |
| 7. Discount Impact      | Margin vs discount level, category comparison, loss detection |
| 8. Advanced Analytics   | MoM growth, cumulative YTD, Pareto, cohort, margin quartiles |

**Compatible with:** SQLite · DuckDB · PostgreSQL · BigQuery (with minor date function tweaks)

### How to run the SQL queries

**Option A — DuckDB**
```bash
pip install duckdb
python -c "
import duckdb, pandas as pd
df = pd.read_csv('data/superstore_sales.csv', parse_dates=['Order Date','Ship Date'])
df.columns = [c.lower().replace(' ','_').replace('-','_') for c in df.columns]
con = duckdb.connect()
con.register('sales', df)
# paste any query from sales_analysis_queries.sql
result = con.execute('SELECT category, SUM(sales) AS revenue FROM sales GROUP BY 1 ORDER BY 2 DESC').df()
print(result)
"
```

**Option B — SQLite (built into Python)**
```python
import sqlite3, pandas as pd

df = pd.read_csv('data/superstore_sales.csv', parse_dates=['Order Date','Ship Date'])
df.columns = [c.lower().replace(' ','_').replace('-','_') for c in df.columns]

con = sqlite3.connect(':memory:')
df.to_sql('sales', con, index=False)

query = "SELECT category, ROUND(SUM(sales),2) AS revenue FROM sales GROUP BY 1 ORDER BY 2 DESC"
print(pd.read_sql(query, con))
```

---

## 📈 Python Dashboard — Charts Generated

Run the main dashboard script:

```bash
python dashboard/sales_dashboard.py
```

This generates **12 charts** saved to `reports/charts/` and one **multi-tab Excel report** at `reports/Sales_Performance_Report.xlsx`.

| # | Chart | Description |
|---|-------|-------------|
| 01 | Monthly Revenue & Profit Trend | Dual-axis line chart with fill |
| 02 | Year-over-Year Growth | Grouped bar + growth % bars |
| 03 | Category Performance | Revenue bars, pie share, margin bars |
| 04 | Sub-Category Revenue | Horizontal bar with margin labels |
| 05 | Region Performance | Grouped bar + margin bar |
| 06 | Segment Performance | Revenue, AOV, margin triptych |
| 07 | Top 15 Customers | Horizontal bar |
| 08 | RFM Segments | Pie distribution + revenue by segment |
| 09 | Discount Impact | Revenue by discount level + margin impact |
| 10 | Shipping Performance | Orders + avg ship days by mode |
| 11 | Quarterly Heatmap | Year × Quarter revenue heatmap |
| 12 | Top 15 States | Horizontal bar with margin labels |

---

## 📥 Excel Report — Tabs

`reports/Sales_Performance_Report.xlsx` contains **13 tabs**:

| Tab | Contents |
|-----|---------|
| KPI Summary | All headline KPIs in one place |
| YoY Trend | Year-by-year revenue/profit/orders |
| Monthly Trend | Month-by-month breakdown |
| Category | Revenue, profit, margin by category |
| Sub-Category | Granular product group analysis |
| Region | Four-region comparison |
| State | Top states ranked by revenue |
| Segment | Consumer vs Corporate vs Home Office |
| Top Customers | Top 20 customers by revenue |
| RFM Analysis | Full RFM scores + segment labels |
| Discount Impact | Revenue and margin by discount bucket |
| Shipping | Shipping mode performance |
| Raw Data | Full 5,000-row dataset |

---

## 💡 Business Insights Summary

Key findings from `reports/Business_Insights_Report.md`:

- 🔴 **Discount leakage**: 10%+ of orders at ≥30% discount are loss-making — margin guardrails needed
- 🟡 **Furniture margin pressure**: Several sub-categories operate near zero margin
- ✅ **Office Supplies**: Best margin category (18%+) — prime candidate for growth
- ✅ **Corporate segment**: Highest AOV and margin — B2B expansion opportunity
- 🗺️ **South & Central underpenetrated**: Growth markets with capacity
- 👥 **RFM "At Risk" cohort**: Reactivation campaigns could recover significant revenue

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/sales-performance-dashboard.git
cd sales-performance-dashboard
```

### 2. Create a virtual environment 
```bash
python -m venv venv
venv\Scripts\activate          
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the dashboard
```bash
python dashboard/sales_dashboard.py
```

### 5. Regenerate the dataset
```bash
python data/generate_data.py
```

---

## 📦 Requirements

```
pandas>=2.0
numpy>=1.24
matplotlib>=3.7
xlsxwriter>=3.1
openpyxl>=3.1
```

---

## 🛠️ Tech Stack

| Tool       | Purpose                         |
|------------|---------------------------------|
| Python 3.10+ | Data processing & visualisation |
| pandas     | Data wrangling                  |
| numpy      | Numerical computing             |
| matplotlib | Chart generation                |
| xlsxwriter | Excel report generation         |
| SQL (SQLite/DuckDB) | Analytical queries     |
| Excel      | Business report delivery        |

---

## 📚 Skills Demonstrated

This project covers the full Data Analyst workflow:

- ✅ **Data Collection & Generation** — Realistic synthetic dataset
- ✅ **Data Cleaning** — Column normalisation, type casting, derived fields
- ✅ **Exploratory Data Analysis (EDA)** — KPIs, distributions, trends
- ✅ **SQL Analytics** — Aggregations, window functions, CTEs, subqueries
- ✅ **Python Analytics** — pandas groupby, pivot tables, rolling averages
- ✅ **Data Visualisation** — 12 publication-quality matplotlib charts
- ✅ **RFM Segmentation** — Quantile-based customer scoring
- ✅ **Business Intelligence** — Excel multi-tab report with formatting
- ✅ **Storytelling** — Narrative insights report with recommendations
- ✅ **Project Structure** — Git-ready, modular, well-documented

---

