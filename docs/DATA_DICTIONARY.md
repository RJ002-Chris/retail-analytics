# 📖 Data Dictionary

> Schema documentation for the Retail Demand & Promotion Optimization project.
> Use this when explaining your data model in interviews.

---

## Star Schema Overview

This project uses a **star schema** — the industry standard for analytical data warehousing.
It separates **facts** (what happened) from **dimensions** (the context of what happened).

```
Fact Tables  →  Measurable events (orders, stock levels)
Dim Tables   →  Descriptive attributes (products, customers, promotions)
```

---

## 📦 FACT TABLE: `fact_orders.csv`

Primary transactional table. One row = one order.

| Column | Type | Description |
|---|---|---|
| `Order_ID` | STRING | Unique order identifier (e.g., ORD-00001) |
| `Order_Date` | DATE | Date order was placed (YYYY-MM-DD) |
| `Year_Month` | STRING | Aggregation key (e.g., 2023-06) |
| `Customer_ID` | STRING | FK → dim_customers |
| `Channel_ID` | STRING | FK → dim_channels |
| `Region` | STRING | Geographic region (North/South/East/West/Central) |
| `SKU_ID` | STRING | FK → dim_skus |
| `Promo_ID` | STRING | FK → dim_promotions |
| `Qty_Ordered_Cases` | INT | Number of cases the customer paid for |
| `Free_Cases` | INT | Free cases given under promotion |
| `Total_Cases_Delivered` | INT | Qty_Ordered + Free_Cases |
| `List_Price_Per_Case` | FLOAT | Standard catalogue price |
| `Discount_Pct` | FLOAT | Volume discount applied (0.0 – 1.0) |
| `Net_Price_Per_Case` | FLOAT | List price after discount |
| `Gross_Revenue` | FLOAT | Qty_Ordered × Net_Price_Per_Case |
| `COGS` | FLOAT | Total cost (paid + free cases at cost) |
| `Promo_Free_Case_Cost` | FLOAT | Cost of free cases only |
| `Gross_Profit` | FLOAT | Gross_Revenue – COGS |
| `Gross_Margin_Pct` | FLOAT | Gross_Profit / Gross_Revenue × 100 |
| `Delivery_Status` | STRING | Delivered / Partial / Pending |

**Key business logic:**
- `COGS = (Qty_Ordered × Cost_Per_Case) + (Free_Cases × Cost_Per_Case)`
- `Gross_Profit` reflects true profitability after promotional cost
- Free cases are not billed but ARE included in COGS — this is the "promo leakage"

---

## 📦 FACT TABLE: `fact_inventory.csv`

Monthly stock position per SKU. One row = one SKU × one month.

| Column | Type | Description |
|---|---|---|
| `Inventory_ID` | STRING | Unique identifier |
| `SKU_ID` | STRING | FK → dim_skus |
| `Year_Month` | STRING | Aggregation month (YYYY-MM) |
| `Opening_Stock_Cases` | INT | Stock at start of month |
| `Closing_Stock_Cases` | INT | Stock at end of month |
| `Reorder_Point` | INT | Threshold triggering replenishment |
| `Lead_Time_Days` | INT | Days from order to delivery (7/14/21) |

**Derived metrics (calculated in SQL/Python):**
- `Implied_Demand = Opening_Stock - Closing_Stock`
- `Days_of_Stock = Closing_Stock / (Implied_Demand / 30)`
- `Status = UNDERSTOCK if Closing < Reorder_Point else OVERSTOCK if Closing > Opening × 0.8`

---

## 📋 DIM TABLE: `dim_skus.csv`

Product master data.

| Column | Type | Description |
|---|---|---|
| `SKU_ID` | STRING | Primary key (e.g., BEV-300CC-STD) |
| `SKU_Name` | STRING | Human-readable product name |
| `Size_CC` | INT | Container size in millilitres |
| `Cost_Per_Case` | FLOAT | Variable cost to produce/source one case |
| `List_Price` | FLOAT | Standard selling price per case |
| `Cases_Per_Pallet` | INT | Logistics unit (for inventory sizing) |

**Gross Margin baseline (no promo):**
- 300CC Std: `(120 - 85) / 120 = 29.2%`
- 650CC Premium: `(250 - 175) / 250 = 30.0%`

---

## 📋 DIM TABLE: `dim_promotions.csv`

Promotion configurations.

| Column | Type | Description |
|---|---|---|
| `Promo_ID` | STRING | Primary key (e.g., P12+1, DISC5) |
| `Promo_Name` | STRING | Description |
| `Buy_Qty` | INT | Cases customer must buy to trigger free cases |
| `Free_Qty` | INT | Cases given free per Buy_Qty purchased |
| `Discount_Pct` | FLOAT | Flat % discount on list price |

**Promo types:**
- **Free case promos** (12+1, 20+2): Customer buys N, gets M free. Revenue unchanged, COGS increases.
- **Discount promos** (5%, 10%): Revenue decreases, COGS unchanged. Margin compressed directly.

---

## 📋 DIM TABLE: `dim_channels.csv`

Sales channel definitions.

| Column | Type | Description |
|---|---|---|
| `Channel_ID` | STRING | Primary key (CREDIT, VANSALES, MODERN, EXPORT) |
| `Channel_Name` | STRING | Human-readable name |
| `Credit_Days` | INT | Payment terms (0 = cash on delivery) |

---

## 📋 DIM TABLE: `dim_customers.csv`

Customer master with channel assignment.

| Column | Type | Description |
|---|---|---|
| `Customer_ID` | STRING | Primary key (CUST-0001 to CUST-0060) |
| `Customer_Name` | STRING | Display name |
| `Channel_ID` | STRING | FK → dim_channels |
| `Region` | STRING | North / South / East / West / Central |

---

## 🔗 Relationships (ERD in words)

```
dim_skus         ←──(SKU_ID)──────┐
dim_promotions   ←──(Promo_ID)────┤── fact_orders ──(Customer_ID)──→ dim_customers
dim_channels     ←──(Channel_ID)──┘                                        │
                                                                    (Channel_ID)
                                                                           ↓
                                                                   dim_channels

dim_skus ←──(SKU_ID)──→ fact_inventory
```

---

## 💬 How to Explain This in an Interview

> *"The data model follows a star schema with two fact tables — transactional orders and monthly inventory positions — joined to four dimension tables covering products, promotions, customers, and channels. This structure allows efficient GROUP BY queries at any granularity: SKU, channel, region, or time period, without redundant joins."*
