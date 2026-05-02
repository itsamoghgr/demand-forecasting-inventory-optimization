"""
End-to-end orchestration script for the demand forecasting & inventory
optimization pipeline.

Usage:
    python run_pipeline.py                    # Run with default 10% sample
    python run_pipeline.py --sample-frac 0.01 # Quick smoke test (1%)
    python run_pipeline.py --sample-frac 1.0  # Full dataset
    python run_pipeline.py --skip-training    # Skip training, use saved models
"""

import argparse
import json
import time
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import OUTPUTS_DIR, APP_DATA_DIR, MODELS_DIR, PROCESSED_DIR


def main():
    parser = argparse.ArgumentParser(
        description="Demand Forecasting & Inventory Optimization Pipeline"
    )
    parser.add_argument(
        "--sample-frac", type=float, default=0.10,
        help="Fraction of product-store series to sample (default: 0.10)"
    )
    parser.add_argument(
        "--skip-training", action="store_true",
        help="Skip data loading, feature engineering, and training; use saved models"
    )
    parser.add_argument(
        "--model", type=str, default="lightgbm", choices=["lightgbm", "xgboost"],
        help="Model to use for forecasting (default: lightgbm)"
    )
    args = parser.parse_args()

    t0 = time.time()
    print("=" * 60)
    print("  DEMAND FORECASTING & INVENTORY OPTIMIZATION PIPELINE")
    print("=" * 60)
    print(f"  Sample fraction: {args.sample_frac:.0%}")
    print(f"  Model: {args.model}")
    print(f"  Skip training: {args.skip_training}")
    print("=" * 60)

    if not args.skip_training:
        # ── Step 1: Data Pipeline ──
        print("\n" + "─" * 40)
        print("STEP 1 / 5 — DATA PIPELINE")
        print("─" * 40)
        from src.data_loader import run_data_pipeline
        df = run_data_pipeline(sample_frac=args.sample_frac)

        # ── Step 2: Feature Engineering ──
        print("\n" + "─" * 40)
        print("STEP 2 / 5 — FEATURE ENGINEERING")
        print("─" * 40)
        from src.feature_engineering import run_feature_engineering
        df = run_feature_engineering(df)

        # ── Step 3: Model Training ──
        print("\n" + "─" * 40)
        print("STEP 3 / 5 — MODEL TRAINING")
        print("─" * 40)
        from src.model_training import run_training
        lgb_model, xgb_model, metrics = run_training(df)
    else:
        print("\n⏩  Skipping training, using saved models …")
        df = None

    # ── Step 4: Forecasting ──
    print("\n" + "─" * 40)
    print("STEP 4 / 5 — FORECASTING")
    print("─" * 40)
    from src.forecasting import generate_forecasts
    forecasts = generate_forecasts(df=df, model_name=args.model)

    # ── Step 5: Inventory Optimization ──
    print("\n" + "─" * 40)
    print("STEP 5 / 5 — INVENTORY OPTIMIZATION")
    print("─" * 40)
    from src.inventory_optimizer import run_inventory_optimization
    inventory = run_inventory_optimization(forecasts)

    # ── Export dashboard data ──
    print("\n" + "─" * 40)
    print("EXPORTING DASHBOARD DATA")
    print("─" * 40)
    export_dashboard_data()

    elapsed = time.time() - t0
    print("\n" + "=" * 60)
    print(f"  ✅  PIPELINE COMPLETE — {elapsed:.1f}s")
    print("=" * 60)
    print(f"  Forecasts:      {OUTPUTS_DIR / 'forecasts.csv'}")
    print(f"  Inventory:      {OUTPUTS_DIR / 'inventory_recommendations.csv'}")
    print(f"  Dashboard data: {APP_DATA_DIR}")
    print("=" * 60)


def export_dashboard_data():
    """
    Convert pipeline outputs to JSON files consumed by the React dashboard.
    """
    import pandas as pd

    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Forecasts → JSON (sampled for dashboard performance)
    print("   Exporting forecasts …")
    forecasts = pd.read_csv(OUTPUTS_DIR / "forecasts.csv")
    forecasts_json = forecasts.to_dict(orient="records")
    with open(APP_DATA_DIR / "forecasts.json", "w") as f:
        json.dump(forecasts_json, f)

    # 2. Inventory recommendations → JSON
    print("   Exporting inventory recommendations …")
    inventory = pd.read_csv(OUTPUTS_DIR / "inventory_recommendations.csv")
    inventory_json = inventory.to_dict(orient="records")
    with open(APP_DATA_DIR / "inventory.json", "w") as f:
        json.dump(inventory_json, f)

    # 3. KPI summary → JSON
    print("   Exporting KPI summary …")
    kpi = {
        "total_forecast_demand": round(inventory["total_forecast_demand"].sum(), 0),
        "num_products": int(inventory["id"].nunique()),
        "num_stores": int(inventory["store_id"].nunique()),
        "avg_safety_stock": round(inventory["safety_stock"].mean(), 1),
        "avg_reorder_point": round(inventory["reorder_point"].mean(), 1),
        "avg_eoq": round(inventory["eoq"].mean(), 0),
        "high_risk_count": int((inventory["risk_category"] == "High").sum()),
        "medium_risk_count": int((inventory["risk_category"] == "Medium").sum()),
        "low_risk_count": int((inventory["risk_category"] == "Low").sum()),
        "total_annual_cost": round(inventory["total_annual_cost"].sum(), 0),
        "avg_stockout_risk": round(inventory["stockout_risk"].mean(), 4),
    }
    with open(APP_DATA_DIR / "kpi.json", "w") as f:
        json.dump(kpi, f, indent=2)

    # 4. Heatmap data: store × dept demand totals
    print("   Exporting heatmap data …")
    heatmap = (
        inventory.groupby(["store_id", "dept_id"])
        .agg(
            total_demand=("total_forecast_demand", "sum"),
            avg_safety_stock=("safety_stock", "mean"),
            product_count=("id", "count"),
        )
        .reset_index()
    )
    heatmap_json = heatmap.to_dict(orient="records")
    with open(APP_DATA_DIR / "heatmap.json", "w") as f:
        json.dump(heatmap_json, f)

    # 5. Model metrics → copy if exists
    metrics_path = MODELS_DIR / "model_metrics.json"
    if metrics_path.exists():
        print("   Exporting model metrics …")
        import shutil
        shutil.copy(metrics_path, APP_DATA_DIR / "model_metrics.json")

    store_metrics = MODELS_DIR / "store_metrics.csv"
    if store_metrics.exists():
        store_m = pd.read_csv(store_metrics)
        with open(APP_DATA_DIR / "store_metrics.json", "w") as f:
            json.dump(store_m.to_dict(orient="records"), f)

    dept_metrics = MODELS_DIR / "dept_metrics.csv"
    if dept_metrics.exists():
        dept_m = pd.read_csv(dept_metrics)
        with open(APP_DATA_DIR / "dept_metrics.json", "w") as f:
            json.dump(dept_m.to_dict(orient="records"), f)

    # 6. Feature importance
    for name in ["lgb", "xgb"]:
        fi_path = MODELS_DIR / f"{name}_feature_importance.csv"
        if fi_path.exists():
            fi = pd.read_csv(fi_path)
            with open(APP_DATA_DIR / f"{name}_feature_importance.json", "w") as f:
                json.dump(fi.to_dict(orient="records"), f)

    # 7. Historical sales summary (for forecast chart overlay)
    print("   Exporting historical summary …")
    try:
        features = pd.read_parquet(
            PROCESSED_DIR / "features.parquet",
            columns=["id", "item_id", "store_id", "dept_id", "cat_id", "date", "sales"],
        )
        # Downsample: weekly average per series for chart performance
        features["date"] = pd.to_datetime(features["date"])
        features["week"] = features["date"].dt.to_period("W").dt.start_time
        weekly = (
            features.groupby(["id", "item_id", "store_id", "dept_id", "cat_id", "week"])
            .agg(avg_sales=("sales", "mean"), total_sales=("sales", "sum"))
            .reset_index()
        )
        weekly["week"] = weekly["week"].astype(str)
        with open(APP_DATA_DIR / "historical_weekly.json", "w") as f:
            json.dump(weekly.to_dict(orient="records"), f)
    except Exception as e:
        print(f"   ⚠️  Could not export historical data: {e}")

    print(f"   ✅  All dashboard data exported to {APP_DATA_DIR}")


if __name__ == "__main__":
    main()
