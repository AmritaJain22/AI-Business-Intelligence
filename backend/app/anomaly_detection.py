import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset to avoid duplicate orders
orders = df.groupby("order_id").agg(
    total_payment=("total_payment", "first"),
    total_items=("order_item_id", "count"),
    delivery_days=("delivery_days", "first")
).reset_index()

# Handle missing values
orders["delivery_days"] = orders["delivery_days"].fillna(
    orders["delivery_days"].median()
)

# Features for anomaly detection
features = orders[
    ["total_payment", "total_items", "delivery_days"]
]

# Build Isolation Forest model
model = IsolationForest(
    contamination=0.02,
    random_state=42
)

# Train and predict
orders["anomaly"] = model.fit_predict(features)

# -1 = Anomaly, 1 = Normal
orders["anomaly_status"] = orders["anomaly"].map({
    1: "Normal",
    -1: "Anomaly"
})

# Display results
print("\n========== ANOMALY DETECTION ==========")

print("\nAnomaly Distribution:")
print(orders["anomaly_status"].value_counts())

print("\nDetected Anomalies:")
print(
    orders[orders["anomaly_status"] == "Anomaly"]
    .sort_values("total_payment", ascending=False)
    .head(10)
)

# Save results
orders.to_csv(
    DATA_PATH / "anomaly_detection_results.csv",
    index=False
)

# Visualization
plt.figure(figsize=(10, 6))

normal = orders[orders["anomaly"] == 1]
anomalies = orders[orders["anomaly"] == -1]

plt.scatter(
    normal["total_payment"],
    normal["delivery_days"],
    label="Normal Orders",
    alpha=0.5
)

plt.scatter(
    anomalies["total_payment"],
    anomalies["delivery_days"],
    label="Anomalies",
    alpha=0.8
)

plt.title("Anomaly Detection in Business Transactions")
plt.xlabel("Total Payment")
plt.ylabel("Delivery Days")
plt.legend()
plt.tight_layout()

plt.savefig(DATA_PATH / "anomaly_detection.png")
plt.show()

print("\nAnomaly detection completed successfully!")