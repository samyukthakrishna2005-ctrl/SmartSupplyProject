"""
Advanced Shipping Risk Classifier for SmartSupplyProject.
Trains a Random Forest classifier to predict late delivery risk and compute ROC-AUC performance.
"""
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from src.config import MASTER_UNIFIED_FILE, SUMMARY_FILES, resolve_data_file

def _make_risk_target(val: Any) -> int:
    val_str = str(val).lower()
    if 'late' in val_str or 'risk' in val_str or 'yes' in val_str or '1' in val_str:
        return 1
    return 0

def train_shipping_risk_model(
    input_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    n_estimators: int = 50,
    max_features: int = 29
) -> Tuple[RandomForestClassifier, Dict[str, float], pd.DataFrame]:
    """
    Train Random Forest classifier on shipping indicators and save preview evaluation summary.
    """
    input_file = input_path or resolve_data_file('datacoe_master_unified.csv', MASTER_UNIFIED_FILE.parent)
    output_file = output_path or SUMMARY_FILES['shipping']

    print(f"--- TRAINING ADVANCED SHIPPING RISK MODEL ---")
    print(f"Loading master dataset from: {input_file}")
    df = pd.read_csv(input_file)

    target_cols = [c for c in df.columns if 'late' in c.lower() or 'risk' in c.lower() or 'status' in c.lower()]
    target_col = target_cols[0] if target_cols else df.columns[-1]

    df['Shipping_Risk'] = df[target_col].apply(_make_risk_target)

    # Feature selection: numeric columns excluding target
    numeric_df = df.select_dtypes(include=[np.number]).copy()
    if 'Shipping_Risk' not in numeric_df.columns:
        numeric_df['Shipping_Risk'] = df['Shipping_Risk']

    features = [c for c in numeric_df.columns if c != 'Shipping_Risk'][:max_features]
    print(f"Training model using {len(features)} numeric features...")

    X = numeric_df[features].fillna(0)
    y = numeric_df['Shipping_Risk']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=n_estimators, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)

    metrics = {
        'accuracy': round(acc * 100, 2),
        'roc_auc': round(roc_auc, 4),
        'test_samples': len(y_test)
    }

    print(f"Shipping Risk Model Accuracy: {metrics['accuracy']}%")
    print(f"ROC-AUC Score: {metrics['roc_auc']}")

    # Save summary output for dashboard
    summary_df = X_test.copy()
    summary_df['Actual_Risk'] = y_test.values
    summary_df['Predicted_Risk'] = y_pred
    summary_df['Risk_Probability'] = y_prob

    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    summary_df.head(10).to_csv(output_file, index=False)
    print(f"Advanced Shipping Risk Model summary saved to: {output_file}")

    return model, metrics, summary_df

if __name__ == '__main__':
    train_shipping_risk_model()
