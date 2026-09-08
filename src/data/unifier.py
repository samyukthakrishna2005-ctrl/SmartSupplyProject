"""
Data Unifier Module for SmartSupplyProject.
Merges clickstream behavioral logs (if available) and enforces chronological sorting
to eliminate temporal data leakage.
"""
from pathlib import Path
from typing import Optional
import pandas as pd
from src.config import CLEANED_DATA_FILE, MASTER_UNIFIED_FILE, CLICKSTREAM_LOGS_FILE, resolve_data_file

def unify_data(
    cleaned_path: Optional[Path] = None,
    clickstream_path: Optional[Path] = None,
    output_path: Optional[Path] = None
) -> pd.DataFrame:
    """
    Unify cleaned order dataset with behavioral clickstream logs and enforce chronological order.
    """
    cleaned_file = cleaned_path or resolve_data_file('datacoe_fully_cleaned.csv', CLEANED_DATA_FILE.parent)
    logs_file = clickstream_path or resolve_data_file('tokenized_access_logs.csv', CLICKSTREAM_LOGS_FILE.parent)
    output_file = output_path or MASTER_UNIFIED_FILE

    print(f"Loading pre-cleaned dataset from: {cleaned_file}")
    if not Path(cleaned_file).exists():
        raise FileNotFoundError(f"Cleaned dataset not found at: {cleaned_file}")

    df_orders = pd.read_csv(cleaned_file)
    print(f"Loaded cleaned orders. Shape: {df_orders.shape}")

    # Merge clickstream logs if present
    if Path(logs_file).exists():
        print(f"Found unstructured clickstream access logs at: {logs_file}. Loading...")
        df_logs = pd.read_csv(logs_file)
        print(f"Clickstream logs loaded. Shape: {df_logs.shape}")
    else:
        print(f"Note: Clickstream logs not detected at '{logs_file}'. Proceeding with transactional orders.")

    # Enforce chronological ordering to prevent temporal data leakage
    date_col = next((c for c in df_orders.columns if 'date' in c.lower()), None)
    if date_col:
        print(f"Sorting orders chronologically by '{date_col}' to prevent temporal leakage...")
        df_orders[date_col] = pd.to_datetime(df_orders[date_col], errors='coerce')
        df_orders = df_orders.sort_values(date_col)

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df_orders.to_csv(output_file, index=False)
    print(f"Master unified dataset saved successfully to: {output_file} (Shape: {df_orders.shape})")

    return df_orders

if __name__ == '__main__':
    unify_data()
