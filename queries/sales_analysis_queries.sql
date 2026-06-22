-- ============================================================
-- Sales Performance Dashboard — SQL Query Library
-- Dataset : Superstore Sales (superstore_sales.csv)
-- Engine  : SQLite / DuckDB / PostgreSQL compatible
-- Author  : Sales Analytics Team
-- ============================================================


-- ─────────────────────────────────────────────────────────────
-- 0.  TABLE DEFINITION  (SQLite / DuckDB)
-- ─────────────────────────────────────────────────────────────
/*
CREATE TABLE IF NOT EXISTS sales (
    row_id        INTEGER PRIMARY KEY,
    order_id      TEXT,
    order_date    DATE,
    ship_date     DATE,
    ship_mode     TEXT,
    customer_id   TEXT,
    customer_name TEXT,
    segment       TEXT,
    country       TEXT,
    city          TEXT,
    state         TEXT,
    postal_code   TEXT,
    region        TEXT,
    product_id    TEXT,
    category      TEXT,
    sub_category  TEXT,
    product_name  TEXT,
    brand         TEXT,
    sales         REAL,
    quantity      INTEGER,
    discount      REAL,
    profit        REAL,
    shipping_cost REAL
);
*/


-- ═══════════════════════════════════════════════════════════════
-- SECTION 1 ▸  KPI OVERVIEW
-- ═══════════════════════════════════════════════════════════════

-- Q1.1  Overall KPIs
SELECT
    COUNT(DISTINCT order_id)                          AS total_orders,
    COUNT(DISTINCT customer_id)                       AS unique_customers,
    ROUND(SUM(sales),          2)                     AS total_revenue,
    ROUND(SUM(profit),         2)                     AS total_profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)              AS profit_margin_pct,
    ROUND(AVG(sales),          2)                     AS avg_order_value,
    ROUND(SUM(quantity),       0)                     AS units_sold,
    ROUND(AVG(discount)*100,   2)                     AS avg_discount_pct
FROM sales;


-- Q1.2  KPIs by Year (YoY comparison)
SELECT
    strftime('%Y', order_date)                        AS year,
    COUNT(DISTINCT order_id)                          AS orders,
    ROUND(SUM(sales),   2)                            AS revenue,
    ROUND(SUM(profit),  2)                            AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)              AS margin_pct,
    ROUND(AVG(sales),   2)                            AS avg_order_value
FROM sales
GROUP BY 1
ORDER BY 1;


-- Q1.3  YoY Growth Rate
WITH yearly AS (
    SELECT
        strftime('%Y', order_date)  AS yr,
        SUM(sales)                  AS revenue,
        SUM(profit)                 AS profit
    FROM sales
    GROUP BY 1
)
SELECT
    yr,
    ROUND(revenue, 2)                                                   AS revenue,
    ROUND(profit,  2)                                                   AS profit,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY yr)) /
          LAG(revenue) OVER (ORDER BY yr) * 100, 2)                     AS revenue_growth_pct,
    ROUND((profit  - LAG(profit)  OVER (ORDER BY yr)) /
          LAG(profit)  OVER (ORDER BY yr) * 100, 2)                     AS profit_growth_pct
FROM yearly
ORDER BY 1;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 2 ▸  TIME-SERIES ANALYSIS
-- ═══════════════════════════════════════════════════════════════

-- Q2.1  Monthly Revenue & Profit Trend
SELECT
    strftime('%Y-%m', order_date)   AS year_month,
    strftime('%Y',    order_date)   AS year,
    CAST(strftime('%m', order_date) AS INTEGER) AS month,
    COUNT(DISTINCT order_id)        AS orders,
    ROUND(SUM(sales),  2)           AS revenue,
    ROUND(SUM(profit), 2)           AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2) AS margin_pct
FROM sales
GROUP BY 1,2,3
ORDER BY 1;


-- Q2.2  Quarterly Sales Breakdown
SELECT
    strftime('%Y', order_date)                         AS year,
    'Q' || CAST((CAST(strftime('%m', order_date) AS INTEGER)+2)/3 AS TEXT) AS quarter,
    ROUND(SUM(sales),  2)                              AS revenue,
    ROUND(SUM(profit), 2)                              AS profit,
    COUNT(DISTINCT order_id)                           AS orders
FROM sales
GROUP BY 1,2
ORDER BY 1, quarter;


-- Q2.3  Day-of-Week Sales Pattern
SELECT
    CASE CAST(strftime('%w', order_date) AS INTEGER)
        WHEN 0 THEN 'Sunday'    WHEN 1 THEN 'Monday'
        WHEN 2 THEN 'Tuesday'   WHEN 3 THEN 'Wednesday'
        WHEN 4 THEN 'Thursday'  WHEN 5 THEN 'Friday'
        WHEN 6 THEN 'Saturday'
    END                                                AS day_of_week,
    CAST(strftime('%w', order_date) AS INTEGER)        AS dow_num,
    COUNT(DISTINCT order_id)                           AS orders,
    ROUND(SUM(sales),  2)                              AS revenue,
    ROUND(AVG(sales),  2)                              AS avg_revenue
FROM sales
GROUP BY dow_num
ORDER BY dow_num;


-- Q2.4  Rolling 3-Month Average Revenue
WITH monthly AS (
    SELECT
        strftime('%Y-%m', order_date) AS ym,
        SUM(sales)                    AS revenue
    FROM sales
    GROUP BY 1
)
SELECT
    ym,
    ROUND(revenue, 2)                                               AS revenue,
    ROUND(AVG(revenue) OVER (ORDER BY ym ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_avg
FROM monthly
ORDER BY ym;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 3 ▸  PRODUCT & CATEGORY ANALYSIS
-- ═══════════════════════════════════════════════════════════════

-- Q3.1  Revenue & Profit by Category
SELECT
    category,
    COUNT(DISTINCT order_id)                          AS orders,
    SUM(quantity)                                     AS units_sold,
    ROUND(SUM(sales),   2)                            AS revenue,
    ROUND(SUM(profit),  2)                            AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)              AS margin_pct,
    ROUND(SUM(sales)/SUM(SUM(sales)) OVER ()*100, 2)  AS revenue_share_pct
FROM sales
GROUP BY 1
ORDER BY revenue DESC;


-- Q3.2  Sub-Category Deep Dive
SELECT
    category,
    sub_category,
    COUNT(DISTINCT order_id)                          AS orders,
    SUM(quantity)                                     AS units_sold,
    ROUND(SUM(sales),   2)                            AS revenue,
    ROUND(SUM(profit),  2)                            AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)              AS margin_pct,
    ROUND(AVG(discount)*100, 2)                       AS avg_discount_pct
FROM sales
GROUP BY 1,2
ORDER BY revenue DESC;


-- Q3.3  Top 15 Products by Revenue
SELECT
    product_name,
    brand,
    category,
    sub_category,
    COUNT(DISTINCT order_id)                          AS orders,
    SUM(quantity)                                     AS units_sold,
    ROUND(SUM(sales),   2)                            AS revenue,
    ROUND(SUM(profit),  2)                            AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)              AS margin_pct
FROM sales
GROUP BY 1,2,3,4
ORDER BY revenue DESC
LIMIT 15;


-- Q3.4  Bottom 10 Products by Profit (Loss Leaders)
SELECT
    product_name,
    brand,
    category,
    ROUND(SUM(sales),  2)   AS revenue,
    ROUND(SUM(profit), 2)   AS profit,
    ROUND(AVG(discount)*100,2) AS avg_discount_pct
FROM sales
GROUP BY 1,2,3
ORDER BY profit ASC
LIMIT 10;


-- Q3.5  Brand Performance
SELECT
    brand,
    category,
    COUNT(DISTINCT order_id)          AS orders,
    SUM(quantity)                     AS units,
    ROUND(SUM(sales),  2)             AS revenue,
    ROUND(SUM(profit), 2)             AS profit,
    ROUND(SUM(profit)/SUM(sales)*100,2) AS margin_pct
FROM sales
GROUP BY 1,2
ORDER BY revenue DESC;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 4 ▸  REGIONAL & GEO ANALYSIS
-- ═══════════════════════════════════════════════════════════════

-- Q4.1  Performance by Region
SELECT
    region,
    COUNT(DISTINCT order_id)                         AS orders,
    COUNT(DISTINCT customer_id)                      AS customers,
    ROUND(SUM(sales),   2)                           AS revenue,
    ROUND(SUM(profit),  2)                           AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)             AS margin_pct,
    ROUND(AVG(sales),   2)                           AS avg_order_value
FROM sales
GROUP BY 1
ORDER BY revenue DESC;


-- Q4.2  Top 15 States by Revenue
SELECT
    state,
    region,
    COUNT(DISTINCT order_id)                         AS orders,
    ROUND(SUM(sales),  2)                            AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)             AS margin_pct
FROM sales
GROUP BY 1,2
ORDER BY revenue DESC
LIMIT 15;


-- Q4.3  Top 10 Cities by Revenue
SELECT
    city,
    state,
    region,
    COUNT(DISTINCT order_id)   AS orders,
    ROUND(SUM(sales),  2)      AS revenue,
    ROUND(SUM(profit), 2)      AS profit
FROM sales
GROUP BY 1,2,3
ORDER BY revenue DESC
LIMIT 10;


-- Q4.4  Region × Category Matrix
SELECT
    region,
    category,
    ROUND(SUM(sales),  2)  AS revenue,
    ROUND(SUM(profit), 2)  AS profit
FROM sales
GROUP BY 1,2
ORDER BY 1, revenue DESC;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 5 ▸  CUSTOMER ANALYSIS
-- ═══════════════════════════════════════════════════════════════

-- Q5.1  Customer Segment KPIs
SELECT
    segment,
    COUNT(DISTINCT customer_id)                      AS customers,
    COUNT(DISTINCT order_id)                         AS orders,
    ROUND(SUM(sales),   2)                           AS revenue,
    ROUND(SUM(profit),  2)                           AS profit,
    ROUND(AVG(sales),   2)                           AS avg_order_value,
    ROUND(SUM(profit)/SUM(sales)*100, 2)             AS margin_pct
FROM sales
GROUP BY 1
ORDER BY revenue DESC;


-- Q5.2  Top 20 Customers by Revenue
SELECT
    customer_id,
    customer_name,
    segment,
    region,
    COUNT(DISTINCT order_id)                         AS orders,
    ROUND(SUM(sales),  2)                            AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(AVG(sales),  2)                            AS avg_order_value
FROM sales
GROUP BY 1,2,3,4
ORDER BY revenue DESC
LIMIT 20;


-- Q5.3  Customer Purchase Frequency Buckets
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM sales
    GROUP BY 1
)
SELECT
    CASE
        WHEN order_count = 1              THEN '1 Order (One-time)'
        WHEN order_count BETWEEN 2 AND 3  THEN '2–3 Orders'
        WHEN order_count BETWEEN 4 AND 6  THEN '4–6 Orders'
        ELSE '7+ Orders (Loyal)'
    END                         AS frequency_bucket,
    COUNT(*)                    AS customers,
    ROUND(AVG(order_count),1)   AS avg_orders
FROM customer_orders
GROUP BY 1
ORDER BY MIN(order_count);


-- Q5.4  RFM Segmentation (Recency, Frequency, Monetary)
WITH rfm_base AS (
    SELECT
        customer_id,
        customer_name,
        MAX(order_date)                       AS last_order_date,
        JULIANDAY('2025-01-01') - JULIANDAY(MAX(order_date)) AS recency_days,
        COUNT(DISTINCT order_id)              AS frequency,
        ROUND(SUM(sales), 2)                  AS monetary
    FROM sales
    GROUP BY 1,2
),
rfm_scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days  ASC)  AS r_score,
        NTILE(5) OVER (ORDER BY frequency     DESC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary      DESC) AS m_score
    FROM rfm_base
)
SELECT
    customer_id,
    customer_name,
    ROUND(recency_days, 0)  AS recency_days,
    frequency,
    monetary,
    r_score, f_score, m_score,
    (r_score + f_score + m_score)   AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4  THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3                   THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2                   THEN 'New Customers'
        WHEN r_score <= 2 AND f_score >= 3                   THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2                   THEN 'Lost Customers'
        ELSE 'Potential Loyalists'
    END                             AS rfm_segment
FROM rfm_scored
ORDER BY rfm_total DESC;


-- Q5.5  Average Basket Size by Segment & Category
SELECT
    segment,
    category,
    ROUND(AVG(order_revenue), 2)  AS avg_basket_size,
    COUNT(*)                      AS orders
FROM (
    SELECT
        order_id, segment, category,
        SUM(sales) AS order_revenue
    FROM sales
    GROUP BY 1,2,3
)
GROUP BY 1,2
ORDER BY 1, avg_basket_size DESC;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 6 ▸  SHIPPING & OPERATIONS
-- ═══════════════════════════════════════════════════════════════

-- Q6.1  Shipping Mode Distribution & Profitability
SELECT
    ship_mode,
    COUNT(DISTINCT order_id)                         AS orders,
    ROUND(SUM(shipping_cost), 2)                     AS total_shipping_cost,
    ROUND(SUM(sales),         2)                     AS revenue,
    ROUND(SUM(profit),        2)                     AS profit,
    ROUND(AVG(JULIANDAY(ship_date) - JULIANDAY(order_date)), 1) AS avg_ship_days
FROM sales
GROUP BY 1
ORDER BY orders DESC;


-- Q6.2  On-Time Shipping Analysis by Mode
SELECT
    ship_mode,
    COUNT(*)                                        AS total_orders,
    SUM(CASE WHEN JULIANDAY(ship_date)-JULIANDAY(order_date) <=
        CASE ship_mode
            WHEN 'Same Day'       THEN 1
            WHEN 'First Class'    THEN 2
            WHEN 'Second Class'   THEN 4
            ELSE 6
        END THEN 1 ELSE 0 END)                      AS on_time,
    ROUND(SUM(CASE WHEN JULIANDAY(ship_date)-JULIANDAY(order_date) <=
        CASE ship_mode
            WHEN 'Same Day'       THEN 1
            WHEN 'First Class'    THEN 2
            WHEN 'Second Class'   THEN 4
            ELSE 6
        END THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100, 1) AS on_time_pct
FROM sales
GROUP BY 1
ORDER BY on_time_pct DESC;


-- Q6.3  Shipping Cost as % of Revenue by Category
SELECT
    category,
    ROUND(SUM(sales),          2)  AS revenue,
    ROUND(SUM(shipping_cost),  2)  AS shipping_cost,
    ROUND(SUM(shipping_cost)/SUM(sales)*100, 2) AS shipping_cost_pct
FROM sales
GROUP BY 1
ORDER BY shipping_cost_pct DESC;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 7 ▸  DISCOUNT IMPACT ANALYSIS
-- ═══════════════════════════════════════════════════════════════

-- Q7.1  Profit vs Discount Level
SELECT
    ROUND(discount*100, 0)         AS discount_pct,
    COUNT(*)                       AS line_items,
    ROUND(SUM(sales),   2)         AS revenue,
    ROUND(SUM(profit),  2)         AS profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2) AS margin_pct,
    ROUND(AVG(sales),   2)         AS avg_sale
FROM sales
GROUP BY 1
ORDER BY 1;


-- Q7.2  Discount Impact by Category
SELECT
    category,
    ROUND(AVG(discount)*100, 2)          AS avg_discount_pct,
    ROUND(SUM(CASE WHEN discount=0   THEN profit ELSE 0 END)/
          NULLIF(SUM(CASE WHEN discount=0 THEN sales ELSE 0 END),0)*100,2)  AS margin_no_discount,
    ROUND(SUM(CASE WHEN discount>0   THEN profit ELSE 0 END)/
          NULLIF(SUM(CASE WHEN discount>0 THEN sales ELSE 0 END),0)*100,2)  AS margin_with_discount
FROM sales
GROUP BY 1
ORDER BY avg_discount_pct DESC;


-- Q7.3  High-Discount Orders (≥30%) — Loss Detection
SELECT
    order_id,
    customer_name,
    product_name,
    category,
    ROUND(discount*100,0)   AS discount_pct,
    ROUND(sales,  2)        AS sales,
    ROUND(profit, 2)        AS profit,
    ROUND(profit/sales*100,2) AS margin_pct
FROM sales
WHERE discount >= 0.30
ORDER BY profit ASC
LIMIT 25;


-- ═══════════════════════════════════════════════════════════════
-- SECTION 8 ▸  ADVANCED ANALYTICS
-- ═══════════════════════════════════════════════════════════════

-- Q8.1  Month-over-Month Revenue Growth
WITH monthly AS (
    SELECT
        strftime('%Y-%m', order_date) AS ym,
        SUM(sales)                    AS revenue
    FROM sales
    GROUP BY 1
)
SELECT
    ym,
    ROUND(revenue, 2) AS revenue,
    ROUND(revenue - LAG(revenue) OVER (ORDER BY ym), 2) AS mom_change,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY ym)) /
          LAG(revenue) OVER (ORDER BY ym) * 100, 2)     AS mom_growth_pct
FROM monthly
ORDER BY ym;


-- Q8.2  Cumulative Revenue by Year
SELECT
    strftime('%Y-%m', order_date)       AS ym,
    strftime('%Y',    order_date)       AS year,
    ROUND(SUM(sales), 2)                AS monthly_revenue,
    ROUND(SUM(SUM(sales)) OVER (
        PARTITION BY strftime('%Y', order_date)
        ORDER BY strftime('%Y-%m', order_date)
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2)                               AS cumulative_ytd
FROM sales
GROUP BY 1,2
ORDER BY 1;


-- Q8.3  Pareto Analysis (80/20 Rule on Customers)
WITH customer_rev AS (
    SELECT
        customer_id,
        customer_name,
        ROUND(SUM(sales), 2) AS revenue
    FROM sales
    GROUP BY 1,2
    ORDER BY revenue DESC
),
ranked AS (
    SELECT *,
        ROW_NUMBER() OVER (ORDER BY revenue DESC)            AS rank,
        ROUND(SUM(revenue) OVER (ORDER BY revenue DESC ROWS
            BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) /
            SUM(revenue) OVER () * 100, 2)                   AS cumulative_pct
    FROM customer_rev
)
SELECT * FROM ranked
WHERE cumulative_pct <= 80
ORDER BY rank;


-- Q8.4  Cohort Revenue (First-Order Year)
WITH first_order AS (
    SELECT customer_id, MIN(strftime('%Y', order_date)) AS cohort_year
    FROM sales GROUP BY 1
)
SELECT
    f.cohort_year,
    strftime('%Y', s.order_date)    AS order_year,
    COUNT(DISTINCT s.customer_id)  AS active_customers,
    ROUND(SUM(s.sales), 2)         AS revenue
FROM sales s
JOIN first_order f USING (customer_id)
GROUP BY 1,2
ORDER BY 1,2;


-- Q8.5  Profit Margin Quartile Distribution
WITH product_margin AS (
    SELECT
        product_name,
        category,
        ROUND(SUM(profit)/SUM(sales)*100,2) AS margin_pct
    FROM sales
    GROUP BY 1,2
)
SELECT
    CASE
        WHEN margin_pct < 0            THEN 'Negative (<0%)'
        WHEN margin_pct BETWEEN 0  AND 9.9  THEN 'Low (0–10%)'
        WHEN margin_pct BETWEEN 10 AND 19.9 THEN 'Medium (10–20%)'
        WHEN margin_pct BETWEEN 20 AND 29.9 THEN 'Good (20–30%)'
        ELSE 'Excellent (30%+)'
    END                  AS margin_bucket,
    COUNT(*)             AS products,
    ROUND(AVG(margin_pct),2) AS avg_margin
FROM product_margin
GROUP BY 1
ORDER BY MIN(margin_pct);
