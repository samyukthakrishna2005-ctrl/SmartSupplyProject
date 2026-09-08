"""
Financial Fraud & Anomaly Detector for SmartSupplyProject.
Utilizes an unsupervised Isolation Forest to detect anomalous loss orders and margin discrepancies.
"""
from pathlib import Path
from typing import Optional, Tuple, Dict
import pandas as pd
from sklearn.ensemble import IsolationForest
from src.config import MASTER_UNIFIED_FILE, SUMMARY_FILES, resolve_data_file

FINANCIAL_INDICATORS = [
    'benefit_per_order',
    'sales_per_customer',
    'order_item_discount',
    'order_item_profit_ratio'
]

def run_fraud_detection(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    contamination: float = 0.187
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Fit Isolation Forest on financial indicators to flag anomalous transactions.
    """
    input_file = input_path or resolve_data_file('datacoe_master_unified.csv', MASTER_UNIFIED_FILE.parent)
    output_file = output_path or SUMMARY_FILES['fraud']

    print(f"--- RUNNING FINANCIAL FRAUD & ANOMALY DETECTOR ---")
    print(f"Loading master dataset from: {input_file}")
    df = pd.read_csv(input_file)

    # Select financial indicators present in dataset
    available_cols = [c for c in FINANCIAL_INDICATORS if c in df.columns]
    if not available_cols:
        raise ValueError(f"None of the required financial indicators {FINANCIAL_INDICATORS} found in dataset.")

    df_fin = df[available_cols].dropna().copy()
    print(f"Analyzing {len(df_fin)} financial transaction records for anomalies...")

    # Train Isolation Forest
    iso = IsolationForest(contamination=contamination, random_state=42)
    preds = iso.fit_predict(df_fin)

    # -1 represents an anomaly/fraud risk, 1 represents normal transaction
    df_fin['anomaly_score'] = preds
    df_fin['is_fraud_risk'] = (df_fin['anomaly_score'] == -1).astype(int)

    fraud_count = int(df_fin['is_fraud_risk'].sum())
    fraud_pct = (fraud_count / len(df_fin)) * 100
    metrics = {
        'total_records': len(df_fin),
        'fraud_count': fraud_count,
        'fraud_percentage': round(fraud_pct, 2)
    }

    print(f"Identified {fraud_count} ({fraud_pct:.2f}%) high-risk financial anomaly orders.")

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df_fin.to_csv(output_file, index=False)
    print(f"Financial fraud metrics saved successfully to: {output_file}")

    return df_fin, metrics

if __name__ == '__main__':
    run_fraud_detection()
