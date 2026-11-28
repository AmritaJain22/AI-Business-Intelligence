import pandas as pd
import numpy as np

# Load integrated dataset
df = pd.read_csv(
    "../datasets/cleaned/master_business_dataset.csv"
)

# Keep delivered orders only
df = df[df["order_status"] == "delivered"].copy()

# Convert date column
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# One row per order
df = df.drop_duplicates(subset="order_id")

# Customer-level analysis
customer_data = df.groupby("customer_unique_id").agg(
    frequency=("order_id", "nunique"),
    monetary=("total_payment", "sum"),
    last_purchase=("order_purchase_timestamp", "max"),
    first_purchase=("order_purchase_timestamp", "min")
).reset_index()

# Reference date
reference_date = df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)

# Calculate Recency
customer_data["recency"] = (
    reference_date - customer_data["last_purchase"]
).dt.days

# Calculate customer lifetime
customer_data["customer_lifetime_days"] = (
    customer_data["last_purchase"] -
    customer_data["first_purchase"]
).dt.days

# Average Order Value
customer_data["average_order_value"] = (
    customer_data["monetary"] /
    customer_data["frequency"]
)

# Save customer features
customer_data.to_csv(
    "../datasets/cleaned/churn_customer_features.csv",
    index=False
)

print("Customer Churn Features Created Successfully!")

print("\nDataset Shape:")
print(customer_data.shape)

print("\nFirst 5 Records:")
print(customer_data.head())

print("\nFeature Statistics:")
print(customer_data.describe())