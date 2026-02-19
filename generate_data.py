import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# --- Config ---
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)
NUM_ORDERS = 2500

# --- Reference Tables ---
skus = [
    {"SKU_ID": "BEV-300CC-STD", "SKU_Name": "Beverage 300CC Standard",   "Size_CC": 300,  "Cost_Per_Case": 85.00,  "List_Price": 120.00, "Cases_Per_Pallet": 48},
    {"SKU_ID": "BEV-300CC-PRM", "SKU_Name": "Beverage 300CC Premium",    "Size_CC": 300,  "Cost_Per_Case": 110.00, "List_Price": 160.00, "Cases_Per_Pallet": 48},
    {"SKU_ID": "BEV-650CC-STD", "SKU_Name": "Beverage 650CC Standard",   "Size_CC": 650,  "Cost_Per_Case": 140.00, "List_Price": 195.00, "Cases_Per_Pallet": 24},
    {"SKU_ID": "BEV-650CC-PRM", "SKU_Name": "Beverage 650CC Premium",    "Size_CC": 650,  "Cost_Per_Case": 175.00, "List_Price": 250.00, "Cases_Per_Pallet": 24},
    {"SKU_ID": "BEV-1000CC-STD","SKU_Name": "Beverage 1000CC Standard",  "Size_CC": 1000, "Cost_Per_Case": 200.00, "List_Price": 280.00, "Cases_Per_Pallet": 16},
]

promotions = [
    {"Promo_ID": "NONE",    "Promo_Name": "No Promotion",         "Buy_Qty": 0,  "Free_Qty": 0,  "Discount_Pct": 0.00},
    {"Promo_ID": "P12+1",   "Promo_Name": "12+1 Free",            "Buy_Qty": 12, "Free_Qty": 1,  "Discount_Pct": 0.00},
    {"Promo_ID": "P20+2",   "Promo_Name": "20+2 Free",            "Buy_Qty": 20, "Free_Qty": 2,  "Discount_Pct": 0.00},
    {"Promo_ID": "DISC5",   "Promo_Name": "5% Volume Discount",   "Buy_Qty": 0,  "Free_Qty": 0,  "Discount_Pct": 0.05},
    {"Promo_ID": "DISC10",  "Promo_Name": "10% Volume Discount",  "Buy_Qty": 0,  "Free_Qty": 0,  "Discount_Pct": 0.10},
]

channels = [
    {"Channel_ID": "CREDIT",   "Channel_Name": "Credit Sales",   "Credit_Days": 30},
    {"Channel_ID": "VANSALES", "Channel_Name": "Van Sales",      "Credit_Days": 0},
    {"Channel_ID": "MODERN",   "Channel_Name": "Modern Trade",   "Credit_Days": 45},
    {"Channel_ID": "EXPORT",   "Channel_Name": "Export",         "Credit_Days": 60},
]

customers = []
for i in range(1, 61):
    ch = random.choice(channels)
    customers.append({
        "Customer_ID": f"CUST-{i:04d}",
        "Customer_Name": f"Customer {i:04d}",
        "Channel_ID": ch["Channel_ID"],
        "Region": random.choice(["North", "South", "East", "West", "Central"]),
    })

# Seasonality weights by month (beverage peaks in hot months)
seasonality = {1:0.7, 2:0.75, 3:0.85, 4:1.0, 5:1.15, 6:1.3,
               7:1.35, 8:1.3, 9:1.1, 10:0.9, 11:0.8, 12:0.75}

# Inventory levels (starting stock per SKU per month)
inventory_records = []
for sku in skus:
    stock = random.randint(500, 1500)
    for month in range(1, 25):  # 24 months
        dt = START_DATE + timedelta(days=(month-1)*30)
        inventory_records.append({
            "Inventory_ID": f"INV-{sku['SKU_ID']}-{dt.strftime('%Y%m')}",
            "SKU_ID": sku["SKU_ID"],
            "Year_Month": dt.strftime("%Y-%m"),
            "Opening_Stock_Cases": stock,
            "Closing_Stock_Cases": max(0, stock - random.randint(100, 400)),
            "Reorder_Point": random.randint(100, 200),
            "Lead_Time_Days": random.choice([7, 14, 21]),
        })
        stock = max(0, stock - random.randint(100, 400)) + random.randint(200, 600)

# Orders
orders = []
order_id = 1
for _ in range(NUM_ORDERS):
    # Random date weighted by seasonality
    random_day = random.randint(0, (END_DATE - START_DATE).days)
    order_date = START_DATE + timedelta(days=random_day)
    month = order_date.month
    season_weight = seasonality[month]

    sku = random.choice(skus)
    promo = random.choices(promotions, weights=[40, 20, 15, 15, 10])[0]
    customer = random.choice(customers)

    # Quantity influenced by seasonality
    base_qty = random.randint(5, 50)
    qty_ordered = max(1, int(base_qty * season_weight * (1 + random.uniform(-0.2, 0.2))))

    # Promo free cases
    if promo["Buy_Qty"] > 0:
        free_cases = (qty_ordered // promo["Buy_Qty"]) * promo["Free_Qty"]
    else:
        free_cases = 0

    total_cases_delivered = qty_ordered + free_cases

    # Pricing
    discount = promo["Discount_Pct"]
    unit_price = sku["List_Price"] * (1 - discount)
    gross_revenue = qty_ordered * unit_price
    free_case_cost = free_cases * sku["Cost_Per_Case"]
    total_cogs = (qty_ordered * sku["Cost_Per_Case"]) + free_case_cost
    gross_profit = gross_revenue - total_cogs
    gross_margin_pct = (gross_profit / gross_revenue * 100) if gross_revenue > 0 else 0

    orders.append({
        "Order_ID": f"ORD-{order_id:05d}",
        "Order_Date": order_date.strftime("%Y-%m-%d"),
        "Year_Month": order_date.strftime("%Y-%m"),
        "Customer_ID": customer["Customer_ID"],
        "Channel_ID": customer["Channel_ID"],
        "Region": customer["Region"],
        "SKU_ID": sku["SKU_ID"],
        "Promo_ID": promo["Promo_ID"],
        "Qty_Ordered_Cases": qty_ordered,
        "Free_Cases": free_cases,
        "Total_Cases_Delivered": total_cases_delivered,
        "List_Price_Per_Case": sku["List_Price"],
        "Discount_Pct": discount,
        "Net_Price_Per_Case": round(unit_price, 2),
        "Gross_Revenue": round(gross_revenue, 2),
        "COGS": round(total_cogs, 2),
        "Promo_Free_Case_Cost": round(free_case_cost, 2),
        "Gross_Profit": round(gross_profit, 2),
        "Gross_Margin_Pct": round(gross_margin_pct, 2),
        "Delivery_Status": random.choices(["Delivered", "Partial", "Pending"], weights=[85, 10, 5])[0],
    })
    order_id += 1

# Write CSVs
pd.DataFrame(skus).to_csv("data/raw/dim_skus.csv", index=False)
pd.DataFrame(promotions).to_csv("data/raw/dim_promotions.csv", index=False)
pd.DataFrame(channels).to_csv("data/raw/dim_channels.csv", index=False)
pd.DataFrame(customers).to_csv("data/raw/dim_customers.csv", index=False)
pd.DataFrame(orders).to_csv("data/raw/fact_orders.csv", index=False)
pd.DataFrame(inventory_records).to_csv("data/raw/fact_inventory.csv", index=False)

print(f"✅ Generated {len(orders)} orders")
print(f"✅ {len(customers)} customers | {len(skus)} SKUs | {len(promotions)} promos")
print(f"✅ Inventory: {len(inventory_records)} records")
