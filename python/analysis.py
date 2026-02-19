"""
=======================================================
Retail Demand & Promotion Optimization — Python Analysis
=======================================================
Week 2 Deliverable: Analytics + Demand Forecasting Model

Run this script to generate:
  - Promo ROI analysis
  - Demand forecast (Linear Regression)
  - Inventory risk flags
  - Visualizations (saved as PNG)

Interview talking points:
  "I built a demand forecasting model using linear regression
   on rolling 3-month averages, achieving ~X% MAPE. I then
   used those forecasts to flag inventory health by SKU."
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_percentage_error
import warnings
warnings.filterwarnings("ignore")

# ── Load Data ───────────────────────────────────────────────
orders    = pd.read_csv("data/raw/fact_orders.csv", parse_dates=["Order_Date"])
inventory = pd.read_csv("data/raw/fact_inventory.csv")
skus      = pd.read_csv("data/raw/dim_skus.csv")
promos    = pd.read_csv("data/raw/dim_promotions.csv")

print("✅ Data loaded successfully")
print(f"   Orders: {len(orders):,} rows | Inventory: {len(inventory):,} rows")

# ── 1. Monthly Aggregation ───────────────────────────────────
monthly = (
    orders
    .groupby(["Year_Month", "SKU_ID"])
    .agg(
        Cases_Sold=("Qty_Ordered_Cases", "sum"),
        Revenue=("Gross_Revenue", "sum"),
        Gross_Profit=("Gross_Profit", "sum"),
        Avg_Margin=("Gross_Margin_Pct", "mean"),
        Promo_Cost=("Promo_Free_Case_Cost", "sum"),
    )
    .reset_index()
    .sort_values(["SKU_ID", "Year_Month"])
)

# Rolling averages
monthly["Rolling_3M_Cases"] = (
    monthly.groupby("SKU_ID")["Cases_Sold"]
    .transform(lambda x: x.rolling(3, min_periods=1).mean())
)
monthly["MoM_Growth"] = (
    monthly.groupby("SKU_ID")["Cases_Sold"]
    .pct_change() * 100
)

# ── 2. Promo ROI Analysis ────────────────────────────────────
promo_perf = (
    orders
    .merge(promos, on="Promo_ID")
    .groupby(["Promo_ID", "Promo_Name"])
    .agg(
        Orders=("Order_ID", "count"),
        Paid_Cases=("Qty_Ordered_Cases", "sum"),
        Free_Cases=("Free_Cases", "sum"),
        Revenue=("Gross_Revenue", "sum"),
        Promo_Cost=("Promo_Free_Case_Cost", "sum"),
        Gross_Profit=("Gross_Profit", "sum"),
        Avg_Margin=("Gross_Margin_Pct", "mean"),
    )
    .reset_index()
)
promo_perf["Promo_ROI"] = (
    (promo_perf["Gross_Profit"] - promo_perf["Promo_Cost"])
    / promo_perf["Promo_Cost"].replace(0, np.nan) * 100
)
promo_perf["Free_Rate_Pct"] = (
    promo_perf["Free_Cases"] / promo_perf["Paid_Cases"] * 100
)

print("\n📊 PROMOTION ROI SUMMARY:")
print(promo_perf[["Promo_Name", "Orders", "Avg_Margin", "Promo_ROI"]]
      .to_string(index=False))

# ── 3. Demand Forecasting (Linear Regression) ───────────────
"""
Model: Cases_Sold ~ Lag1 + Lag2 + Lag3 + Month
Features:
  - Lag 1, 2, 3 months of cases sold (autoregression)
  - Month number (to capture seasonality)
"""

forecast_results = []
all_skus = monthly["SKU_ID"].unique()

for sku in all_skus:
    df = monthly[monthly["SKU_ID"] == sku].copy().reset_index(drop=True)
    df["Month_Num"] = pd.to_datetime(df["Year_Month"]).dt.month
    df["Lag1"] = df["Cases_Sold"].shift(1)
    df["Lag2"] = df["Cases_Sold"].shift(2)
    df["Lag3"] = df["Cases_Sold"].shift(3)
    df = df.dropna()

    if len(df) < 6:
        continue

    X = df[["Lag1", "Lag2", "Lag3", "Month_Num"]]
    y = df["Cases_Sold"]

    # Train on first 80%, test on last 20%
    split = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    mape = mean_absolute_percentage_error(y_test, y_pred) * 100

    # Forecast next month
    last_row = df.iloc[-1]
    next_month = int(last_row["Month_Num"]) % 12 + 1
    next_X = [[last_row["Cases_Sold"], last_row["Lag1"], last_row["Lag2"], next_month]]
    next_forecast = max(0, model.predict(next_X)[0])

    forecast_results.append({
        "SKU_ID": sku,
        "MAPE_Pct": round(mape, 2),
        "R2_Score": round(model.score(X_test, y_test), 3),
        "Next_Month_Forecast_Cases": round(next_forecast, 0),
        "Coef_Lag1": round(model.coef_[0], 4),
        "Coef_Seasonality": round(model.coef_[3], 4),
    })

forecast_df = pd.DataFrame(forecast_results).merge(
    skus[["SKU_ID", "SKU_Name"]], on="SKU_ID"
)
print("\n🔮 DEMAND FORECAST MODEL RESULTS:")
print(forecast_df[["SKU_Name", "MAPE_Pct", "R2_Score", "Next_Month_Forecast_Cases"]]
      .to_string(index=False))

# ── 4. Inventory Health ──────────────────────────────────────
inv = inventory.merge(skus[["SKU_ID", "SKU_Name", "Cost_Per_Case"]], on="SKU_ID")
inv["Implied_Demand"] = inv["Opening_Stock_Cases"] - inv["Closing_Stock_Cases"]
inv["Days_of_Stock"] = np.where(
    inv["Implied_Demand"] > 0,
    (inv["Closing_Stock_Cases"] / (inv["Implied_Demand"] / 30)).round(1),
    np.nan
)
inv["Status"] = np.select(
    [inv["Closing_Stock_Cases"] < inv["Reorder_Point"],
     inv["Closing_Stock_Cases"] > inv["Opening_Stock_Cases"] * 0.8],
    ["UNDERSTOCK", "OVERSTOCK"],
    default="HEALTHY"
)
inv["Suggested_Reorder"] = np.where(
    inv["Status"] == "UNDERSTOCK",
    (inv["Reorder_Point"] * 2 - inv["Closing_Stock_Cases"]).clip(lower=0),
    0
)

status_summary = inv["Status"].value_counts()
print(f"\n📦 INVENTORY STATUS: {status_summary.to_dict()}")

# ── 5. Visualizations ────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle("Retail Demand & Promotion Optimization — Analytics Dashboard",
             fontsize=14, fontweight="bold", y=1.01)

colors = ["#2563EB", "#16A34A", "#DC2626", "#D97706", "#7C3AED"]

# Chart 1: Revenue by SKU
sku_rev = (orders.groupby("SKU_ID")["Gross_Revenue"].sum()
           .reset_index().sort_values("Gross_Revenue", ascending=True))
sku_names = dict(zip(skus["SKU_ID"], skus["SKU_Name"].str.replace("Beverage ", "")))
sku_rev["SKU_Name"] = sku_rev["SKU_ID"].map(sku_names)
axes[0,0].barh(sku_rev["SKU_Name"], sku_rev["Gross_Revenue"] / 1e6,
               color=colors[:len(sku_rev)])
axes[0,0].set_title("Total Revenue by SKU (M)", fontweight="bold")
axes[0,0].set_xlabel("Revenue (Millions)")
axes[0,0].xaxis.set_major_formatter(mticker.FormatStrFormatter("%.1fM"))

# Chart 2: Promo Margin Comparison
promo_margin = promo_perf[promo_perf["Orders"] > 10].copy()
bars = axes[0,1].bar(promo_margin["Promo_Name"], promo_margin["Avg_Margin"],
                     color=["#DC2626" if m < 30 else "#16A34A"
                            for m in promo_margin["Avg_Margin"]])
axes[0,1].axhline(y=30, color="gray", linestyle="--", alpha=0.7, label="30% Target")
axes[0,1].set_title("Avg Gross Margin by Promotion", fontweight="bold")
axes[0,1].set_ylabel("Gross Margin %")
axes[0,1].tick_params(axis="x", rotation=25)
axes[0,1].legend()

# Chart 3: Monthly sales trend (total)
monthly_total = orders.groupby("Year_Month")["Qty_Ordered_Cases"].sum().reset_index()
monthly_total["Rolling3M"] = monthly_total["Qty_Ordered_Cases"].rolling(3, min_periods=1).mean()
axes[1,0].plot(monthly_total["Year_Month"], monthly_total["Qty_Ordered_Cases"],
               alpha=0.4, color="#2563EB", label="Actual")
axes[1,0].plot(monthly_total["Year_Month"], monthly_total["Rolling3M"],
               color="#2563EB", linewidth=2.5, label="3M Rolling Avg")
axes[1,0].set_title("Monthly Cases Sold + Rolling 3M Avg", fontweight="bold")
axes[1,0].set_ylabel("Cases Sold")
step = max(1, len(monthly_total) // 6)
axes[1,0].set_xticks(range(0, len(monthly_total), step))
axes[1,0].set_xticklabels(monthly_total["Year_Month"].iloc[::step], rotation=35)
axes[1,0].legend()

# Chart 4: Inventory status donut
status_counts = inv["Status"].value_counts()
status_colors = {"HEALTHY": "#16A34A", "UNDERSTOCK": "#DC2626", "OVERSTOCK": "#D97706"}
pie_colors = [status_colors.get(s, "#999") for s in status_counts.index]
axes[1,1].pie(status_counts.values, labels=status_counts.index,
              autopct="%1.1f%%", colors=pie_colors, startangle=90,
              wedgeprops={"edgecolor": "white", "linewidth": 2})
axes[1,1].set_title("Inventory Health Distribution", fontweight="bold")

plt.tight_layout()
plt.savefig("data/cleaned/analytics_dashboard.png", dpi=150, bbox_inches="tight")
print("\n✅ Dashboard saved: data/cleaned/analytics_dashboard.png")

# ── 6. Save Cleaned Outputs ──────────────────────────────────
monthly.to_csv("data/cleaned/monthly_sku_performance.csv", index=False)
promo_perf.to_csv("data/cleaned/promo_roi_analysis.csv", index=False)
forecast_df.to_csv("data/cleaned/demand_forecast.csv", index=False)
inv.to_csv("data/cleaned/inventory_health.csv", index=False)

print("✅ All cleaned datasets saved to data/cleaned/")
print("\n🎯 INTERVIEW TALKING POINTS:")
print("   1. 'I designed a star schema with 4 dimension tables and 2 fact tables'")
print("   2. 'I wrote window functions (LAG, ROLLING SUM) to compute MoM growth'")
print("   3. 'I built a linear regression model with lag features and seasonality'")
print("   4. f'Average forecast MAPE: {forecast_df.MAPE_Pct.mean():.1f}%'")
print("   5. 'I flagged inventory health using a Days-of-Stock metric vs reorder point'")
