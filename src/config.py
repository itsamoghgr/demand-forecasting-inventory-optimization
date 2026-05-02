"""
Centralized configuration for the demand forecasting & inventory optimization pipeline.
"""

from pathlib import Path

# ──────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = ROOT_DIR / "models"
OUTPUTS_DIR = ROOT_DIR / "outputs"
APP_DATA_DIR = ROOT_DIR / "app" / "public" / "data"

# Ensure directories exist
for d in [PROCESSED_DIR, MODELS_DIR, OUTPUTS_DIR, APP_DATA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ──────────────────────────────────────────────
# Raw data files
# ──────────────────────────────────────────────
SALES_EVAL_FILE = DATA_DIR / "sales_train_evaluation.csv"
SALES_VALID_FILE = DATA_DIR / "sales_train_validation.csv"
CALENDAR_FILE = DATA_DIR / "calendar.csv"
SELL_PRICES_FILE = DATA_DIR / "sell_prices.csv"

# ──────────────────────────────────────────────
# Sampling
# ──────────────────────────────────────────────
SAMPLE_FRACTION = 0.10          # Use 10% of product-store combos for dev speed
RANDOM_SEED = 42

# ──────────────────────────────────────────────
# Forecasting
# ──────────────────────────────────────────────
FORECAST_HORIZON = 28           # Days to forecast
VALIDATION_DAYS = 28            # Days held out for validation
TRAINING_DAYS = 365 * 2         # Use last ~2 years of data for features (memory savings)

# Lag features
LAG_DAYS = [7, 14, 28, 35]

# Rolling window sizes
ROLLING_WINDOWS = [7, 14, 28]

# ──────────────────────────────────────────────
# Model hyperparameters
# ──────────────────────────────────────────────
LIGHTGBM_PARAMS = {
    "objective": "regression",
    "metric": "rmse",
    "boosting_type": "gbdt",
    "num_leaves": 63,
    "learning_rate": 0.05,
    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq": 5,
    "verbose": -1,
    "n_estimators": 1000,
    "early_stopping_rounds": 50,
}

XGBOOST_PARAMS = {
    "objective": "reg:squarederror",
    "eval_metric": "rmse",
    "max_depth": 8,
    "learning_rate": 0.05,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "n_estimators": 1000,
    "early_stopping_rounds": 50,
    "verbosity": 0,
}

# ──────────────────────────────────────────────
# Inventory optimization
# ──────────────────────────────────────────────
LEAD_TIME_DAYS = 7              # Default supplier lead time
SERVICE_LEVEL = 0.95            # Target service level (z ≈ 1.65)
Z_SCORE = 1.645                 # Corresponds to 95% service level

ORDERING_COST = 50.0            # $ per order
HOLDING_COST_RATE = 0.20        # Annual holding cost as fraction of unit price
