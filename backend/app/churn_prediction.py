import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(
    DATA_PATH / "master_business_dataset.csv"
)

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
orders = df.groupby("order_id").agg(
    customer_id=("customer_unique_id", "first"),
    order_date=("order_purchase_timestamp", "first"),
    revenue=("total_payment", "first")
).reset_index()

# Define observation windows
dataset_end = orders["order_date"].max()

prediction_date = dataset_end - pd.Timedelta(days=90)

feature_start = prediction_date - pd.DateOffset(months=12)

# Historical data for features
feature_data = orders[
    (orders["order_date"] >= feature_start) &
    (orders["order_date"] < prediction_date)
].copy()

# Future data for churn labels
future_data = orders[
    (orders["order_date"] >= prediction_date) &
    (orders["order_date"] <= dataset_end)
].copy()

# Customer features
customer_features = feature_data.groupby("customer_id").agg(
    total_orders=("order_id", "nunique"),
    total_spending=("revenue", "sum"),
    last_purchase=("order_date", "max"),
    first_purchase=("order_date", "min")
).reset_index()

# Calculate recency using prediction date
customer_features["recency"] = (
    prediction_date - customer_features["last_purchase"]
).dt.days

customer_features["customer_lifetime"] = (
    customer_features["last_purchase"] -
    customer_features["first_purchase"]
).dt.days

# Customers who purchased during the future period
future_customers = set(future_data["customer_id"].unique())

# Create target variable
customer_features["churn"] = (
    ~customer_features["customer_id"].isin(future_customers)
).astype(int)

# Features and target
features = [
    "total_orders",
    "total_spending",
    "recency",
    "customer_lifetime"
]

X = customer_features[features]
y = customer_features["churn"]

print("\nChurn Distribution:")
print(y.value_counts())

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

y_probability = model.predict_proba(X_test)[:, 1]

# Evaluation
print("\n========== IMPROVED CHURN MODEL ==========")

print("Accuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nROC-AUC Score:")
print(roc_auc_score(y_test, y_probability))

# Save predictions
customer_features["churn_probability"] = (
    model.predict_proba(X)[:, 1]
)

customer_features["predicted_churn"] = model.predict(X)

customer_features.to_csv(
    DATA_PATH / "churn_predictions.csv",
    index=False
)

print("\nImproved churn predictions saved successfully!")