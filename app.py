"""
Smart Supply Chain Command Center - FMCG Food & Beverage Order & Stock Platform.
"""
import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True

DB_PATH = Path(__file__).resolve().parent / "fnb_supply.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_db():
    conn = get_db_connection()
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
        cur.executemany("""
            INSERT INTO fnb_orders (
                order_id, sku, product_name, batch_code, expiry_date,
                retailer_name, city, quantity_ordered, unit_price_inr,
                gst_rate, stock_units, reorder_level, delivery_status, eta_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_orders)
    conn.commit()
    conn.close()


def fetch_rows(query: str = "", status_filter: str = "ALL"):
    ensure_db()
    conn = get_db_connection()
    sql = "SELECT * FROM fnb_orders WHERE 1=1"
    params = []

    if status_filter and status_filter.upper() != "ALL":
        sql += " AND LOWER(delivery_status) = LOWER(?)"
        params.append(status_filter.strip())

    if query and query.strip():
        like_q = f"%{query.strip()}%"
        sql += """
            AND (
                LOWER(order_id) LIKE LOWER(?)
                OR LOWER(sku) LIKE LOWER(?)
                OR LOWER(product_name) LIKE LOWER(?)
                OR LOWER(batch_code) LIKE LOWER(?)
                OR LOWER(retailer_name) LIKE LOWER(?)
                OR LOWER(city) LIKE LOWER(?)
                OR LOWER(delivery_status) LIKE LOWER(?)
            )
        """
        params.extend([like_q] * 7)

    sql += " ORDER BY id DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()

    items = []
    for r in rows:
        item = dict(r)
        subtotal = round(item["quantity_ordered"] * item["unit_price_inr"], 2)
        gst_amt = round(subtotal * (item["gst_rate"] / 100.0), 2)
        item["total_inr"] = round(subtotal + gst_amt, 2)
        item["items_needed"] = max(0, item["reorder_level"] - item["stock_units"])
        item["low_stock"] = item["stock_units"] <= item["reorder_level"]
        items.append(item)
    return items


@app.route("/")
def home():
    rows = fetch_rows()
    stats = {
        "total_items": len(rows),
        "low_stock": sum(1 for x in rows if x["low_stock"]),
        "delayed": sum(1 for x in rows if x["delivery_status"].lower() == "delayed"),
        "delivered": sum(1 for x in rows if x["delivery_status"].lower() == "delivered"),
    }
    return render_template("index.html", orders=rows, stats=stats)


@app.route("/api/items/search")
def api_search_items():
    q = request.args.get("q", "")
    status = request.args.get("status", "ALL")
    rows = fetch_rows(query=q, status_filter=status)
    return jsonify({"count": len(rows), "items": rows})


@app.route("/api/items", methods=["POST"])
def api_add_item():
    data = request.get_json(silent=True) or {}
    order_id = (data.get("order_id") or "").strip()
    sku = (data.get("sku") or "SKU-NEW").strip()
    product_name = (data.get("product_name") or "").strip()
    retailer_name = (data.get("retailer_name") or "General Store").strip()
    city = (data.get("city") or "Bengaluru").strip()
    batch_code = (data.get("batch_code") or "BCH-2611A").strip()
    expiry_date = (data.get("expiry_date") or "2027-06-30").strip()
    eta_date = (data.get("eta_date") or "2026-11-25").strip()
    delivery_status = (data.get("delivery_status") or "Pending").strip()

    if not product_name:
        return jsonify({"error": "Product Name is required."}), 400

    if not order_id:
        order_id = "ORD-FNB-NEW"

    try:
        qty_ordered = int(data.get("quantity_ordered", 10))
        stock_units = int(data.get("stock_units", 50))
        reorder_level = int(data.get("reorder_level", 25))
        unit_price = float(data.get("unit_price_inr", 100.0))
        gst_rate = float(data.get("gst_rate", 5.0))
    except ValueError:
        return jsonify({"error": "Numbers must be valid numeric values."}), 400

    ensure_db()
    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO fnb_orders (
            order_id, sku, product_name, batch_code, expiry_date,
            retailer_name, city, quantity_ordered, unit_price_inr,
            gst_rate, stock_units, reorder_level, delivery_status, eta_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            order_id, sku, product_name, batch_code, expiry_date,
            retailer_name, city, qty_ordered, unit_price,
            gst_rate, stock_units, reorder_level, delivery_status, eta_date
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": f"Added '{product_name}' ({order_id})."}), 201


@app.route("/api/items/<int:row_id>/update", methods=["POST"])
def api_update_item(row_id: int):
    data = request.get_json(silent=True) or {}

    ensure_db()
    conn = get_db_connection()
    existing = conn.execute("SELECT * FROM fnb_orders WHERE id = ?", (row_id,)).fetchone()
    if not existing:
        conn.close()
        return jsonify({"error": "Item not found."}), 404

    order_id = (data.get("order_id") if "order_id" in data else existing["order_id"]).strip() or existing["order_id"]
    sku = (data.get("sku") if "sku" in data else existing["sku"]).strip() or existing["sku"]
    product_name = (data.get("product_name") if "product_name" in data else existing["product_name"]).strip() or existing["product_name"]
    delivery_status = (data.get("delivery_status") if "delivery_status" in data else existing["delivery_status"]).strip()

    try:
        stock_units = int(data["stock_units"]) if "stock_units" in data else int(existing["stock_units"])
        quantity_ordered = int(data["quantity_ordered"]) if "quantity_ordered" in data else int(existing["quantity_ordered"])
        reorder_level = int(data["reorder_level"]) if "reorder_level" in data else int(existing["reorder_level"])
    except ValueError:
        conn.close()
        return jsonify({"error": "Stock, quantity, and reorder level must be whole numbers."}), 400

    conn.execute(
        """
        UPDATE fnb_orders
        SET order_id = ?, sku = ?, product_name = ?, stock_units = ?,
            quantity_ordered = ?, reorder_level = ?, delivery_status = ?
        WHERE id = ?
        """,
        (order_id, sku, product_name, stock_units, quantity_ordered, reorder_level, delivery_status, row_id),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": "Saved changes."})


if __name__ == "__main__":
    app.run(debug=False, port=5000)