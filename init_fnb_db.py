import sqlite3
from pathlib import Path

DB_PATH = Path("fnb_supply.db")

sample_orders = [
    (
        "ORD-FNB-101", "SKU-OJL-01", "Cold-Pressed Groundnut Oil 1L",
        "BCH-2609A", "2027-06-15", "JP Nagar Supermart", "Bengaluru",
        24, 240.0, 5.0, 18, 30, "In Transit", "2026-11-22"
    ),
    (
        "ORD-FNB-102", "SKU-OAT-02", "Masala Oats Pouch 500g",
        "BCH-2610B", "2027-08-10", "Indiranagar Fresh Store", "Bengaluru",
        40, 145.0, 5.0, 95, 45, "Delivered", "2026-11-18"
    ),
    (
        "ORD-FNB-103", "SKU-MNG-03", "Mango Nectar Tetra Pack 200ml",
        "BCH-2608C", "2027-04-20", "Koramangala Kirana & Provision", "Bengaluru",
        60, 25.0, 12.0, 12, 50, "Delayed", "2026-11-21"
    ),
    (
        "ORD-FNB-104", "SKU-COF-04", "Filter Coffee Decoction Blend 250g",
        "BCH-2611A", "2027-05-30", "Malleshwaram Heritage Mart", "Bengaluru",
        15, 190.0, 5.0, 64, 25, "Dispatched", "2026-11-21"
    ),
    (
        "ORD-FNB-105", "SKU-BSK-05", "Ragi Millet Cookies Pack 300g",
        "BCH-2607D", "2027-02-28", "Whitefield Daily Needs", "Bengaluru",
        35, 95.0, 12.0, 8, 30, "Pending", "2026-11-24"
    ),
]

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS fnb_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL,
    sku TEXT NOT NULL,
    product_name TEXT NOT NULL,
    batch_code TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    retailer_name TEXT NOT NULL,
    city TEXT NOT NULL,
    quantity_ordered INTEGER NOT NULL,
    unit_price_inr REAL NOT NULL,
    gst_rate REAL NOT NULL,
    stock_units INTEGER NOT NULL,
    reorder_level INTEGER NOT NULL,
    delivery_status TEXT NOT NULL,
    eta_date TEXT NOT NULL
)
""")

cur.execute("SELECT COUNT(*) FROM fnb_orders")
if cur.fetchone()[0] == 0:
    cur.executemany("""
        INSERT INTO fnb_orders (
            order_id, sku, product_name, batch_code, expiry_date,
            retailer_name, city, quantity_ordered, unit_price_inr,
            gst_rate, stock_units, reorder_level, delivery_status, eta_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_orders)

conn.commit()
conn.close()
print("Created fnb_supply.db with sample FMCG food & beverage orders.")