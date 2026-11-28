import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load retention dataset
df = pd.read_csv(
    "../datasets/cleaned/customer_retention_risk.csv"
)

# Create output folder
import os

os.makedirs("../datasets/cleaned/retention_charts", exist_ok=True)

output_path = "../datasets/cleaned/retention_charts"


# 1. Retention Risk Distribution

risk_counts = df["retention_risk"].value_counts()

plt.figure(figsize=(9, 5))

risk_counts.plot(
    kind="bar",
    edgecolor="black"
)

plt.title("Customer Retention Risk Distribution")
plt.xlabel("Retention Risk")
plt.ylabel("Number of Customers")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    f"{output_path}/retention_risk_distribution.png"
)

plt.show()


# 2. Retention Risk Pie Chart

plt.figure(figsize=(8, 8))

plt.pie(
    risk_counts,
    labels=risk_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Customer Retention Risk Percentage")
plt.tight_layout()

plt.savefig(
    f"{output_path}/retention_risk_pie.png"
)

plt.show()


# 3. Segment-wise Risk Analysis

risk_table = pd.crosstab(
    df["customer_segment"],
    df["retention_risk"]
)

plt.figure(figsize=(10, 6))

sns.heatmap(
    risk_table,
    annot=True,
    fmt="d",
    cmap="YlOrRd"
)

plt.title("Customer Segment vs Retention Risk")
plt.xlabel("Retention Risk")
plt.ylabel("Customer Segment")
plt.tight_layout()

plt.savefig(
    f"{output_path}/segment_risk_heatmap.png"
)

plt.show()


# 4. Average Recency by Risk Category

recency_data = df.groupby(
    "retention_risk"
)["recency"].mean().sort_values()

plt.figure(figsize=(9, 5))

recency_data.plot(
    kind="bar",
    edgecolor="black"
)

plt.title("Average Recency by Retention Risk")
plt.xlabel("Retention Risk")
plt.ylabel("Average Recency (Days)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    f"{output_path}/average_recency_by_risk.png"
)

plt.show()


print("\nAll Retention Visualizations Created Successfully!")