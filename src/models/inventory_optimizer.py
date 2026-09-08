"""
Inventory & Safety Stock Optimizer for SmartSupplyProject.
Calculates Economic Order Quantity (EOQ) parameters and Safety Stock buffers.
"""
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd
from src.config import MASTER_UNIFIED_FILE, SUMMARY_FILES, resolve_data_file

def run_inventory_optimization(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    z_score: float = 1.65
) -> pd.DataFrame:
    """
    Calculate inventory health metrics, lead time variance, and recommended safety stock buffers.
    Uses Z = 1.65 for a 95% service level buffer.
    """
    input_file = input_path or resolve_data_file('datacoe_master_unified.csv', MASTER_UNIFIED_FILE.parent)
    output_file = output_path or SUMMARY_FILES['inventory']

    print(f"--- RUNNING INVENTORY & SAFETY STOCK OPTIMIZER ---")
    print(f"Loading master dataset from: {input_file}")
    df = pd.read_csv(input_file)

    cat_col = next((c for c in df.columns if 'category' in c.lower()), None)
    qty_col = next((c for c in df.columns if 'quantity' in c.lower() or 'item_quantity' in c.lower()), None)
    lead_col = next((c for c in df.columns if 'shipping_real' in c.lower() or 'days_for_shipping' in c.lower()), None)

    if not cat_col or not qty_col:
        raise ValueError("Required category or quantity columns not found for inventory optimization.")

    agg_dict = {qty_col: 'sum'}
    if lead_col:
        agg_dict[lead_col] = ['mean', 'std']

    summary = df.groupby(cat_col).agg(agg_dict).reset_index()

    if lead_col:
        summary.columns = ['Category', 'Total_Demand', 'Avg_Shipping_Days', 'Shipping_StdDev']
        summary['Shipping_StdDev'] = summary['Shipping_StdDev'].fillna(0)
        # Safety Stock = Z * StdDev * sqrt(LeadTime)
        summary['Safety_Stock_Buffer'] = (z_score * summary['Shipping_StdDev'] * np.sqrt(summary['Avg_Shipping_Days'].clip(lower=0))).astype(int)
    else:
        summary.columns = ['Category', 'Total_Demand']
        summary['Avg_Shipping_Days'] = 0.0
        summary['Shipping_StdDev'] = 0.0
        summary['Safety_Stock_Buffer'] = 0

    print(f"Computed safety stock buffers for {len(summary)} categories.")

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_file, index=False)
    print(f"Inventory optimization metrics saved successfully to: {output_file}")

    return summary

if __name__ == '__main__':
    run_inventory_optimization()
