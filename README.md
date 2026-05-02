# Demand Forecasting & Inventory Optimization Platform

An end-to-end machine learning pipeline and interactive React dashboard designed to forecast product demand and optimize inventory levels. This system predicts future sales using historical data and automatically calculates optimal stock levels to prevent stockouts while minimizing holding costs.

## 🌟 Key Features

*   **Time-Series Demand Forecasting:** Utilizes LightGBM and XGBoost models trained on historical sales data to predict unit sales for the next 28 days at the product-store level.
*   **Inventory Optimization:** Automatically calculates core inventory metrics:
    *   **Safety Stock:** Buffer inventory to protect against demand variability.
    *   **Reorder Point (ROP):** The exact stock level that should trigger a new purchase order.
    *   **Economic Order Quantity (EOQ):** The optimal batch size to minimize total ordering and holding costs.
*   **Risk Analysis:** Categorizes product-store combinations into Low, Medium, and High stockout risk to prioritize attention.
*   **Interactive Dashboard:** A modern, responsive React frontend (built with Vite and Recharts) providing a bird's-eye view of aggregate demand, store-level heatmaps, model performance, and granular series details.
*   **End-to-End Orchestration:** A single Python script handles data loading, feature engineering, model training, forecasting, optimization, and exporting data directly to the frontend.

## 🛠️ Tech Stack

**Backend / Machine Learning:**
*   Python 3.9+
*   Pandas & NumPy (Data Processing)
*   LightGBM & XGBoost (Forecasting Models)
*   Scikit-Learn (Metrics)

**Frontend / Dashboard:**
*   React 18
*   Vite
*   Recharts (Data Visualization)
*   Vanilla CSS & Lucide React (Styling and Icons)

## 📁 Project Structure

```text
demand-forecasting-inventory-optimization/
├── app/                  # React dashboard source code
│   ├── src/              # React components and pages
│   ├── public/           # Static assets
│   └── package.json      # Frontend dependencies
├── src/                  # Python backend modules
│   ├── config.py             # Pipeline parameters and paths
│   ├── data_loader.py        # Data ingestion
│   ├── feature_engineering.py# Lags, rolling means, date features
│   ├── model_training.py     # LightGBM/XGBoost training loops
│   ├── forecasting.py        # Generation of 28-day forecasts
│   └── inventory_optimizer.py# Calculation of EOQ, ROP, Safety Stock
├── data/                 # Raw data directories (ignored in git)
├── models/               # Saved model artifacts and metrics
├── outputs/              # Final generated CSV reports
├── run_pipeline.py       # Main orchestration script
├── explain.md            # Detailed guide to dashboard metrics
└── requirements.txt      # Python dependencies
```

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/demand-forecasting-inventory-optimization.git
   cd demand-forecasting-inventory-optimization
   ```

2. **Setup the Python Environment:**
   ```bash
   # It's recommended to use a virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Setup the React Dashboard:**
   ```bash
   cd app
   npm install
   ```

## 💻 Usage

### 1. Run the Machine Learning Pipeline

The pipeline processes data, trains models, generates forecasts, computes inventory metrics, and exports JSON files directly into the `app/src/data/` (or similar configured) directory for the React app to consume.

```bash
# Return to the project root
cd ..

# Run on a 10% sample (default, good for testing)
python run_pipeline.py

# Run on the full dataset
python run_pipeline.py --sample-frac 1.0

# Skip training and use pre-trained saved models
python run_pipeline.py --skip-training
```

### 2. Launch the Dashboard

Once the pipeline completes and exports the dashboard data, start the frontend application:

```bash
cd app
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser to view the interactive dashboard.

## 📖 Understanding the Data & Metrics

For a deep dive into what every chart, metric, and table column means, please refer to the comprehensive [explain.md](explain.md) guide included in this repository. It breaks down the math behind Safety Stock, EOQ, and explains how to interpret model performance metrics like RMSE and MAE.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.
