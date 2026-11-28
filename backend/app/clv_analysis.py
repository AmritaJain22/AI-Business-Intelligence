import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(
    DATA_PATH / "master_business_dataset.csv"
)

# Keep delivered orders only
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
orders = df.groupby("order_id").agg(
    customer_id=("customer_unique_id", "first"),
    order_date=("order_purchase_timestamp", "first"),
    revenue=("total_payment", "first")
).reset_index()

# Calculate customer lifetime value
clv = orders.groupby("customer_id").agg(
    total_orders=("order_id", "nunique"),
    total_spending=("revenue", "sum"),
    first_purchase=("order_date", "min"),
    last_purchase=("order_date", "max")
).reset_index()

# Historical CLV
clv["historical_clv"] = clv["total_spending"]

# Average revenue per order
clv["average_order_value"] = (
    clv["total_spending"] / clv["total_orders"]
)

# Customer lifetime in days
clv["customer_lifetime_days"] = (
    pd.to_datetime(clv["last_purchase"]) -
    pd.to_datetime(clv["first_purchase"])
).dt.days

# Sort customers by CLV
clv = clv.sort_values(
    by="historical_clv",
    ascending=False
)

# Display top customers
print("\n========== TOP 10 CUSTOMERS BY CLV ==========")

print(
    clv[
        [
            "customer_id",
            "total_orders",
            "total_spending",
            "average_order_value",
            "historical_clv"
        ]
    ].head(10).to_string(index=False)
)

# Overall statistics
print("\n========== CLV SUMMARY ==========")

print("Total Customers:", clv["customer_id"].nunique())

print(
    "Average Historical CLV:",
    round(clv["historical_clv"].mean(), 2)
)

print(
    "Maximum Historical CLV:",
    round(clv["historical_clv"].max(), 2)
)

# Save results
output_path = DATA_PATH / "customer_clv.csv"

clv.to_csv(output_path, index=False)

print("\nCLV analysis completed successfully!")
print("Saved at:", output_path)