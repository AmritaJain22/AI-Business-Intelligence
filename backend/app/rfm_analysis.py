import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(
    DATA_PATH / "master_business_dataset.csv"
)

# Convert purchase timestamp
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Consider delivered orders only
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
order_level = df.groupby("order_id").agg(
    customer_id=("customer_unique_id", "first"),
    order_date=("order_purchase_timestamp", "first"),
    monetary=("total_payment", "first")
).reset_index()

# Reference date: one day after the latest purchase
reference_date = order_level["order_date"].max() + pd.Timedelta(days=1)

# Calculate RFM metrics for each customer
rfm = order_level.groupby("customer_id").agg(
    recency=("order_date", lambda x: (reference_date - x.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("monetary", "sum")
).reset_index()

# Display RFM results
print("\n========== RFM CUSTOMER ANALYSIS ==========")

print("\nFirst 10 Customers:")
print(rfm.head(10).to_string(index=False))

print("\nRFM Statistical Summary:")
print(rfm[["recency", "frequency", "monetary"]].describe())

# Save RFM dataset
output_path = DATA_PATH / "rfm_analysis.csv"

rfm.to_csv(output_path, index=False)

print("\nRFM Analysis completed successfully!")
print("Saved at:", output_path)