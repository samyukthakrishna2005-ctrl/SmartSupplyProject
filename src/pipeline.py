"""
Master Pipeline Orchestrator for SmartSupplyProject.
Coordinates data cleaning, unification, and execution of all 5 ML models.
"""
import sys
import time
from pathlib import Path
from typing import Dict, Any

from src.data.cleaner import clean_data
from src.data.unifier import unify_data
from src.models.demand_forecast import run_demand_forecast
from src.models.fraud_detector import run_fraud_detection
from src.models.inventory_optimizer import run_inventory_optimization
from src.models.customer_segmentation import run_customer_segmentation
from src.models.shipping_risk import train_shipping_risk_model

def run_data_pipeline() -> None:
    """Run data cleaning and unification stages."""
    print("\n" + "="*60)
    print("STAGE 1: DATA PREPARATION & NORMALIZATION")
    print("="*60)
    clean_data()
    unify_data()

def run_ml_models() -> Dict[str, Any]:
    """Execute all 5 machine learning and analytical models."""
    print("\n" + "="*60)
    print("STAGE 2: MACHINE LEARNING & ANALYTICAL PIPELINE")
    print("="*60)

    results = {}
    
    # 1. Inventory Optimizer
    print("\n[1/5] Running Inventory & Safety Stock Optimizer...")
    results['inventory'] = run_inventory_optimization()

    # 2. Financial Fraud Detector
    print("\n[2/5] Running Financial Fraud & Anomaly Detector...")
    _, results['fraud_metrics'] = run_fraud_detection()

    # 3. Customer Segmentation Engine
    print("\n[3/5] Running Customer RFM Segmentation Engine...")
    results['segmentation'] = run_customer_segmentation()

    # 4. Demand Forecaster
    print("\n[4/5] Running Demand Forecasting Module...")
    results['demand'] = run_demand_forecast()

    # 5. Shipping Risk Classifier
    print("\n[5/5] Running Advanced Shipping Risk Classifier...")
    _, results['shipping_metrics'], _ = train_shipping_risk_model()

    return results

def run_full_pipeline() -> None:
    """Execute complete end-to-end pipeline from raw data to trained models."""
    start_time = time.time()
    print("\n" + "#"*60)
    print("# STARTING FULL ENTERPRISE SMART SUPPLY CHAIN PIPELINE")
    print("#"*60)

    run_data_pipeline()
    run_ml_models()

    elapsed = time.time() - start_time
    print("\n" + "#"*60)
    print(f"# ALL PIPELINE STAGES COMPLETED SUCCESSFULLY IN {elapsed:.2f}s")
    print("#"*60 + "\n")

if __name__ == '__main__':
    run_full_pipeline()
