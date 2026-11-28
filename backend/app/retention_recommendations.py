import pandas as pd

# Load retention dataset
df = pd.read_csv(
    "../datasets/cleaned/customer_retention_risk.csv"
)

# Recommendation function
def generate_recommendation(row):

    risk = row["retention_risk"]
    segment = row["customer_segment"]

    if risk == "High Risk":
        return "Send win-back offer and personalised discount"

    elif risk == "Medium Risk":
        return "Send re-engagement email and special offers"

    elif risk == "Low Risk":
        return "Provide product recommendations and loyalty points"

    else:
        return "Reward customer with exclusive benefits"


# Generate recommendations
df["retention_recommendation"] = df.apply(
    generate_recommendation,
    axis=1
)


# Recommendation distribution
print("\n========== RETENTION RECOMMENDATIONS ==========")

print(
    df["retention_recommendation"].value_counts()
)


# Segment-wise recommendations
print("\n========== SEGMENT-WISE RECOMMENDATIONS ==========")

print(
    df.groupby("customer_segment")[
        "retention_recommendation"
    ].first()
)


# Save final dataset
df.to_csv(
    "../datasets/cleaned/customer_retention_recommendations.csv",
    index=False
)

print("\nRecommendations generated successfully!")

print("\nFirst 10 Records:")

print(
    df[
        [
            "customer_id",
            "customer_segment",
            "retention_risk",
            "retention_recommendation"
        ]
    ].head(10)
)