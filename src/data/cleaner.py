"""
Data Cleaning Module for SmartSupplyProject.
Standardizes column headers and removes PII/sensitive columns.
"""
from pathlib import Path
from typing import Optional
import pandas as pd
from src.config import RAW_DATA_FILE, CLEANED_DATA_FILE, resolve_data_file

DROP_COLUMNS = [
    'customer_email',
    'customer_password',
    'product_image',
    'customer_first_name',
    'customer_last_name',
]

def clean_data(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None
) -> pd.DataFrame:
    """
    Clean raw supply chain dataset:
    - Standardize column names (lowercase, underscores, strip brackets)
    - Drop sensitive PII columns
    """
    input_file = input_path or resolve_data_file('datacoe_cleaned.csv', RAW_DATA_FILE.parent)
    output_file = output_path or CLEANED_DATA_FILE

    print(f"Loading raw dataset from: {input_file}")
    if not Path(input_file).exists():
        raise FileNotFoundError(f"Raw dataset not found at: {input_file}")

    df = pd.read_csv(input_file, encoding='latin-1')
    print(f"Raw dataset loaded. Initial Shape: {df.shape}")

    # Standardize column names
    df.columns = (
        df.columns.str.lower()
        .str.strip()
        .str.replace(' ', '_', regex=False)
        .str.replace('(', '', regex=False)
        .str.replace(')', '', regex=False)
    )

    # Drop sensitive PII columns
    cols_to_drop = [col for col in DROP_COLUMNS if col in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop, errors='ignore')
        print(f"Dropped {len(cols_to_drop)} sensitive columns: {cols_to_drop}")

    # Save output
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"Cleaned dataset successfully saved to: {output_file} (Shape: {df.shape})")

    return df

if __name__ == '__main__':
    clean_data()
