import pandas as pd

# Load customer segmentation dataset
df = pd.read_csv("../datasets/cleaned/customer_segments.csv")

# 1. Customer count in each segment
print("\n========== CUSTOMER SEGMENT DISTRIBUTION ==========")

print(df["customer_segment"].value_counts())


# 2. Recency statistics
print("\n========== RECENCY STATISTICS ==========")

print(df["recency"].describe())


# 3. Average RFM metrics for each segment
print("\n========== SEGMENT-WISE ANALYSIS ==========")

segment_analysis = df.groupby("customer_segment").agg(
    total_customers=("customer_id", "count"),
    avg_recency=("recency", "mean"),
    avg_frequency=("frequency", "mean"),
    avg_monetary=("monetary", "mean")
).round(2)

print(segment_analysis)


# 4. Recency distribution
print("\n========== RECENCY QUANTILES ==========")

print(df["recency"].quantile([0.25, 0.50, 0.75, 0.90, 0.95]))


# 5. Save analysis
segment_analysis.to_csv(
    "../datasets/cleaned/retention_segment_analysis.csv"
)

print("\nAnalysis saved successfully!")