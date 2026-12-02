import sqlite3
from pathlib import Path

DB_PATH = Path("fnb_supply.db")

new_items = [
    (
        "ORD-FNB-106", "SKU-DCK-06", "Diet Coke Can 330ml",
        "BCH-2611B", "2027-07-15", "JP Nagar Supermart", "Bengaluru",
        50, 40.0, 28.0, 120, 40, "In Transit", "2026-11-25"
    ),
    (
        "ORD-FNB-107", "SKU-NCH-07", "Cheese Jalapeno Nachos 150g",
        "BCH-2610C", "2027-03-20", "Indiranagar Fresh Store", "Bengaluru",
        30, 90.0, 12.0, 95, 30, "Delivered", "2026-11-20"
    ),
    (
        "ORD-FNB-108", "SKU-LYS-08", "Lay's Classic Salted Chips 90g",
        "BCH-2611C", "2027-02-25", "Koramangala Kirana & Provision", "Bengaluru",
        75, 20.0, 12.0, 150, 50, "Dispatched", "2026-11-24"
    ),
    (
        "ORD-FNB-109", "SKU-PEP-09", "Pepsi PET Bottle 750ml",
        "BCH-2611D", "2027-06-30", "Malleshwaram Heritage Mart", "Bengaluru",
        45, 45.0, 28.0, 130, 35, "Pending", "2026-11-26"
    ),
    (
        "ORD-FNB-110", "SKU-SNK-10", "Snickers Peanut Bar 50g",
        "BCH-2609B", "2027-05-10", "Whitefield Daily Needs", "Bengaluru",
        60, 50.0, 18.0, 110, 30, "In Transit", "2026-11-25"
    ),
    (
        "ORD-FNB-111", "SKU-CHC-11", "Belgian Dark Chocolate Bar 120g",
        "BCH-2610D", "2027-04-15", "JP Nagar Supermart", "Bengaluru",
        40, 140.0, 18.0, 85, 25, "Delivered", "2026-11-21"
    ),
]

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executemany("""
    INSERT INTO fnb_orders (
        order_id, sku, product_name, batch_code, expiry_date,
        retailer_name, city, quantity_ordered, unit_price_inr,
        gst_rate, stock_units, reorder_level, delivery_status, eta_date
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", new_items)

conn.commit()
total = cur.execute("SELECT COUNT(*) FROM fnb_orders").fetchone()[0]
conn.close()
print(f"Added {len(new_items)} items. Total rows in fnb_orders: {total}")