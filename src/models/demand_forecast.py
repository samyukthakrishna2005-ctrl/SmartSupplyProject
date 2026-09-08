"""
Demand Forecasting Module for SmartSupplyProject.
Aggregates product category and department level demand.
"""
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd
from src.config import MASTER_UNIFIED_FILE, SUMMARY_FILES, resolve_data_file

def run_demand_forecast(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None
) -> pd.DataFrame:
    """
    Generate demand forecasting metrics grouped by category.
    """
    input_file = input_path or resolve_data_file('datacoe_master_unified.csv', MASTER_UNIFIED_FILE.parent)
    output_file = output_path or SUMMARY_FILES['demand']

    print(f"--- RUNNING DEMAND FORECASTING MODULE ---")
    print(f"Loading master dataset from: {input_file}")
    df = pd.read_csv(input_file)

    # Identify category and quantity columns
    cat_cols = [c for c in df.columns if 'category' in c.lower() or 'department' in c.lower()]
    qty_cols = [c for c in df.columns if 'quantity' in c.lower() or 'item_quantity' in c.lower() or 'order_item_quantity' in c.lower()]

    cat_col = cat_cols[0] if cat_cols else df.columns[0]
    qty_col = qty_cols[0] if qty_cols else df.select_dtypes(include=[np.number]).columns[0]

    print(f"Forecasting demand using Category column: '{cat_col}', Quantity column: '{qty_col}'")

    # Aggregate total demand by category
    forecast = df.groupby(cat_col, as_index=False)[qty_col].sum()
    forecast.columns = ['Product_Category', 'Predicted_Demand']
    forecast = forecast.sort_values(by='Predicted_Demand', ascending=False)

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    forecast.to_csv(output_file, index=False)
    print(f"Demand forecast metrics saved to: {output_file} ({len(forecast)} categories)")

    return forecast

if __name__ == '__main__':
    run_demand_forecast()
