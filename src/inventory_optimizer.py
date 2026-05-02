"""
Inventory optimization engine.

For each product-store combination, computes:
  - Average daily demand (from forecasts)
  - Demand variability (std dev)
  - Safety stock
  - Reorder point (ROP)
  - Economic Order Quantity (EOQ)
  - Days of supply
  - Stockout risk assessment
"""

import numpy as np
import pandas as pd
from scipy import stats

from src.config import (
    LEAD_TIME_DAYS,
    Z_SCORE,
    SERVICE_LEVEL,
    ORDERING_COST,
    HOLDING_COST_RATE,
    OUTPUTS_DIR,
    FORECAST_HORIZON,
)


def compute_inventory_metrics(forecasts: pd.DataFrame) -> pd.DataFrame:
    """
    Compute inventory optimization metrics for each product-store combination.

    Parameters
    ----------
    forecasts : pd.DataFrame
        Must have columns: id, item_id, store_id, dept_id, cat_id, state_id,
        predicted_demand, sell_price (optional).

    Returns
    -------
    pd.DataFrame with one row per product-store and all inventory metrics.
    """
    print("📦  Computing inventory optimization metrics …")

    # ── Aggregate forecast stats per product-store ──
    agg = forecasts.groupby(
        ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
    ).agg(
        total_forecast_demand=("predicted_demand", "sum"),
        avg_daily_demand=("predicted_demand", "mean"),
        demand_std=("predicted_demand", "std"),
        max_daily_demand=("predicted_demand", "max"),
        min_daily_demand=("predicted_demand", "min"),
        forecast_days=("predicted_demand", "count"),
    ).reset_index()

    # Fill NaN std with 0 (constant demand series)
    agg["demand_std"] = agg["demand_std"].fillna(0)

    # ── Safety Stock ──
    # SS = z × σ_daily × √(lead_time)
    agg["safety_stock"] = (
        Z_SCORE * agg["demand_std"] * np.sqrt(LEAD_TIME_DAYS)
    ).round(1)

    # ── Reorder Point ──
    # ROP = avg_daily_demand × lead_time + safety_stock
    agg["reorder_point"] = (
        agg["avg_daily_demand"] * LEAD_TIME_DAYS + agg["safety_stock"]
    ).round(1)

    # ── Economic Order Quantity (EOQ) ──
    # We need an estimate of annual demand and holding cost per unit
    agg["annual_demand"] = agg["avg_daily_demand"] * 365

    # For holding cost, use a proxy: assume avg sell price from forecasts if available
    # Otherwise use a default of $5/unit
    if "sell_price" in forecasts.columns:
        avg_price = forecasts.groupby("id")["sell_price"].mean().reset_index()
        avg_price.columns = ["id", "avg_sell_price"]
        agg = agg.merge(avg_price, on="id", how="left")
        agg["avg_sell_price"] = agg["avg_sell_price"].fillna(5.0)
    else:
        agg["avg_sell_price"] = 5.0

    agg["holding_cost_per_unit"] = agg["avg_sell_price"] * HOLDING_COST_RATE

    # EOQ = √(2 × D × S / H)
    # Guard against zero/negative values
    agg["eoq"] = np.where(
        (agg["annual_demand"] > 0) & (agg["holding_cost_per_unit"] > 0),
        np.sqrt(
            2 * agg["annual_demand"] * ORDERING_COST / agg["holding_cost_per_unit"]
        ),
        0,
    ).round(0)

    # ── Days of Supply ──
    # Simulated: how many days would the EOQ last?
    agg["days_of_supply"] = np.where(
        agg["avg_daily_demand"] > 0,
        agg["eoq"] / agg["avg_daily_demand"],
        0,
    ).round(1)

    # ── Order Frequency ──
    # How many orders per year?
    agg["orders_per_year"] = np.where(
        agg["eoq"] > 0,
        agg["annual_demand"] / agg["eoq"],
        0,
    ).round(1)

    # ── Stockout Risk ──
    # Probability that demand during lead time exceeds reorder point
    # Demand during lead time ~ N(μ × LT, σ² × LT)
    demand_lt_mean = agg["avg_daily_demand"] * LEAD_TIME_DAYS
    demand_lt_std = agg["demand_std"] * np.sqrt(LEAD_TIME_DAYS)

    agg["stockout_risk"] = np.where(
        demand_lt_std > 0,
        1 - stats.norm.cdf(agg["reorder_point"], loc=demand_lt_mean, scale=demand_lt_std),
        0,  # Zero variability → no stockout risk
    ).round(4)

    # ── Risk Category ──
    agg["risk_category"] = pd.cut(
        agg["stockout_risk"],
        bins=[-0.001, 0.05, 0.15, 1.0],
        labels=["Low", "Medium", "High"],
    )

    # ── Total Inventory Cost (annual estimate) ──
    agg["annual_ordering_cost"] = (agg["orders_per_year"] * ORDERING_COST).round(2)
    agg["annual_holding_cost"] = (
        (agg["eoq"] / 2 + agg["safety_stock"]) * agg["holding_cost_per_unit"]
    ).round(2)
    agg["total_annual_cost"] = (
        agg["annual_ordering_cost"] + agg["annual_holding_cost"]
    ).round(2)

    # ── Clean up and sort ──
    agg.sort_values(["store_id", "dept_id", "stockout_risk"], ascending=[True, True, False], inplace=True)

    print(f"   Computed metrics for {len(agg):,} product-store combinations")
    print(f"   Risk distribution: {agg['risk_category'].value_counts().to_dict()}")

    return agg


def run_inventory_optimization(forecasts: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Full inventory optimization pipeline.
    Loads forecasts if not provided, computes metrics, and saves results.
    """
    if forecasts is None:
        print("📂  Loading forecasts …")
        forecasts = pd.read_csv(OUTPUTS_DIR / "forecasts.csv")

    # Try to enrich with price data
    try:
        features_df = pd.read_parquet(
            OUTPUTS_DIR.parent / "data" / "processed" / "features.parquet",
            columns=["id", "sell_price"],
        )
        avg_prices = features_df.groupby("id")["sell_price"].mean().reset_index()
        forecasts = forecasts.merge(avg_prices, on="id", how="left")
    except Exception:
        pass  # Price data not available, use defaults

    inventory = compute_inventory_metrics(forecasts)

    # ── Save ──
    out_path = OUTPUTS_DIR / "inventory_recommendations.csv"
    inventory.to_csv(out_path, index=False)
    print(f"\n💾  Inventory recommendations saved to {out_path}")

    # ── Summary stats ──
    print("\n📋  Summary:")
    print(f"   Avg safety stock:    {inventory['safety_stock'].mean():.1f} units")
    print(f"   Avg reorder point:   {inventory['reorder_point'].mean():.1f} units")
    print(f"   Avg EOQ:             {inventory['eoq'].mean():.0f} units")
    print(f"   High-risk products:  {(inventory['risk_category'] == 'High').sum()}")
    print(f"   Total annual cost:   ${inventory['total_annual_cost'].sum():,.0f}")

    return inventory


if __name__ == "__main__":
    run_inventory_optimization()
