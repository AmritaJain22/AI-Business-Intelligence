import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Keep delivered orders only
delivered_df = df[df["order_status"] == "delivered"].copy()

# Create order-level data
order_level = delivered_df.groupby("order_id").agg(
    revenue=("total_payment", "first"),
    customer_id=("customer_unique_id", "first")
).reset_index()

# Calculate KPIs
total_revenue = order_level["revenue"].sum()
total_orders = order_level["order_id"].nunique()
total_customers = order_level["customer_id"].nunique()
average_order_value = total_revenue / total_orders

print("\n========== BUSINESS KPI REPORT ==========")

print(f"Total Revenue: ${total_revenue:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Average Order Value: ${average_order_value:,.2f}")

print("\n=========================================")