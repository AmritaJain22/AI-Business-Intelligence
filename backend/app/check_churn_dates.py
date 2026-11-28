import pandas as pd

df = pd.read_csv(
    "../datasets/cleaned/master_business_dataset.csv"
)

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

print("Order Status Distribution:")
print(df["order_status"].value_counts())

print("\nMinimum Purchase Date:")
print(df["order_purchase_timestamp"].min())

print("\nMaximum Purchase Date:")
print(df["order_purchase_timestamp"].max())

print("\nMonthly Orders:")

df["month"] = df["order_purchase_timestamp"].dt.to_period("M")

print(df.groupby("month")["order_id"].nunique())