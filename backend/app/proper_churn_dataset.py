import pandas as pd

# Load integrated dataset
df = pd.read_csv(
    "../datasets/cleaned/master_business_dataset.csv"
)

# Convert purchase date
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Keep valid purchase orders (exclude cancelled/unavailable)
df = df[
    ~df["order_status"].isin(["canceled", "unavailable"])
].copy()

# One row per order
df = df.drop_duplicates(subset="order_id")

# Observation cutoff
cutoff_date = pd.Timestamp("2018-03-31 23:59:59")

# Prediction window: next 90 days
prediction_end = cutoff_date + pd.Timedelta(days=90)

# Historical transactions
historical = df[
    df["order_purchase_timestamp"] <= cutoff_date
].copy()

# Future transactions
future = df[
    (df["order_purchase_timestamp"] > cutoff_date) &
    (df["order_purchase_timestamp"] <= prediction_end)
].copy()

# Customer historical features
customer_features = historical.groupby(
    "customer_unique_id"
).agg(
    frequency=("order_id", "nunique"),
    monetary=("total_payment", "sum"),
    last_purchase=("order_purchase_timestamp", "max"),
    first_purchase=("order_purchase_timestamp", "min")
).reset_index()

# Recency
customer_features["recency"] = (
    cutoff_date - customer_features["last_purchase"]
).dt.days

# Customer lifetime
customer_features["customer_lifetime_days"] = (
    customer_features["last_purchase"] -
    customer_features["first_purchase"]
).dt.days

# Average order value
customer_features["average_order_value"] = (
    customer_features["monetary"] /
    customer_features["frequency"]
)

# Future orders
future_frequency = future.groupby(
    "customer_unique_id"
)["order_id"].nunique()

customer_features["future_orders"] = (
    customer_features["customer_unique_id"]
    .map(future_frequency)
    .fillna(0)
)

# Churn label
customer_features["churn"] = (
    customer_features["future_orders"] == 0
).astype(int)

# Save
customer_features.to_csv(
    "../datasets/cleaned/proper_churn_dataset.csv",
    index=False
)

# Output
print("Corrected Churn Dataset Created!")

print("\nObservation Cutoff:", cutoff_date)
print("Prediction End:", prediction_end)

print("\nDataset Shape:", customer_features.shape)

print("\nChurn Distribution:")
print(customer_features["churn"].value_counts())

print("\nChurn Percentage:")
print(
    customer_features["churn"].value_counts(normalize=True) * 100
)

print("\nFirst 5 Records:")
print(customer_features.head())