import sqlite3
from pathlib import Path

DB_PATH = Path("supply_chain.db")

sample_rows = [
    ("ORD-1001", "SKU-101", "Cotton Twill Work Shirt", "6205", "Mumbai Retail Hub", "Mumbai", "Maharashtra", 45, 899, 12, 120, 40, "In Transit", "Blue Dart", "2026-11-23"),
    ("ORD-1002", "SKU-102", "Stainless Steel Thermo Flask 1L", "9617", "JP Nagar Distribution", "Bengaluru", "Karnataka", 30, 649, 18, 22, 35, "Delayed", "Delhivery", "2026-11-21"),
    ("ORD-1003", "SKU-103", "Organic Turmeric Powder 500g", "0910", "Hyderabad Fresh Mart", "Hyderabad", "Telangana", 80, 210, 5, 300, 75, "Delivered", "DTDC", "2026-11-18"),
    ("ORD-1004", "SKU-104", "LED Floodlight 100W Industrial", "9405", "Pune Hardware Depot", "Pune", "Maharashtra", 18, 2450, 18, 15, 25, "Dispatched", "Own Fleet", "2026-11-22"),
    ("ORD-1005", "SKU-105", "Corrugated Shipping Cartons (Pack of 50)", "4819", "Chennai Packaging Unit", "Chennai", "Tamil Nadu", 60, 1150, 18, 90, 50, "Pending", "Shadowfax", "2026-11-25"),
]

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS orders_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL,
    sku TEXT NOT NULL,
    product_name TEXT NOT NULL,
    hsn_code TEXT,
    destination TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price_inr REAL NOT NULL,
    gst_rate REAL NOT NULL,
    stock_left INTEGER NOT NULL,
    reorder_level INTEGER NOT NULL,
    order_status TEXT NOT NULL,
    carrier TEXT,
    eta_date TEXT
)
""")

cur.execute("SELECT COUNT(*) FROM orders_stock")
if cur.fetchone()[0] == 0:
    cur.executemany("""
        INSERT INTO orders_stock (
            order_id, sku, product_name, hsn_code, destination, city, state,
            quantity, unit_price_inr, gst_rate, stock_left, reorder_level,
            order_status, carrier, eta_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_rows)

conn.commit()
conn.close()
print("Database initialized with sample Indian supply chain orders.")