"""
Feature engineering: builds ML-ready features from the merged sales dataset.

Feature groups:
  - Calendar: day_of_week, day_of_month, week_of_year, month, year, is_weekend
  - Events: event_type one-hot, has_event flag
  - SNAP: state-specific snap flag
  - Lag: lag_7, lag_14, lag_28, lag_35
  - Rolling: rolling_mean / rolling_std at windows 7, 14, 28
  - Price: sell_price, price_change_pct, price_momentum
  - Encoding: label-encoded categorical IDs
"""

import pandas as pd
import numpy as np
from tqdm import tqdm

from src.config import (
    PROCESSED_DIR,
    LAG_DAYS,
    ROLLING_WINDOWS,
)


def add_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract calendar-based features from the date column."""
    print("📆  Adding calendar features …")
    df["day_of_week"] = df["date"].dt.dayofweek.astype("int8")      # 0=Mon
    df["day_of_month"] = df["date"].dt.day.astype("int8")
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype("int8")
    df["month"] = df["date"].dt.month.astype("int8")
    df["year"] = df["date"].dt.year.astype("int16")
    df["is_weekend"] = (df["day_of_week"] >= 5).astype("int8")
    df["quarter"] = df["date"].dt.quarter.astype("int8")
    return df


def add_event_features(df: pd.DataFrame) -> pd.DataFrame:
    """One-hot encode event types and create a binary has_event flag."""
    print("🎉  Adding event features …")
    df["has_event"] = (
        (df["event_type_1"] != "NoEvent") | (df["event_type_2"] != "NoEvent")
    ).astype("int8")

    # One-hot for primary event type
    event_dummies = pd.get_dummies(
        df["event_type_1"], prefix="event", dtype="int8"
    )
    # Drop the NoEvent column if it exists
    if "event_NoEvent" in event_dummies.columns:
        event_dummies.drop("event_NoEvent", axis=1, inplace=True)
    df = pd.concat([df, event_dummies], axis=1)
    return df


def add_snap_feature(df: pd.DataFrame) -> pd.DataFrame:
    """Create a single snap flag based on the state of each row."""
    print("🍽️  Adding SNAP feature …")
    conditions = [
        (df["state_id"] == "CA"),
        (df["state_id"] == "TX"),
        (df["state_id"] == "WI"),
    ]
    choices = [df["snap_CA"], df["snap_TX"], df["snap_WI"]]
    df["snap"] = np.select(conditions, choices, default=0).astype("int8")
    return df


def add_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add lagged sales features per product-store series."""
    print("⏮️  Adding lag features …")
    df.sort_values(["id", "date"], inplace=True)
    for lag in tqdm(LAG_DAYS, desc="   Lags"):
        df[f"lag_{lag}"] = df.groupby("id")["sales"].shift(lag)
    return df


def add_rolling_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add rolling mean and std features (computed on lagged values to avoid leakage)."""
    print("📊  Adding rolling features …")
    df.sort_values(["id", "date"], inplace=True)

    # Use lag_7 as the base to avoid data leakage (we don't know the last 7 days
    # at prediction time, so rolling stats are anchored to lag_7)
    for window in tqdm(ROLLING_WINDOWS, desc="   Rolling"):
        df[f"rolling_mean_{window}"] = (
            df.groupby("id")["lag_7"]
            .transform(lambda s: s.rolling(window, min_periods=1).mean())
        )
        df[f"rolling_std_{window}"] = (
            df.groupby("id")["lag_7"]
            .transform(lambda s: s.rolling(window, min_periods=1).std().fillna(0))
        )
    return df


def add_price_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add price-related features."""
    print("💰  Adding price features …")
    # Price relative to item's historical average (across all stores and time)
    df["price_norm"] = df.groupby("item_id")["sell_price"].transform(
        lambda s: s / s.mean() if s.mean() > 0 else 1.0
    )
    # Week-over-week price change
    df["price_change"] = df.groupby("id")["sell_price"].pct_change().fillna(0)
    # Rolling price momentum (4-week)
    df["price_momentum"] = (
        df.groupby("id")["sell_price"]
        .transform(lambda s: s.rolling(28, min_periods=1).mean())
    )
    df["price_momentum"] = (df["sell_price"] / df["price_momentum"]).fillna(1.0)
    return df


def add_label_encodings(df: pd.DataFrame) -> pd.DataFrame:
    """Label-encode categorical columns for tree models."""
    print("🏷️  Adding label encodings …")
    cat_cols = ["item_id", "dept_id", "cat_id", "store_id", "state_id"]
    for col in cat_cols:
        df[f"{col}_enc"] = df[col].astype("category").cat.codes.astype("int16")
    return df


def get_feature_columns() -> list[str]:
    """Return the list of feature column names used for model training."""
    features = [
        # Calendar
        "day_of_week", "day_of_month", "week_of_year", "month", "year",
        "is_weekend", "quarter",
        # Events
        "has_event", "event_Cultural", "event_National",
        "event_Religious", "event_Sporting",
        # SNAP
        "snap",
        # Lags
        "lag_7", "lag_14", "lag_28", "lag_35",
        # Rolling
        "rolling_mean_7", "rolling_mean_14", "rolling_mean_28",
        "rolling_std_7", "rolling_std_14", "rolling_std_28",
        # Price
        "sell_price", "price_norm", "price_change", "price_momentum",
        # Encodings
        "item_id_enc", "dept_id_enc", "cat_id_enc",
        "store_id_enc", "state_id_enc",
    ]
    return features


def run_feature_engineering(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Full feature engineering pipeline.
    If df is None, loads from processed parquet.
    Saves the featured dataset to parquet.
    """
    if df is None:
        print("📂  Loading merged data from parquet …")
        df = pd.read_parquet(PROCESSED_DIR / "sales_merged.parquet")

    df = add_calendar_features(df)
    df = add_event_features(df)
    df = add_snap_feature(df)
    df = add_lag_features(df)
    df = add_rolling_features(df)
    df = add_price_features(df)
    df = add_label_encodings(df)

    # ── Save ──
    out_path = PROCESSED_DIR / "features.parquet"
    print(f"💾  Saving features to {out_path} …")
    df.to_parquet(out_path, index=False)
    print(f"   Done. {len(df):,} rows × {len(df.columns)} cols, "
          f"{out_path.stat().st_size / 1e6:.1f} MB")

    return df


if __name__ == "__main__":
    run_feature_engineering()
