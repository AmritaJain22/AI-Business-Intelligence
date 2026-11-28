import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load cleaned datasets
orders = pd.read_csv(DATA_PATH / "orders_cleaned.csv")
customers = pd.read_csv(DATA_PATH / "customers_cleaned.csv")
items = pd.read_csv(DATA_PATH / "order_items_cleaned.csv")
products = pd.read_csv(DATA_PATH / "products_cleaned.csv")
payments = pd.read_csv(DATA_PATH / "payments_cleaned.csv")
reviews = pd.read_csv(DATA_PATH / "reviews_cleaned.csv")

# Convert order dates
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"]
)

# Step 1: Merge orders with customers
master_df = orders.merge(
    customers,
    on="customer_id",
    how="left"
)

# Step 2: Merge with order items
master_df = master_df.merge(
    items,
    on="order_id",
    how="left"
)

# Step 3: Merge with products
master_df = master_df.merge(
    products,
    on="product_id",
    how="left"
)

# Step 4: Merge with payments
payment_summary = payments.groupby("order_id").agg(
    total_payment=("payment_value", "sum"),
    payment_installments=("payment_installments", "max"),
    payment_type=("payment_type", "first")
).reset_index()

master_df = master_df.merge(
    payment_summary,
    on="order_id",
    how="left"
)

# Step 5: Merge with reviews
review_summary = reviews.groupby("order_id").agg(
    review_score=("review_score", "mean")
).reset_index()

master_df = master_df.merge(
    review_summary,
    on="order_id",
    how="left"
)

# Step 6: Create useful business features
master_df["order_year"] = (
    master_df["order_purchase_timestamp"].dt.year
)

master_df["order_month"] = (
    master_df["order_purchase_timestamp"].dt.month
)

master_df["order_month_name"] = (
    master_df["order_purchase_timestamp"].dt.month_name()
)

master_df["order_date"] = (
    master_df["order_purchase_timestamp"].dt.date
)

master_df["delivery_days"] = (
    master_df["order_delivered_customer_date"]
    - master_df["order_purchase_timestamp"]
).dt.days

# Save master dataset
output_path = DATA_PATH / "master_business_dataset.csv"

master_df.to_csv(output_path, index=False)

# Display results
print("Master dataset created successfully!")

print("\nDataset Shape:", master_df.shape)

print("\nFirst 5 Rows:")
print(master_df.head())

print("\nColumns:")
print(master_df.columns.tolist())

print("\nSaved at:", output_path)