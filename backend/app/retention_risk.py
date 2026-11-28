import pandas as pd

# 1. Load customer segmentation dataset
df = pd.read_csv("../datasets/cleaned/customer_segments.csv")

print("Customer Dataset Loaded!")
print("Total Customers:", len(df))


# 2. Create retention risk function

def calculate_retention_risk(row):

    recency = row["recency"]
    segment = row["customer_segment"]

    if segment == "Lost Customers" or recency >= 400:
        return "High Risk"

    elif segment == "At Risk" or recency >= 220:
        return "Medium Risk"

    elif segment == "Need Attention" or recency >= 120:
        return "Low Risk"

    else:
        return "Active/Loyal"


# 3. Apply risk classification

df["retention_risk"] = df.apply(
    calculate_retention_risk,
    axis=1
)


# 4. Create numerical risk score

risk_scores = {
    "High Risk": 4,
    "Medium Risk": 3,
    "Low Risk": 2,
    "Active/Loyal": 1
}

df["risk_score"] = df["retention_risk"].map(risk_scores)


# 5. Customer retention risk distribution

print("\n========== RETENTION RISK DISTRIBUTION ==========")

print(df["retention_risk"].value_counts())


# 6. Risk percentage

print("\n========== RISK PERCENTAGE ==========")

print(
    (df["retention_risk"].value_counts(normalize=True) * 100).round(2)
)


# 7. Segment-wise risk analysis

print("\n========== SEGMENT-WISE RISK ANALYSIS ==========")

risk_analysis = pd.crosstab(
    df["customer_segment"],
    df["retention_risk"]
)

print(risk_analysis)


# 8. Save final dataset

df.to_csv(
    "../datasets/cleaned/customer_retention_risk.csv",
    index=False
)

print("\nCustomer Retention Risk Dataset Saved Successfully!")

print("\nFinal Dataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())