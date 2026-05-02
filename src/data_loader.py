"""
Data loader: reads raw M5 CSVs, melts the wide sales table to long format,
merges with calendar and pricing data, optionally samples, and saves to parquet.
"""

import pandas as pd
import numpy as np
from tqdm import tqdm

from src.config import (
    SALES_EVAL_FILE,
    CALENDAR_FILE,
    SELL_PRICES_FILE,
    PROCESSED_DIR,
    SAMPLE_FRACTION,
    RANDOM_SEED,
    TRAINING_DAYS,
)


def _downcast_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Reduce memory footprint by downcasting numeric columns."""
    for col in df.select_dtypes(include=["int64"]).columns:
        df[col] = pd.to_numeric(df[col], downcast="integer")
    for col in df.select_dtypes(include=["float64"]).columns:
        df[col] = pd.to_numeric(df[col], downcast="float")
    return df


def load_calendar() -> pd.DataFrame:
    """Load calendar.csv with parsed dates and cleaned event columns."""
    print("📅  Loading calendar …")
    cal = pd.read_csv(CALENDAR_FILE, parse_dates=["date"])
    cal["event_name_1"] = cal["event_name_1"].fillna("NoEvent")
    cal["event_type_1"] = cal["event_type_1"].fillna("NoEvent")
    cal["event_name_2"] = cal["event_name_2"].fillna("NoEvent")
    cal["event_type_2"] = cal["event_type_2"].fillna("NoEvent")
    return cal


def load_sell_prices() -> pd.DataFrame:
    """Load sell_prices.csv with downcasted types."""
    print("💲  Loading sell prices …")
    prices = pd.read_csv(SELL_PRICES_FILE)
    prices = _downcast_dtypes(prices)
    return prices


def load_sales(sample_frac: float = SAMPLE_FRACTION) -> pd.DataFrame:
    """
    Load sales_train_evaluation.csv, optionally sample product-store combos,
    and melt from wide (d_1 … d_1941) to long format.

    Returns a DataFrame with columns:
        id, item_id, dept_id, cat_id, store_id, state_id, d, sales
    """
    print(f"📦  Loading sales data (sample={sample_frac:.0%}) …")
    sales_wide = pd.read_csv(SALES_EVAL_FILE)

    # ── Stratified sampling by store × dept ──
    if sample_frac < 1.0:
        sampled = (
            sales_wide
            .groupby(["store_id", "dept_id"], group_keys=False)
            .apply(lambda g: g.sample(frac=sample_frac, random_state=RANDOM_SEED))
        )
        print(f"   Sampled {len(sampled):,} / {len(sales_wide):,} series "
              f"({len(sampled)/len(sales_wide):.1%})")
        sales_wide = sampled

    # ── Identify day columns ──
    id_cols = ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
    day_cols = [c for c in sales_wide.columns if c.startswith("d_")]

    # Optionally trim to recent history to save memory
    if TRAINING_DAYS and TRAINING_DAYS < len(day_cols):
        day_cols = day_cols[-TRAINING_DAYS:]
        print(f"   Trimmed to last {TRAINING_DAYS} days ({day_cols[0]} → {day_cols[-1]})")

    # ── Melt: wide → long ──
    print("   Melting wide → long …")
    sales_long = sales_wide[id_cols + day_cols].melt(
        id_vars=id_cols,
        value_vars=day_cols,
        var_name="d",
        value_name="sales",
    )
    sales_long = _downcast_dtypes(sales_long)
    print(f"   Long format: {len(sales_long):,} rows")
    return sales_long


def merge_all(
    sales_long: pd.DataFrame,
    calendar: pd.DataFrame,
    prices: pd.DataFrame,
) -> pd.DataFrame:
    """
    Merge long-form sales with calendar (date, events, SNAP)
    and sell prices (weekly price per item-store).
    """
    print("🔗  Merging sales + calendar …")
    df = sales_long.merge(calendar, on="d", how="left")

    print("🔗  Merging with sell prices …")
    df = df.merge(
        prices,
        on=["store_id", "item_id", "wm_yr_wk"],
        how="left",
    )

    # Fill missing prices with forward/backward fill per series
    df.sort_values(["id", "date"], inplace=True)
    df["sell_price"] = df.groupby("id")["sell_price"].transform(
        lambda s: s.ffill().bfill()
    )

    df = _downcast_dtypes(df)
    print(f"   Merged dataset: {len(df):,} rows × {len(df.columns)} cols")
    return df


def run_data_pipeline(sample_frac: float = SAMPLE_FRACTION) -> pd.DataFrame:
    """
    Full data pipeline: load → sample → melt → merge → save parquet.
    Returns the merged DataFrame.
    """
    calendar = load_calendar()
    prices = load_sell_prices()
    sales_long = load_sales(sample_frac=sample_frac)
    df = merge_all(sales_long, calendar, prices)

    # ── Save to parquet ──
    out_path = PROCESSED_DIR / "sales_merged.parquet"
    print(f"💾  Saving to {out_path} …")
    df.to_parquet(out_path, index=False)
    print(f"   Done. File size: {out_path.stat().st_size / 1e6:.1f} MB")

    return df


if __name__ == "__main__":
    run_data_pipeline()
