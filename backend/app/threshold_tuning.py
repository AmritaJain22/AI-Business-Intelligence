import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score
)

# Load dataset
df = pd.read_csv("../datasets/cleaned/repeat_purchase_ml_dataset.csv")

# Features
X = df[
    [
        "frequency",
        "monetary",
        "recency",
        "customer_lifetime_days",
        "average_order_value"
    ]
]

y = df["repeat_purchase"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Logistic Regression
model = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(
        class_weight="balanced",
        max_iter=1000
    ))
])

# Train
model.fit(X_train, y_train)

# Prediction probabilities
y_prob = model.predict_proba(X_test)[:, 1]

print("\nTHRESHOLD TUNING RESULTS")

results = []

for threshold in [0.50, 0.30, 0.20, 0.10, 0.05, 0.01]:

    y_pred = (y_prob >= threshold).astype(int)

    precision = precision_score(
        y_test, y_pred, zero_division=0
    )

    recall = recall_score(
        y_test, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    results.append({
        "Threshold": threshold,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

results_df = pd.DataFrame(results)

print(results_df.to_string(index=False))

print(
    "\nPR-AUC:",
    average_precision_score(y_test, y_prob)
)