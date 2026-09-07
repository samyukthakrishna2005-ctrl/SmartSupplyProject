import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="SmartSupply Dashboard", page_icon="📦", layout="wide")

# Loading your actual cleaned dataset
@st.cache_data
def load_data():
    return pd.read_csv('datacoe_cleaned.csv')

dfData = load_data()

st.title("📦 SmartSupply: Intelligent Inventory & Demand Decision-Support System")
st.markdown("Transitioning historical supply chain data into actionable procurement and inventory replenishment strategies.")
st.markdown("---")

st.sidebar.header("⚙️ Inventory Control Panel")
lead_time = st.sidebar.slider("Supplier Lead Time (Days)", 1, 30, 5)
safety_stock = st.sidebar.slider("Safety Stock Buffer", 0, 500, 150)
current_inventory = st.sidebar.number_input("Current Warehouse Inventory Level", 0, value=1500, step=50)

sales_column = 'Sales per order' if 'Sales per order' in dfData.columns else 'Sales'
avg_daily_demand = dfData[sales_column].mean()
rop = (avg_daily_demand * lead_time) + safety_stock
recommended_po = max(0, (rop + safety_stock) - current_inventory)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Average Daily Demand (Forecast)", f"{avg_daily_demand:.2f} units")
with col2:
    st.metric("Calculated Reorder Point (ROP)", f"{rop:.2f} units")
with col3:
    st.metric("Current Inventory Status", f"{current_inventory} units")

st.markdown("### 🚨 Automated Procurement & Inventory Alerts")
if current_inventory < rop:
    st.error(f"⚠️ **LOW INVENTORY ALERT**: Current stock ({current_inventory} units) is below the Reorder Point!")
    st.success(f"💡 **Recommended Purchase Order Quantity:** **{recommended_po:.2f} units**")
else:
    st.success("✅ **INVENTORY HEALTHY**: Stock levels are safely above the Reorder Point.")

st.markdown("---")
st.markdown("### 📈 Historical Sales & Demand Forecast")

daily_avg_demand = dfData[sales_column].mean()
rop = (daily_avg_demand * lead_time) + safety_stock

fig, ax = plt.subplots(figsize=(12, 5))
sales_values = dfData[sales_column].head(30).values
days = range(len(sales_values))

# Plot historical sales data
ax.plot(days, sales_values, label="Historical Demand", color="blue", marker='o', markersize=3)

# Create a dynamic projected inventory curve that responds to your sliders
projected_inventory = [max(0, 500 - (d * daily_avg_demand) + safety_stock) for d in days]
ax.plot(days, projected_inventory, label="Projected Inventory Trend", color="orange", linestyle="--")

# Plot the dynamic reorder point threshold line
ax.axhline(y=rop, color="red", linestyle="dotted", label=f"Dynamic Reorder Point ({rop:.1f})")

ax.set_xlabel("Timeline (Days)")
ax.set_ylabel("Quantity")
ax.legend(loc="upper left")
ax.grid(True, linestyle=":", alpha=0.6)

st.pyplot(fig)