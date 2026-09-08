"""
Enterprise Smart Supply Chain Command Center - Flask Web Dashboard.
Visualizes summary tables and KPIs for all 5 supply chain intelligence modules.
"""
from pathlib import Path
from flask import Flask, render_template
import pandas as pd

from src.config import SUMMARY_FILES, resolve_data_file

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True

def load_summary_table(file_key: str, max_rows: int = 5):
    """
    Load summary dataset and convert to styled HTML table and summary stats.
    """
    target_path = SUMMARY_FILES.get(file_key)
    if not target_path or not target_path.exists():
        # Fallback search
        filename = f"{file_key}_summary.csv"
        target_path = resolve_data_file(filename)

    if target_path.exists():
        try:
            df = pd.read_csv(target_path)
            table_html = df.head(max_rows).to_html(
                classes='table table-dark table-hover table-striped table-bordered align-middle mb-0 text-nowrap',
                index=False
            )
            return table_html, len(df), True
        except Exception as e:
            return f"<p class='text-danger p-3 mb-0'>Error reading data: {e}</p>", 0, False
    return "<p class='text-muted p-3 mb-0'>Data not available. Please run the pipeline.</p>", 0, False

@app.route('/')
def dashboard():
    inv_html, inv_count, inv_ok = load_summary_table('inventory')
    fraud_html, fraud_count, fraud_ok = load_summary_table('fraud')
    seg_html, seg_count, seg_ok = load_summary_table('segmentation')
    forecast_html, forecast_count, forecast_ok = load_summary_table('demand')
    shipping_html, shipping_count, shipping_ok = load_summary_table('shipping')

    # Calculate additional quick metrics if fraud file exists
    fraud_flagged = 0
    fraud_path = SUMMARY_FILES['fraud']
    if fraud_path.exists():
        try:
            fdf = pd.read_csv(fraud_path)
            if 'is_fraud_risk' in fdf.columns:
                fraud_flagged = int(fdf['is_fraud_risk'].sum())
        except Exception:
            pass

    stats = {
        'inventory_categories': inv_count,
        'fraud_analyzed': fraud_count,
        'fraud_flagged': fraud_flagged,
        'customers_segmented': seg_count,
        'demand_categories': forecast_count,
        'shipping_samples': shipping_count,
    }

    return render_template(
        'index.html',
        inventory_table=inv_html,
        fraud_table=fraud_html,
        segmentation_table=seg_html,
        forecast_table=forecast_html,
        shipping_table=shipping_html,
        stats=stats
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
