import pandas as pd

# Load RFM dataset
rfm = pd.read_csv("../datasets/cleaned/rfm_analysis.csv")

# Load customer segmentation dataset
segments = pd.read_csv("../datasets/cleaned/customer_segments.csv")

print("\n========== RFM DATASET ==========")

print("Shape:", rfm.shape)

print("\nColumns:")
print(rfm.columns.tolist())

print("\nFirst 5 Records:")
print(rfm.head())

print("\n========== CUSTOMER SEGMENTS ==========")

print("Shape:", segments.shape)

print("\nColumns:")
print(segments.columns.tolist())

print("\nFirst 5 Records:")
print(segments.head())