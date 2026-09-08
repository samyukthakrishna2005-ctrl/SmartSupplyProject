# Enterprise Smart Supply Chain Command Center

A modular, enterprise-grade supply chain intelligence platform integrating five core machine learning and operational analytics modules into a unified command center dashboard.

---

## Architecture & Project Structure

```text
SmartSupplyProject/
├── app.py                      # Flask Command Center Web Application
├── run_pipeline.py             # Unified CLI Runner for ML pipelines & data prep
├── requirements.txt            # Project dependencies
├── .gitignore                  # Git ignore rules for virtualenvs, caches & data
├── README.md                   # Project documentation
│
├── data/                       # Data storage directory
│   ├── raw/                    # Original raw datasets (e.g. datacoe_cleaned.csv)
│   ├── processed/              # Cleaned & unified datasets (e.g. datacoe_master_unified.csv)
│   └── outputs/                # Analytical outputs & summary metrics for dashboard
│
├── src/                        # Modular source code
│   ├── __init__.py
│   ├── config.py               # Centralized path and configuration management
│   ├── data/                   # Data ingestion and preprocessing
│   │   ├── __init__.py
│   │   ├── cleaner.py          # Column standardization & sensitive PII filtering
│   │   └── unifier.py          # Behavioral log fusion & chronological sorting (leakage safe)
│   ├── models/                 # Analytical & Machine Learning engines
│   │   ├── __init__.py
│   │   ├── inventory_optimizer.py   # Safety Stock & Lead Time buffer calculations
│   │   ├── fraud_detector.py        # Unsupervised Isolation Forest anomaly detection
│   │   ├── customer_segmentation.py # RFM Customer Segmentation engine with quartiles
│   │   ├── demand_forecast.py       # Category & department level demand forecasting
│   │   └── shipping_risk.py         # Random Forest Classifier for delivery delay risk
│   └── pipeline.py             # Pipeline orchestrator to execute all stages end-to-end
│
├── templates/
│   └── index.html              # Dark-mode Command Center Dashboard with live KPIs
│
└── notebooks/
    └── 01_data_exploration.ipynb
```

---

## Core Intelligence Modules

1. **Inventory & Safety Stock Optimization** (`src/models/inventory_optimizer.py`)
   - Computes category demand velocity and lead time variability.
   - Calculates recommended Safety Stock buffer using a 95% service level ($Z = 1.65$).
   - Output: `data/outputs/inventory_optimization_summary.csv`

2. **Financial Fraud & Anomaly Flags** (`src/models/fraud_detector.py`)
   - Utilizes an unsupervised `IsolationForest` on financial metrics (`benefit_per_order`, `sales_per_customer`, `order_item_discount`, `order_item_profit_ratio`).
   - Flags suspicious transactions, toxic margin erosion, and anomalous loss orders.
   - Output: `data/outputs/financial_fraud_summary.csv`

3. **Customer Segmentation Engine (RFM Model)** (`src/models/customer_segmentation.py`)
   - Computes Recency, Frequency, and Monetary metrics relative to the latest snapshot date.
   - Assigns quartile scores ($1-4$) across R, F, and M to identify VIP, loyal, and at-risk accounts.
   - Output: `data/outputs/customer_segmentation_summary.csv`

4. **Demand Forecasting Module** (`src/models/demand_forecast.py`)
   - Aggregates historical quantity ordered across product categories and departments.
   - Identifies high-velocity inventory categories to prioritize replenishment.
   - Output: `data/outputs/demand_forecast_summary.csv`

5. **Advanced Shipping Risk Analysis** (`src/models/shipping_risk.py`)
   - Employs a `RandomForestClassifier` trained on multi-variable order attributes to predict late delivery risk.
   - Computes accuracy score and ROC-AUC evaluation metrics.
   - Output: `data/outputs/shipping_risk_summary.csv`

---

## Quickstart & Installation

### 1. Set Up Environment
```bash
# Activate existing virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Or install dependencies via requirements.txt
pip install -r requirements.txt
```

### 2. Execute the Pipeline
You can run the full pipeline or individual modules using `run_pipeline.py`:

```bash
# Run all 5 ML models (default)
python run_pipeline.py

# Run complete end-to-end pipeline (Data Cleaning + Unifying + 5 ML Models)
python run_pipeline.py --full

# Run data preparation only
python run_pipeline.py --data

# Run an individual module
python run_pipeline.py --model fraud
python run_pipeline.py --model inventory
python run_pipeline.py --model segmentation
python run_pipeline.py --model demand
python run_pipeline.py --model shipping
```

### 3. Launch the Command Center Web Dashboard
```bash
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your web browser to access the live Command Center dashboard.
