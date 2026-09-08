"""
CLI Runner for SmartSupplyProject.
Allows running the full pipeline, data preparation stages, or individual ML models.

Usage:
    python run_pipeline.py              # Runs all 5 ML models (default)
    python run_pipeline.py --full       # Runs data cleaning, unification, and all 5 ML models
    python run_pipeline.py --data       # Runs data cleaning & unification only
    python run_pipeline.py --clean      # Runs data cleaning only
    python run_pipeline.py --unify      # Runs chronological unification only
    python run_pipeline.py --model fraud # Runs a specific model
"""
import argparse
import sys

from src.data.cleaner import clean_data
from src.data.unifier import unify_data
from src.models.customer_segmentation import run_customer_segmentation
from src.models.demand_forecast import run_demand_forecast
from src.models.fraud_detector import run_fraud_detection
from src.models.inventory_optimizer import run_inventory_optimization
from src.models.shipping_risk import train_shipping_risk_model
from src.pipeline import run_data_pipeline, run_ml_models, run_full_pipeline

MODEL_MAP = {
    'inventory': ('Inventory Optimization', run_inventory_optimization),
    'fraud': ('Financial Fraud Detector', run_fraud_detection),
    'segmentation': ('Customer RFM Segmentation', run_customer_segmentation),
    'demand': ('Demand Forecasting', run_demand_forecast),
    'shipping': ('Advanced Shipping Risk Model', train_shipping_risk_model),
}

def main():
    parser = argparse.ArgumentParser(
        description="Enterprise Smart Supply Chain Command Center Pipeline Runner"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--full',
        action='store_true',
        help='Run complete end-to-end pipeline (Data Prep + All ML Models)'
    )
    group.add_argument(
        '--data',
        action='store_true',
        help='Run data cleaning and chronological unification only'
    )
    group.add_argument(
        '--clean',
        action='store_true',
        help='Run raw data cleaning only'
    )
    group.add_argument(
        '--unify',
        action='store_true',
        help='Run chronological unifier only'
    )
    group.add_argument(
        '--models',
        action='store_true',
        help='Run all 5 ML models (default behavior)'
    )
    group.add_argument(
        '--model',
        choices=list(MODEL_MAP.keys()),
        help='Run an individual ML model'
    )

    args = parser.parse_args()

    if args.full:
        run_full_pipeline()
    elif args.data:
        run_data_pipeline()
    elif args.clean:
        clean_data()
    elif args.unify:
        unify_data()
    elif args.model:
        name, func = MODEL_MAP[args.model]
        print(f"\nExecuting single module: {name}...")
        func()
        print(f"\nModule '{name}' executed successfully.")
    else:
        # Default: run all 5 ML models
        run_ml_models()

if __name__ == '__main__':
    main()
