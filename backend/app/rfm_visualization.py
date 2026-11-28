import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load segmented customer data
df = pd.read_csv(DATA_PATH / "customer_segments.csv")

# Count customers in each segment
segment_counts = df["customer_segment"].value_counts()

print("\n========== CUSTOMER SEGMENT DISTRIBUTION ==========")
print(segment_counts)

# 1. Pie Chart
plt.figure(figsize=(9, 7))

plt.pie(
    segment_counts,
    labels=segment_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Customer Segment Distribution")
plt.tight_layout()

plt.savefig(DATA_PATH / "customer_segment_pie.png")
plt.show()


# 2. Bar Chart
plt.figure(figsize=(10, 6))

plt.bar(
    segment_counts.index,
    segment_counts.values
)

plt.title("Number of Customers in Each Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")
plt.xticks(rotation=30, ha="right")

plt.tight_layout()

plt.savefig(DATA_PATH / "customer_segment_bar.png")
plt.show()

print("\nCustomer segmentation charts saved successfully!")