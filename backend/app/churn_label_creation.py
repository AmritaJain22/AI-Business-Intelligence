import pandas as pd

# Load customer features
df = pd.read_csv(
    "../datasets/cleaned/churn_customer_features.csv"
)

# Convert last purchase date
df["last_purchase"] = pd.to_datetime(df["last_purchase"])

# Define churn threshold
CHURN_DAYS = 180

# Create churn labels
df["churn"] = (
    df["recency"] > CHURN_DAYS
).astype(int)

# Display churn distribution
print("Churn Label Distribution:")
print(df["churn"].value_counts())

# Display percentages
print("\nChurn Percentage:")
print(df["churn"].value_counts(normalize=True) * 100)

# Save dataset
df.to_csv(
    "../datasets/cleaned/churn_labeled_dataset.csv",
    index=False
)

print("\nChurn Labels Created Successfully!")
print("\nFinal Dataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())