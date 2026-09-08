"""
Configuration module for paths, settings, and constants in SmartSupplyProject.
"""
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
OUTPUTS_DATA_DIR = DATA_DIR / 'outputs'
TEMPLATES_DIR = BASE_DIR / 'templates'

# Ensure directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, OUTPUTS_DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Core datasets
RAW_DATA_FILE = RAW_DATA_DIR / 'datacoe_cleaned.csv'
CLEANED_DATA_FILE = PROCESSED_DATA_DIR / 'datacoe_fully_cleaned.csv'
MASTER_UNIFIED_FILE = PROCESSED_DATA_DIR / 'datacoe_master_unified.csv'
CLICKSTREAM_LOGS_FILE = RAW_DATA_DIR / 'tokenized_access_logs.csv'

# Summary output files
SUMMARY_FILES = {
    'inventory': OUTPUTS_DATA_DIR / 'inventory_optimization_summary.csv',
    'fraud': OUTPUTS_DATA_DIR / 'financial_fraud_summary.csv',
    'segmentation': OUTPUTS_DATA_DIR / 'customer_segmentation_summary.csv',
    'demand': OUTPUTS_DATA_DIR / 'demand_forecast_summary.csv',
    'shipping': OUTPUTS_DATA_DIR / 'shipping_risk_summary.csv',
}

def resolve_data_file(filename: str, preferred_dir: Path = None) -> Path:
    """
    Locate a data file checking preferred directory, then outputs, processed, raw, and base directory.
    If not found, returns path inside preferred_dir or outputs.
    """
    search_dirs = []
    if preferred_dir:
        search_dirs.append(preferred_dir)
    search_dirs.extend([OUTPUTS_DATA_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR, BASE_DIR])
    
    for directory in search_dirs:
        candidate = directory / filename
        if candidate.exists():
            return candidate
            
    return (preferred_dir if preferred_dir else OUTPUTS_DATA_DIR) / filename
