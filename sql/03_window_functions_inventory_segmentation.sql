-- ============================================================
-- QUERY 4: Monthly Sales Trends with Window Functions
-- Use: Demonstrates advanced SQL for ALL BA interviews
-- Concepts: LAG, SUM OVER, ROW_NUMBER
-- ============================================================

WITH monthly_sku AS (
    SELECT
        Year_Month,
        SKU_ID,
        SUM(Qty_Ordered_Cases)  AS Cases_Sold,
        ROUND(SUM(Gross_Revenue), 2)    AS Revenue,
        ROUND(SUM(Gross_Profit), 2)     AS Gross_Profit,
        ROUND(AVG(Gross_Margin_Pct), 2) AS Avg_Margin
    FROM fact_orders
    GROUP BY Year_Month, SKU_ID
),
with_lag AS (
    SELECT
        Year_Month,
        SKU_ID,
        Cases_Sold,
        Revenue,
        Gross_Profit,
        Avg_Margin,
        -- Previous month for MoM comparison
        LAG(Cases_Sold, 1) OVER (PARTITION BY SKU_ID ORDER BY Year_Month)   AS Prev_Month_Cases,
        LAG(Revenue, 1) OVER (PARTITION BY SKU_ID ORDER BY Year_Month)      AS Prev_Month_Revenue,
        -- Rolling 3-month sum (for demand forecasting baseline)
        SUM(Cases_Sold) OVER (
            PARTITION BY SKU_ID
            ORDER BY Year_Month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        )                                                                    AS Rolling_3M_Cases,
        -- Cumulative YTD
        SUM(Revenue) OVER (
            PARTITION BY SKU_ID, SUBSTR(Year_Month, 1, 4)
            ORDER BY Year_Month
        )                                                                    AS YTD_Revenue,
        -- Rank SKU each month by cases sold
        ROW_NUMBER() OVER (PARTITION BY Year_Month ORDER BY Cases_Sold DESC) AS SKU_Rank_This_Month
    FROM monthly_sku
)
SELECT
    Year_Month,
    SKU_ID,
    Cases_Sold,
    Revenue,
    Gross_Profit,
    Avg_Margin,
    Prev_Month_Cases,
    ROUND(
        (Cases_Sold - Prev_Month_Cases)
        / NULLIF(Prev_Month_Cases, 0) * 100, 2
    )                               AS MoM_Growth_Pct,
    Rolling_3M_Cases,
    ROUND(Rolling_3M_Cases / 3.0, 1) AS Rolling_3M_Avg,  -- Use as simple forecast
    YTD_Revenue,
    SKU_Rank_This_Month
FROM with_lag
ORDER BY Year_Month, SKU_Rank_This_Month;


-- ============================================================
-- QUERY 5: Inventory Health — Overstock / Understock Flag
-- Use: Chanel supply planning, IBM enterprise transformation
-- ============================================================

SELECT
    i.SKU_ID,
    s.SKU_Name,
    i.Year_Month,
    i.Opening_Stock_Cases,
    i.Closing_Stock_Cases,
    i.Reorder_Point,
    i.Lead_Time_Days,
    -- Implied monthly demand = Opening - Closing (simplified)
    (i.Opening_Stock_Cases - i.Closing_Stock_Cases)            AS Implied_Monthly_Demand,
    -- Days of Stock = Closing / (Demand / 30)
    CASE
        WHEN (i.Opening_Stock_Cases - i.Closing_Stock_Cases) = 0 THEN NULL
        ELSE ROUND(
            i.Closing_Stock_Cases
            / ((i.Opening_Stock_Cases - i.Closing_Stock_Cases) / 30.0), 1
        )
    END                                                         AS Days_Of_Stock,
    -- Risk classification
    CASE
        WHEN i.Closing_Stock_Cases < i.Reorder_Point           THEN 'UNDERSTOCK ⚠️'
        WHEN i.Closing_Stock_Cases > i.Opening_Stock_Cases * 0.8 THEN 'OVERSTOCK 🔴'
        ELSE 'HEALTHY ✅'
    END                                                         AS Inventory_Status,
    -- Suggested reorder quantity (simple EOQ approximation)
    CASE
        WHEN i.Closing_Stock_Cases < i.Reorder_Point
        THEN i.Reorder_Point * 2 - i.Closing_Stock_Cases
        ELSE 0
    END                                                         AS Suggested_Reorder_Qty
FROM fact_inventory i
LEFT JOIN dim_skus s ON i.SKU_ID = s.SKU_ID
ORDER BY i.Year_Month, Inventory_Status;


-- ============================================================
-- QUERY 6: Customer Segmentation (RFM-style)
-- Use: UOB banking, Accenture customer analytics
-- ============================================================

WITH customer_metrics AS (
    SELECT
        o.Customer_ID,
        c.Channel_Name,
        c2.Region,
        COUNT(DISTINCT o.Order_ID)          AS Frequency,
        SUM(o.Qty_Ordered_Cases)            AS Total_Cases,
        ROUND(SUM(o.Gross_Revenue), 2)      AS Total_Revenue,
        ROUND(AVG(o.Gross_Margin_Pct), 2)   AS Avg_Margin,
        MIN(o.Order_Date)                   AS First_Order,
        MAX(o.Order_Date)                   AS Last_Order
    FROM fact_orders o
    LEFT JOIN dim_channels c    ON o.Channel_ID = c.Channel_ID
    LEFT JOIN dim_customers c2  ON o.Customer_ID = c2.Customer_ID
    GROUP BY o.Customer_ID, c.Channel_Name, c2.Region
)
SELECT
    *,
    -- Segment by revenue
    CASE
        WHEN Total_Revenue >= 100000 THEN 'A - Key Account'
        WHEN Total_Revenue >= 50000  THEN 'B - Growth Account'
        WHEN Total_Revenue >= 20000  THEN 'C - Standard'
        ELSE                              'D - At Risk'
    END AS Customer_Segment
FROM customer_metrics
ORDER BY Total_Revenue DESC;
