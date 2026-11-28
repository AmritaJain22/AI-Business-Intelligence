import pandas as pd

# Load dataset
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

df = df.drop_duplicates(subset="order_id")

# Observation cutoff
cutoff = pd.Timestamp("2017-11-30 23:59:59")

# Historical customers
historical = df[
    df["order_purchase_timestamp"] <= cutoff
]

# Future transactions
future = df[
    df["order_purchase_timestamp"] > cutoff
]

# Customer IDs in historical period
customers = historical["customer_unique_id"].unique()

print("Total Historical Customers:", len(customers))

# Analyse different windows
for days in [90, 180, 270]:

    end_date = cutoff + pd.Timedelta(days=days)

    future_window = future[
        future["order_purchase_timestamp"] <= end_date
    ]

    future_customers = future_window[
        "customer_unique_id"
    ].unique()

    repeat_customers = len(
        set(customers).intersection(set(future_customers))
    )

    churned_customers = len(customers) - repeat_customers

    churn_rate = (
        churned_customers / len(customers)
    ) * 100

    print(f"\nPrediction Window: {days} Days")
    print("Repeat Customers:", repeat_customers)
    print("Inactive Customers:", churned_customers)
    print("Inactivity Rate:", round(churn_rate, 2), "%")