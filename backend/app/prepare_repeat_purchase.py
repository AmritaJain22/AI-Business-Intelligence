import pandas as pd

# Load master dataset
df = pd.read_csv(
    "../datasets/cleaned/master_business_dataset.csv"
)

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Exclude cancelled and unavailable orders
df = df[
    ~df["order_status"].isin(["canceled", "unavailable"])
].copy()

# One row per order
df = df.drop_duplicates(subset="order_id")

# Observation period
cutoff_date = pd.Timestamp("2017-11-30 23:59:59")

# Prediction period
prediction_end = cutoff_date + pd.Timedelta(days=180)

# Historical orders
historical = df[
    df["order_purchase_timestamp"] <= cutoff_date
].copy()

# Future orders
future = df[
    (df["order_purchase_timestamp"] > cutoff_date) &
    (df["order_purchase_timestamp"] <= prediction_end)
].copy()

# Historical customer features
customer_data = historical.groupby(
    "customer_unique_id"
).agg(
    frequency=("order_id", "nunique"),
    monetary=("total_payment", "sum"),
    first_purchase=("order_purchase_timestamp", "min"),
    last_purchase=("order_purchase_timestamp", "max")
).reset_index()

# Recency
customer_data["recency"] = (
    cutoff_date - customer_data["last_purchase"]
).dt.days

# Customer lifetime
customer_data["customer_lifetime_days"] = (
    customer_data["last_purchase"] -
    customer_data["first_purchase"]
).dt.days

# Average order value
customer_data["average_order_value"] = (
    customer_data["monetary"] /
    customer_data["frequency"]
)

# Future order count
future_frequency = future.groupby(
    "customer_unique_id"
)["order_id"].nunique()

customer_data["future_orders"] = (
    customer_data["customer_unique_id"]
    .map(future_frequency)
    .fillna(0)
)

# Target
customer_data["repeat_purchase"] = (
    customer_data["future_orders"] > 0
).astype(int)

# Save dataset
customer_data.to_csv(
    "../datasets/cleaned/repeat_purchase_ml_dataset.csv",
    index=False
)

print("Repeat Purchase ML Dataset Created!")

print("\nDataset Shape:")
print(customer_data.shape)

print("\nTarget Distribution:")
print(customer_data["repeat_purchase"].value_counts())

print("\nTarget Percentage:")
print(
    customer_data["repeat_purchase"].value_counts(
        normalize=True
    ) * 100
)

print("\nFirst 5 Records:")
print(customer_data.head())