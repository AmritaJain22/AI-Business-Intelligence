import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load RFM dataset
rfm = pd.read_csv(DATA_PATH / "rfm_analysis.csv")

# Assign RFM scores
# Lower recency = higher score
rfm["R_score"] = pd.qcut(
    rfm["recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

# Higher frequency = higher score
rfm["F_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Higher monetary value = higher score
rfm["M_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Calculate combined RFM score
rfm["RFM_score"] = (
    rfm["R_score"] +
    rfm["F_score"] +
    rfm["M_score"]
)

# Customer segmentation
def segment_customer(row):

    r = row["R_score"]
    f = row["F_score"]
    m = row["M_score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif f >= 4 and r >= 3:
        return "Loyal Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif r <= 2 and f <= 2:
        return "Lost Customers"

    else:
        return "Need Attention"


rfm["customer_segment"] = rfm.apply(
    segment_customer,
    axis=1
)

# Display results
print("\n========== CUSTOMER SEGMENTATION ==========")

print(
    rfm[
        [
            "customer_id",
            "R_score",
            "F_score",
            "M_score",
            "RFM_score",
            "customer_segment"
        ]
    ].head(10).to_string(index=False)
)

# Segment summary
print("\n========== SEGMENT SUMMARY ==========")

segment_summary = rfm["customer_segment"].value_counts()

print(segment_summary)

# Save segmented dataset
output_path = DATA_PATH / "customer_segments.csv"

rfm.to_csv(output_path, index=False)

print("\nCustomer segmentation completed!")
print("Saved at:", output_path)