-- ============================================================
-- QUERY 2: Promotion ROI Analysis
-- Use: Chanel demand planning, IBM strategy consulting interviews
-- Key insight: Does promo lift justify free-case cost?
-- ============================================================

SELECT
    o.Promo_ID,
    p.Promo_Name,
    p.Buy_Qty,
    p.Free_Qty,
    p.Discount_Pct,
    COUNT(DISTINCT o.Order_ID)                              AS Orders_With_Promo,
    SUM(o.Qty_Ordered_Cases)                                AS Paid_Cases,
    SUM(o.Free_Cases)                                       AS Free_Cases_Given,
    ROUND(SUM(o.Free_Cases)
        / NULLIF(SUM(o.Qty_Ordered_Cases), 0) * 100, 2)    AS Free_Case_Rate_Pct,
    ROUND(SUM(o.Gross_Revenue), 2)                          AS Total_Revenue,
    ROUND(SUM(o.Promo_Free_Case_Cost), 2)                   AS Total_Promo_Cost,
    ROUND(SUM(o.Gross_Profit), 2)                           AS Total_Gross_Profit,
    ROUND(AVG(o.Gross_Margin_Pct), 2)                       AS Avg_Margin_Pct,
    -- Promo ROI = Incremental profit vs promo investment
    ROUND(
        (SUM(o.Gross_Profit) - SUM(o.Promo_Free_Case_Cost))
        / NULLIF(SUM(o.Promo_Free_Case_Cost), 0) * 100, 2
    )                                                       AS Promo_ROI_Pct
FROM fact_orders o
LEFT JOIN dim_promotions p ON o.Promo_ID = p.Promo_ID
GROUP BY o.Promo_ID, p.Promo_Name, p.Buy_Qty, p.Free_Qty, p.Discount_Pct
ORDER BY Avg_Margin_Pct DESC;


-- ============================================================
-- QUERY 3: Channel Performance Comparison
-- Use: UOB banking analytics, Accenture BA
-- ============================================================

SELECT
    o.Channel_ID,
    c.Channel_Name,
    c.Credit_Days,
    COUNT(DISTINCT o.Customer_ID)           AS Unique_Customers,
    COUNT(DISTINCT o.Order_ID)              AS Total_Orders,
    ROUND(AVG(o.Qty_Ordered_Cases), 1)      AS Avg_Order_Size,
    ROUND(SUM(o.Gross_Revenue), 2)          AS Total_Revenue,
    ROUND(SUM(o.Gross_Profit), 2)           AS Total_Gross_Profit,
    ROUND(AVG(o.Gross_Margin_Pct), 2)       AS Avg_Margin_Pct,
    ROUND(SUM(o.Promo_Free_Case_Cost), 2)   AS Total_Promo_Investment
FROM fact_orders o
LEFT JOIN dim_channels c ON o.Channel_ID = c.Channel_ID
GROUP BY o.Channel_ID, c.Channel_Name, c.Credit_Days
ORDER BY Total_Gross_Profit DESC;
