import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Convert timestamp
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
order_level = df.groupby("order_id").agg(
    revenue=("total_payment", "first"),
    order_date=("order_purchase_timestamp", "first")
).reset_index()

# Extract month
order_level["month"] = (
    order_level["order_date"].dt.to_period("M")
)

# Monthly sales analysis
monthly_sales = order_level.groupby("month").agg(
    total_revenue=("revenue", "sum"),
    total_orders=("order_id", "count")
).reset_index()

monthly_sales["average_order_value"] = (
    monthly_sales["total_revenue"] /
    monthly_sales["total_orders"]
)

print("\n========== MONTHLY SALES REPORT ==========")
print(monthly_sales.to_string(index=False))

# Revenue visualization
plt.figure(figsize=(12, 6))

plt.plot(
    monthly_sales["month"].astype(str),
    monthly_sales["total_revenue"],
    marker="o"
)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()
plt.savefig(DATA_PATH / "monthly_revenue.png")
plt.show()