import pandas as pd

# Load dataset
df = pd.read_csv(
    "../datasets/cleaned/master_business_dataset.csv"
)

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Remove cancelled and unavailable orders
df = df[
    ~df["order_status"].isin(["canceled", "unavailable"])
].copy()

# One row per order
df = df.drop_duplicates(subset="order_id")

# Customer purchase frequency
customer_data = df.groupby(
    "customer_unique_id"
).agg(
    frequency=("order_id", "nunique"),
    monetary=("total_payment", "sum")
).reset_index()

# Repeat purchase label
customer_data["repeat_purchase"] = (
    customer_data["frequency"] > 1
).astype(int)

# Frequency distribution
print("Purchase Frequency Distribution:")
print(customer_data["frequency"].value_counts().sort_index())

# Repeat purchase distribution
print("\nRepeat Purchase Distribution:")
print(customer_data["repeat_purchase"].value_counts())

# Percentages
print("\nRepeat Purchase Percentage:")
print(
    customer_data["repeat_purchase"].value_counts(
        normalize=True
    ) * 100
)

# Average spending comparison
print("\nAverage Spending by Customer Type:")
print(
    customer_data.groupby("repeat_purchase")["monetary"].mean()
)

# Save dataset
customer_data.to_csv(
    "../datasets/cleaned/repeat_purchase_dataset.csv",
    index=False
)

print("\nRepeat Purchase Analysis Completed!")