import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset to avoid counting orders multiple times
order_level = df.groupby("order_id").agg(
    revenue=("total_payment", "first"),
    customer_id=("customer_unique_id", "first"),
    customer_state=("customer_state", "first")
).reset_index()

# State-wise analysis
state_analysis = order_level.groupby("customer_state").agg(
    total_revenue=("revenue", "sum"),
    total_orders=("order_id", "count"),
    total_customers=("customer_id", "nunique")
).reset_index()

# Sort by revenue
state_analysis = state_analysis.sort_values(
    by="total_revenue",
    ascending=False
)

print("\n========== STATE-WISE BUSINESS ANALYSIS ==========")
print(state_analysis.to_string(index=False))

# Select top 10 states
top_states = state_analysis.head(10)

# Visualization
plt.figure(figsize=(12, 6))

plt.bar(
    top_states["customer_state"],
    top_states["total_revenue"]
)

plt.title("Top 10 States by Revenue")
plt.xlabel("Customer State")
plt.ylabel("Revenue")

plt.tight_layout()

plt.savefig(DATA_PATH / "state_revenue.png")

plt.show()