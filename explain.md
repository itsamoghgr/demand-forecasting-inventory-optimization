# Dashboard Explained — What Every Number & Graph Means

---

## 🧠 The Big Picture

This system does two things:

1. **Demand Forecasting** — Uses machine learning (LightGBM / XGBoost) trained on ~5 years of Walmart sales history to predict how many units of each product will sell at each store over the **next 28 days**.

2. **Inventory Optimization** — Takes those predictions and computes **how much stock to keep**, **when to reorder**, and **how much to order** for every product-store combination, so you avoid stockouts without over-investing in inventory.

---

## Page 1 — Dashboard Overview

This is your at-a-glance command center. It has two sections: **KPI Cards** and the **Forecast Charts**.

### KPI Cards (top row)

| Card | What It Shows | How to Read It |
|------|---------------|----------------|
| **Forecast Demand (28D)** | Total predicted unit sales across ALL products and stores for the next 28 days | e.g. "9.3K" = the model expects ~9,300 units to sell across the entire portfolio in the coming month |
| **Product-Store Series** | Number of unique product × store combinations being tracked | e.g. "290" = 290 individual time series (with 1% sampling). Each one like "FOODS_3_090 at CA_1" is a separate series |
| **Avg Safety Stock** | Average extra buffer inventory recommended across all series | e.g. "0.7 units" = on average, each product-store needs ~0.7 extra units as a safety buffer. Low because many products are slow-movers |
| **High Risk Items** | Number of product-store combos with a **high probability of stocking out** | e.g. "22 of 290" = 22 items have >15% chance of running out of stock during the lead time. These need immediate attention |
| **Est. Annual Cost** | Estimated total annual inventory cost (ordering + holding) | e.g. "$44.1K" = if you follow the recommended EOQ for all items, your combined ordering and warehousing cost would be ~$44K/year |

### Aggregate Demand Forecast Chart

- **What it shows**: Total predicted demand per day across all filtered products/stores for the next 28 days
- **X-axis**: Date (each day in the forecast horizon)
- **Y-axis**: Total units predicted to sell that day
- **Cyan shaded area**: The aggregate demand curve
- **How to use**: Look for **weekly patterns** (weekends typically have higher sales), **spikes** (holidays, events), and **trends** (rising or falling demand). Use the filters (Store / Department / Category) above the chart to drill into specific segments

### Series Detail Chart

- **What it shows**: Forecast for a **single product at a single store**
- **Dropdown**: Pick any specific product-store combination to inspect
- **Badges above the chart**:
  - `SAFETY: X.X` — Recommended safety stock for this item (buffer units)
  - `ROP: X.X` — Reorder Point — when your stock drops to this level, place a new order
  - `RISK: LOW/MEDIUM/HIGH` — How likely this item is to stock out
- **Gray line (Historical Wk Avg)**: Past sales data averaged by week — shows the real historical demand pattern
- **Cyan dashed line (Forecast)**: The model's 28-day prediction
- **Purple dashed lines (Upper/Lower Bound)**: Confidence band — the true demand is expected to fall within this range ~95% of the time
- **How to use**: Compare the forecast to the historical pattern. Does the prediction make sense? If the forecast diverges wildly from history, the model may need more data for that series

---

## Page 2 — Forecast Explorer

This is the same as the charts on the Overview page but **full-screen** with more space to analyze. Use it when you want to:

- Deep-dive into specific products
- Compare forecasts across stores (switch the store filter)
- Verify model predictions against historical sales
- Identify products with unusual forecast patterns

**Tip**: Use the filters to narrow down to a specific department (e.g. FOODS_3) and then cycle through individual series in the dropdown to audit the model's predictions.

---

## Page 3 — Inventory Recommendations Table

This is the core actionable output — a **sortable, filterable table** with one row per product-store.

### Column Definitions

| Column | Meaning | Example |
|--------|---------|---------|
| **Item** | Product ID | `FOODS_3_090` |
| **Store** | Store location | `CA_1` (California, Store 1) |
| **Dept** | Department | `FOODS_3` |
| **Avg Demand/Day** | Average predicted daily sales over the next 28 days | `0.53` = this item sells about half a unit per day |
| **Safety Stock** | Extra buffer inventory to protect against demand variability | `0.0` = constant-demand items need no buffer; `2.5` = keep 2-3 extra units |
| **Reorder Point** | Stock level at which you should place a new order | `3.7` = when inventory hits ~4 units, order more. Formula: `(avg_demand × lead_time) + safety_stock` |
| **EOQ** | Economic Order Quantity — optimal number of units to order each time | `228` = order 228 units per batch to minimize total cost. Balances ordering cost ($50/order) vs. holding cost (20%/year of unit price) |
| **Stockout Risk** | Probability of running out of stock during the lead time period | `99.9%` = almost certain to stock out (needs attention!); `5.0%` = well-stocked |
| **Risk** | Color-coded category: **Low** (<5%), **Medium** (5-15%), **High** (>15%) | Green = safe, Yellow = watch, Red = act now |
| **Annual Cost** | Estimated yearly inventory cost for this product-store | `$152.30` = combined ordering + holding cost per year |

### How to Read the Risk Badges

- 🟢 **Low Risk** — Stockout probability < 5%. These items are well-managed. The reorder point and safety stock are sufficient.
- 🟡 **Medium Risk** — Stockout probability 5–15%. These items might need slightly higher safety stock or more frequent monitoring.
- 🔴 **High Risk** — Stockout probability > 15%. These items are in danger of stocking out. Consider increasing safety stock, reducing lead time, or ordering more frequently.

### Why are some items "High Risk" with Safety Stock = 0?

This happens for items with **very low but non-zero demand** (e.g. 0.5 units/day). The demand is nearly constant (low standard deviation), so the formula calculates zero safety stock. But since the demand is so low, even a small spike during the 7-day lead time can cause a stockout. These items need qualitative judgment — consider setting a minimum safety stock of 1–2 units.

### Export Button

Click **Export CSV** to download the full table as a spreadsheet for your inventory management system.

---

## Page 4 — Demand Heatmap

A **Store × Department** grid showing total forecasted demand for the next 28 days.

### How to Read It

- **Rows** = Stores (CA_1, CA_2, ... WI_3)
- **Columns** = Departments (FOODS_1, FOODS_2, FOODS_3, HOBBIES_1, HOBBIES_2, HOUSEHOLD_1, HOUSEHOLD_2)
- **Cell number** = Total predicted units for that store-department combination over 28 days
- **Cell subtitle** = How many individual product series are in that cell (e.g. "8 items")
- **Color intensity** = Darker/warmer = higher demand

### Color Scale

| Color | Meaning |
|-------|---------|
| Cool blue | Low demand |
| Teal/cyan | Below average |
| Yellow/amber | Above average |
| Orange/rose | High demand — needs the most inventory attention |

### What to Look For

- **Hot spots**: Which store-department combos drive the most volume? (e.g. FOODS_2 at WI_2 = 810 units is a clear hot spot)
- **Cold spots**: Low-demand cells (e.g. HOBBIES_2 at any store = ~5 units) — these are slow-movers where over-ordering wastes money
- **Store patterns**: Do some stores consistently have higher demand across all departments? (indicates higher foot traffic)
- **Department patterns**: FOODS_3 is typically the highest-volume department, while HOBBIES_2 is the lowest

---

## Page 5 — Model Performance

Shows how accurate the forecasting models are and what features drive their predictions.

### Overall Metric Cards

| Metric | Meaning |
|--------|---------|
| **LightGBM RMSE: 1.5111** | Root Mean Squared Error — on average, the LightGBM model's predictions are off by ~1.5 units per day. Lower is better. |
| **LightGBM MAE: 0.8896** | Mean Absolute Error — the average absolute prediction error is ~0.9 units. Less sensitive to outliers than RMSE. |
| **XGBoost RMSE: 1.5640** | XGBoost is slightly less accurate than LightGBM (1.56 vs 1.51) |
| **XGBoost MAE: 0.8965** | XGBoost's average error is marginally higher |

> **LightGBM wins** — it's both more accurate and trains ~10× faster, so it's the default model used for forecasting.

### Tab: By Store

Bar charts comparing **RMSE and MAE per store** for both models.

- **What to look for**: Are some stores harder to forecast than others? Stores with higher RMSE have more unpredictable demand patterns (e.g. more promotional activity, more foot traffic variability).
- **Example**: If CA_3 has RMSE 1.85 but TX_1 has 0.90, the TX_1 store has more predictable, stable demand.

### Tab: By Department

Same as above, but grouped by department.

- **What to look for**: FOODS_3 typically has the highest RMSE because it has the highest volume and most variability. HOBBIES_2 may have very low RMSE simply because demand is near-zero.
- **Caveat**: Low RMSE doesn't always mean the model is great — it could mean demand is trivially easy to predict (always near zero).

### Tab: Feature Importance

Horizontal bar chart showing which features the LightGBM model relies on most.

| Feature | What It Means |
|---------|---------------|
| **lag_7** | Sales from 7 days ago — the single most powerful predictor. Weekly patterns are strong. |
| **rolling_mean_7** | Average sales over the past week — captures short-term trends |
| **lag_28** | Sales from 28 days ago — monthly seasonality signal |
| **sell_price** | Product price — higher prices → lower demand |
| **item_id_enc** | Which specific product — each product has its own baseline demand level |
| **rolling_mean_28** | Monthly average — smooth trend indicator |
| **day_of_week** | Day of the week — weekday vs. weekend demand patterns |
| **price_norm** | Price relative to historical average — captures promotions and price changes |
| **month** | Month of year — seasonal patterns (e.g. holiday season) |

**Key takeaway**: The model is primarily driven by **recent sales history** (lags & rolling averages), **price**, and **calendar features**. This is exactly what we'd expect for retail demand.

---

## Glossary of Inventory Terms

| Term | Definition |
|------|------------|
| **Safety Stock** | Extra inventory kept as a buffer against demand uncertainty. Formula: `z × σ × √(lead_time)` where z=1.645 for 95% service level, σ=demand std dev |
| **Reorder Point (ROP)** | The inventory level that triggers a new purchase order. Formula: `(avg_daily_demand × lead_time) + safety_stock` |
| **EOQ (Economic Order Quantity)** | The optimal batch size that minimizes total inventory cost. Formula: `√(2 × annual_demand × ordering_cost / holding_cost)` |
| **Lead Time** | Days between placing an order and receiving it (default: 7 days) |
| **Service Level** | Target probability of NOT having a stockout (default: 95%) |
| **Stockout Risk** | Probability that demand during lead time exceeds the reorder point |
| **RMSE** | Root Mean Squared Error — penalizes large errors more heavily |
| **MAE** | Mean Absolute Error — average prediction error in units |
| **SNAP** | Supplemental Nutrition Assistance Program — food stamp days that boost FOODS demand |

---

## Pipeline Parameters (configurable in `src/config.py`)

| Parameter | Default | Effect |
|-----------|---------|--------|
| `SAMPLE_FRACTION` | 0.10 (10%) | Fraction of product-store series to use. Set to 1.0 for full dataset |
| `FORECAST_HORIZON` | 28 days | How far ahead to predict |
| `LEAD_TIME_DAYS` | 7 days | Assumed supplier delivery time |
| `SERVICE_LEVEL` | 0.95 (95%) | Target stockout protection level |
| `ORDERING_COST` | $50 | Fixed cost per purchase order |
| `HOLDING_COST_RATE` | 0.20 (20%) | Annual holding cost as % of unit price |
| `TRAINING_DAYS` | 730 (2 years) | How much history to use for features |
