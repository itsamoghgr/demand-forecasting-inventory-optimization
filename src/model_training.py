"""
Model training: trains LightGBM and XGBoost models for demand forecasting.

Uses a time-based train/validation split (last 28 days = validation).
Saves trained models and feature importance to the models/ directory.
"""

import json
import pickle
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error

from src.config import (
    LIGHTGBM_PARAMS,
    XGBOOST_PARAMS,
    MODELS_DIR,
    PROCESSED_DIR,
    VALIDATION_DAYS,
    FORECAST_HORIZON,
)
from src.feature_engineering import get_feature_columns


TARGET = "sales"


def prepare_train_val(df: pd.DataFrame):
    """
    Split data into train and validation sets.
    Validation = last VALIDATION_DAYS days of each series.
    Drops rows with NaN features (caused by lags at the start of each series).
    """
    features = get_feature_columns()

    # Find the split date
    max_d = df["d"].str.replace("d_", "").astype(int).max()
    val_start = f"d_{max_d - VALIDATION_DAYS + 1}"
    val_start_num = max_d - VALIDATION_DAYS + 1

    d_num = df["d"].str.replace("d_", "").astype(int)
    train_mask = d_num < val_start_num
    val_mask = d_num >= val_start_num

    train_df = df[train_mask].copy()
    val_df = df[val_mask].copy()

    # Drop rows where lag features are NaN
    train_df.dropna(subset=features, inplace=True)
    val_df.dropna(subset=features, inplace=True)

    print(f"   Train: {len(train_df):,} rows  |  Val: {len(val_df):,} rows")
    print(f"   Features: {len(features)}")

    X_train = train_df[features]
    y_train = train_df[TARGET]
    X_val = val_df[features]
    y_val = val_df[TARGET]

    return X_train, y_train, X_val, y_val, val_df


def train_lightgbm(X_train, y_train, X_val, y_val) -> lgb.LGBMRegressor:
    """Train a LightGBM regressor."""
    print("\n🌲  Training LightGBM …")
    params = LIGHTGBM_PARAMS.copy()
    early_stopping = params.pop("early_stopping_rounds", 50)

    model = lgb.LGBMRegressor(**params)
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        callbacks=[
            lgb.early_stopping(early_stopping),
            lgb.log_evaluation(100),
        ],
    )

    # Evaluate
    preds = np.clip(model.predict(X_val), 0, None)
    rmse = np.sqrt(mean_squared_error(y_val, preds))
    mae = mean_absolute_error(y_val, preds)
    print(f"   LightGBM — RMSE: {rmse:.4f}  |  MAE: {mae:.4f}")

    # Save model
    model_path = MODELS_DIR / "lightgbm_model.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"   Saved to {model_path}")

    # Save feature importance
    importance = pd.DataFrame({
        "feature": get_feature_columns(),
        "importance": model.feature_importances_,
    }).sort_values("importance", ascending=False)
    importance.to_csv(MODELS_DIR / "lgb_feature_importance.csv", index=False)

    return model


def train_xgboost(X_train, y_train, X_val, y_val) -> xgb.XGBRegressor:
    """Train an XGBoost regressor."""
    print("\n🚀  Training XGBoost …")
    params = XGBOOST_PARAMS.copy()
    early_stopping = params.pop("early_stopping_rounds", 50)

    model = xgb.XGBRegressor(**params)
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        verbose=100,
    )

    # Evaluate
    preds = np.clip(model.predict(X_val), 0, None)
    rmse = np.sqrt(mean_squared_error(y_val, preds))
    mae = mean_absolute_error(y_val, preds)
    print(f"   XGBoost — RMSE: {rmse:.4f}  |  MAE: {mae:.4f}")

    # Save model
    model_path = MODELS_DIR / "xgboost_model.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"   Saved to {model_path}")

    # Save feature importance
    importance = pd.DataFrame({
        "feature": get_feature_columns(),
        "importance": model.feature_importances_,
    }).sort_values("importance", ascending=False)
    importance.to_csv(MODELS_DIR / "xgb_feature_importance.csv", index=False)

    return model


def evaluate_models(val_df: pd.DataFrame, lgb_model, xgb_model) -> dict:
    """Compute per-store and per-department metrics for both models."""
    features = get_feature_columns()
    results = {}

    val_df = val_df.copy()
    val_df["lgb_pred"] = np.clip(lgb_model.predict(val_df[features]), 0, None)
    val_df["xgb_pred"] = np.clip(xgb_model.predict(val_df[features]), 0, None)

    # Overall metrics
    for name, col in [("lightgbm", "lgb_pred"), ("xgboost", "xgb_pred")]:
        rmse = np.sqrt(mean_squared_error(val_df[TARGET], val_df[col]))
        mae = mean_absolute_error(val_df[TARGET], val_df[col])
        results[name] = {"overall_rmse": round(rmse, 4), "overall_mae": round(mae, 4)}

    # Per-store metrics
    store_metrics = []
    for store in val_df["store_id"].unique():
        mask = val_df["store_id"] == store
        for name, col in [("lightgbm", "lgb_pred"), ("xgboost", "xgb_pred")]:
            rmse = np.sqrt(mean_squared_error(val_df.loc[mask, TARGET], val_df.loc[mask, col]))
            mae = mean_absolute_error(val_df.loc[mask, TARGET], val_df.loc[mask, col])
            store_metrics.append({
                "store_id": store, "model": name,
                "rmse": round(rmse, 4), "mae": round(mae, 4),
            })

    store_metrics_df = pd.DataFrame(store_metrics)
    store_metrics_df.to_csv(MODELS_DIR / "store_metrics.csv", index=False)

    # Per-department metrics
    dept_metrics = []
    for dept in val_df["dept_id"].unique():
        mask = val_df["dept_id"] == dept
        for name, col in [("lightgbm", "lgb_pred"), ("xgboost", "xgb_pred")]:
            rmse = np.sqrt(mean_squared_error(val_df.loc[mask, TARGET], val_df.loc[mask, col]))
            mae = mean_absolute_error(val_df.loc[mask, TARGET], val_df.loc[mask, col])
            dept_metrics.append({
                "dept_id": dept, "model": name,
                "rmse": round(rmse, 4), "mae": round(mae, 4),
            })

    dept_metrics_df = pd.DataFrame(dept_metrics)
    dept_metrics_df.to_csv(MODELS_DIR / "dept_metrics.csv", index=False)

    # Save overall results
    with open(MODELS_DIR / "model_metrics.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n📊  Metrics saved to {MODELS_DIR}")

    return results


def run_training(df: pd.DataFrame | None = None):
    """Full training pipeline: split → train → evaluate → save."""
    if df is None:
        print("📂  Loading features from parquet …")
        df = pd.read_parquet(PROCESSED_DIR / "features.parquet")

    X_train, y_train, X_val, y_val, val_df = prepare_train_val(df)
    lgb_model = train_lightgbm(X_train, y_train, X_val, y_val)
    xgb_model = train_xgboost(X_train, y_train, X_val, y_val)
    metrics = evaluate_models(val_df, lgb_model, xgb_model)
    return lgb_model, xgb_model, metrics


if __name__ == "__main__":
    run_training()
