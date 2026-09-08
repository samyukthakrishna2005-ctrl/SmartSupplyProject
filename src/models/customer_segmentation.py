"""
Customer Segmentation Engine (RFM Model) for SmartSupplyProject.
Segments customer base by Recency, Frequency, and Monetary parameters with quartile scoring.
"""
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd
from src.config import MASTER_UNIFIED_FILE, SUMMARY_FILES, resolve_data_file

def run_customer_segmentation(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None
) -> pd.DataFrame:
    """
    Calculate RFM customer segments and assign quartile scores (1-4).
    """
    input_file = input_path or resolve_data_file('datacoe_master_unified.csv', MASTER_UNIFIED_FILE.parent)
    output_file = output_path or SUMMARY_FILES['segmentation']

    print(f"--- RUNNING CUSTOMER SEGMENTATION (RFM ENGINE) ---")
    print(f"Loading master dataset from: {input_file}")
    df = pd.read_csv(input_file)

    # Detect customer and date columns
    cust_cols = [c for c in df.columns if 'customer' in c.lower() and ('id' in c.lower() or 'fname' in c.lower() or 'name' in c.lower())]
    date_cols = [c for c in df.columns if 'date' in c.lower()]

    cust_col = cust_cols[0] if cust_cols else None
    date_col = date_cols[0] if date_cols else None

    if not cust_col or not date_col:
        raise ValueError("Required customer or date columns could not be identified automatically.")

    print(f"Customer identifier: '{cust_col}', Date column: '{date_col}'")

    # Ensure datetime for Recency calculation
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    snapshot_date = df[date_col].max() + pd.Timedelta(days=1)

    # Monetary/sales column
    sales_cols = [c for c in df.columns if 'sales' in c.lower() or 'benefit' in c.lower()]
    sales_col = sales_cols[0] if sales_cols else df.select_dtypes(include=[np.number]).columns[0]

    rfm = df.groupby(cust_col, as_index=False).agg({
        date_col: lambda x: (snapshot_date - x.max()).days,
        sales_col: ['count', 'sum']
    })

    rfm.columns = ['Customer', 'Recency', 'Frequency', 'Monetary']

    # Assign quartile scores (1 to 4)
    rfm['R_Score'] = pd.qcut(rfm['Recency'].rank(method='first'), 4, labels=[4, 3, 2, 1], duplicates='drop')
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 4, labels=[1, 2, 3, 4], duplicates='drop')
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 4, labels=[1, 2, 3, 4], duplicates='drop')

    print(f"Customer RFM segmentation complete for {len(rfm)} distinct customers.")

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    rfm.to_csv(output_file, index=False)
    print(f"Customer segmentation metrics saved successfully to: {output_file}")

    return rfm

if __name__ == '__main__':
    run_customer_segmentation()
