# 🏪 Retail Demand & Promotion Optimization

> **End-to-end business analytics portfolio project** simulating a real-world BA/Strategy consulting engagement for a retail beverage company.

---

## 🎯 Business Problem

A retail beverage company with 5 SKUs, 4 sales channels, and multiple active promotions needs answers to:

1. **Which promotions actually increase profit** — or are they eroding margin?
2. **Which SKUs are overstocked or understocked** — and what's the reorder logic?
3. **Can we forecast next month's demand** — by SKU, by channel?
4. **Where is profit leaking** — by channel, region, and customer segment?

---

## 🧰 Tools & Technologies

| Layer | Tool | Purpose |
|---|---|---|
| Data Generation | Python (Pandas, NumPy) | Synthetic data with realistic seasonality |
| Data Cleaning | Power Query / Pandas | ETL pipeline, transformations |
| Analysis | SQL (PostgreSQL / SQLite) | Aggregations, window functions, segmentation |
| Forecasting | Python (Scikit-learn) | Linear regression demand model |
| Visualization | Matplotlib / Power BI | Dashboard, charts |
| Presentation | PowerPoint | Strategy consulting deck |

---

## 📁 Project Structure

```
retail-analytics-portfolio/
│
├── data/
│   ├── raw/                    # Source tables (star schema)
│   │   ├── fact_orders.csv         ← 2,500 order transactions
│   │   ├── fact_inventory.csv      ← Monthly stock levels per SKU
│   │   ├── dim_skus.csv            ← Product master
│   │   ├── dim_promotions.csv      ← Promotion configurations
│   │   ├── dim_channels.csv        ← Sales channel definitions
│   │   └── dim_customers.csv       ← Customer + channel mapping
│   │
│   └── cleaned/                # Analytical outputs
│       ├── monthly_sku_performance.csv
│       ├── promo_roi_analysis.csv
│       ├── demand_forecast.csv
│       ├── inventory_health.csv
│       └── analytics_dashboard.png
│
├── sql/
│   ├── 01_revenue_by_sku.sql           ← Profitability by product
│   ├── 02_promo_roi_and_channels.sql   ← Promo ROI + channel comparison
│   └── 03_window_functions_inventory_segmentation.sql  ← Advanced SQL
│
├── python/
│   └── analysis.py             ← Full analysis + forecasting + viz
│
├── dashboard/                  ← Power BI .pbix file (Week 3)
├── deck/                       ← Strategy presentation (Week 4)
├── docs/
│   └── DATA_DICTIONARY.md      ← Schema documentation
│
└── generate_data.py            ← Reproducible data generator
```

---

## 📊 Data Model (Star Schema)

```
                    ┌─────────────────┐
                    │   dim_skus      │
                    │  (5 products)   │
                    └────────┬────────┘
                             │
┌──────────────┐    ┌────────┴────────┐    ┌──────────────────┐
│ dim_channels │────│  fact_orders    │────│  dim_promotions  │
│ (4 channels) │    │  (2,500 rows)   │    │  (5 promo types) │
└──────────────┘    └────────┬────────┘    └──────────────────┘
                             │
                    ┌────────┴────────┐
                    │ dim_customers   │    ┌──────────────────┐
                    │ (60 customers)  │    │ fact_inventory   │
                    └─────────────────┘    │ (120 records)    │
                                           └──────────────────┘
```

---

## 🔍 Key SQL Concepts Demonstrated

```sql
-- Window Functions
LAG(Cases_Sold, 1) OVER (PARTITION BY SKU_ID ORDER BY Year_Month)

-- Rolling Aggregation
SUM(Cases_Sold) OVER (
    PARTITION BY SKU_ID
    ORDER BY Year_Month
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
)

-- CASE WHEN classification
CASE
    WHEN Closing_Stock < Reorder_Point THEN 'UNDERSTOCK'
    WHEN Closing_Stock > Opening_Stock * 0.8 THEN 'OVERSTOCK'
    ELSE 'HEALTHY'
END

-- Promo ROI calculation
ROUND(
    (SUM(Gross_Profit) - SUM(Promo_Free_Case_Cost))
    / NULLIF(SUM(Promo_Free_Case_Cost), 0) * 100, 2
) AS Promo_ROI_Pct
```

---

## 🔮 Demand Forecasting Model

**Approach:** Linear Regression with autoregressive lag features

**Features:**
- `Lag1`, `Lag2`, `Lag3` — previous 3 months of cases sold
- `Month_Num` — captures seasonal demand patterns

**Results by SKU:**

| SKU | MAPE | Forecast (Next Month) |
|---|---|---|
| 300CC Standard | ~23% | ~722 cases |
| 300CC Premium | ~17% | ~680 cases |
| 650CC Standard | ~22% | ~490 cases |
| 650CC Premium | ~19% | ~569 cases |
| 1000CC Standard | ~22% | ~617 cases |

> **Interview talking point:** *"I built a demand forecasting model using linear regression with lag features and monthly seasonality. The model achieves ~21% MAPE, which for a simple baseline without external signals is a reasonable starting point before integrating promotional calendars."*

---

## 📦 Inventory Health Framework

```
Reorder Point = Safety Stock + (Avg Daily Demand × Lead Time Days)
Days of Stock = Closing Stock ÷ (Monthly Demand ÷ 30)

Status Logic:
  UNDERSTOCK  →  Closing Stock < Reorder Point
  OVERSTOCK   →  Closing Stock > 80% of Opening Stock
  HEALTHY     →  Everything else
```

---

## 💡 Key Business Findings

1. **Promo ROI:** Free-case promotions (12+1, 20+2) show 430–455% ROI vs. baseline — but discount promos erode margin by 3–8 pp
2. **Channel Mix:** Van Sales shows highest margins due to zero credit days; Modern Trade trades margin for volume
3. **Seasonality:** Peak demand in Q2–Q3 (months 5–8), with ~35% uplift vs. January baseline
4. **Inventory:** ~78% of SKU-months show overstock signals — opportunity to reduce working capital

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install pandas numpy matplotlib scikit-learn

# 2. Generate dataset
python generate_data.py

# 3. Run full analysis
python python/analysis.py

# 4. Explore SQL queries in your preferred SQL tool
#    Load data/raw/*.csv into SQLite, DBeaver, or BigQuery
```

---

## 🎤 Interview Elevator Pitch

> *"I built an end-to-end analytics project simulating a retail demand and promotion optimization system. I designed a star schema data model, wrote SQL window functions to compute rolling MoM growth and customer segmentation, used linear regression to forecast SKU-level demand, and built visualizations to support executive decision-making on promotion ROI and inventory reorder strategy."*

---

## 📅 Build Timeline

| Week | Focus | Deliverable |
|---|---|---|
| 1 | Data Engineering | Star schema, raw CSVs, ETL pipeline |
| 2 | Analytics + Forecasting | SQL queries, Python model, cleaned outputs |
| 3 | Dashboard | Power BI 3-page dashboard |
| 4 | Strategy Deck | 10-slide consulting-style presentation |

---

*Built as a portfolio project targeting Business Analyst, Strategy Consulting, and Supply Chain roles.*
