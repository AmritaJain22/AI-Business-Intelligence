import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

df = pd.read_csv(
    DATA_PATH / "master_business_dataset.csv"
)

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
orders = df.groupby("order_id").agg(
    customer_id=("customer_unique_id", "first"),
    order_date=("order_purchase_timestamp", "first")
).reset_index()

# Customer purchase frequency
frequency = orders.groupby("customer_id").size()

print("\n========== CUSTOMER PURCHASE BEHAVIOUR ==========")

print("\nTotal unique customers:", len(frequency))

print("\nPurchase frequency distribution:")
print(frequency.value_counts().sort_index().head(10))

print("\nCustomers with multiple orders:")
print((frequency > 1).sum())

print("\nCustomers with only one order:")
print((frequency == 1).sum())

# Examine different inactivity windows
observation_date = orders["order_date"].max()

for days in [90, 120, 180, 270]:

    cutoff = observation_date - pd.Timedelta(days=days)

    recent_customers = orders[
        orders["order_date"] >= cutoff
    ]["customer_id"].nunique()

    print(
        f"\nCustomers purchasing in last {days} days:",
        recent_customers
    )