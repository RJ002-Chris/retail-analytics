-- ============================================================
-- QUERY 1: Revenue & Profit by SKU (with Promo Breakdown)
-- Use: Accenture BA interviews, NTT Data analytics questions
-- ============================================================

SELECT
    o.SKU_ID,
    s.SKU_Name,
    s.Size_CC,
    COUNT(DISTINCT o.Order_ID)                          AS Total_Orders,
    SUM(o.Qty_Ordered_Cases)                            AS Total_Cases_Ordered,
    SUM(o.Free_Cases)                                   AS Total_Free_Cases,
    SUM(o.Total_Cases_Delivered)                        AS Total_Cases_Delivered,
    ROUND(SUM(o.Gross_Revenue), 2)                      AS Total_Revenue,
    ROUND(SUM(o.COGS), 2)                               AS Total_COGS,
    ROUND(SUM(o.Promo_Free_Case_Cost), 2)               AS Total_Promo_Cost,
    ROUND(SUM(o.Gross_Profit), 2)                       AS Total_Gross_Profit,
    ROUND(AVG(o.Gross_Margin_Pct), 2)                   AS Avg_Gross_Margin_Pct,
    ROUND(SUM(o.Promo_Free_Case_Cost)
          / NULLIF(SUM(o.Gross_Revenue), 0) * 100, 2)   AS Promo_Cost_As_Pct_Revenue
FROM fact_orders o
LEFT JOIN dim_skus s ON o.SKU_ID = s.SKU_ID
GROUP BY o.SKU_ID, s.SKU_Name, s.Size_CC
ORDER BY Total_Gross_Profit DESC;
