import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Calculate category-wise revenue
category_sales = df.groupby("product_category_name").agg(
    total_revenue=("price", "sum"),
    total_products_sold=("order_item_id", "count")
).reset_index()

# Sort by revenue
category_sales = category_sales.sort_values(
    by="total_revenue",
    ascending=False
)

# Select top 10 categories
top_categories = category_sales.head(10)

print("\n========== TOP 10 PRODUCT CATEGORIES ==========")

print(top_categories.to_string(index=False))

# Visualization
plt.figure(figsize=(12, 6))

plt.barh(
    top_categories["product_category_name"],
    top_categories["total_revenue"]
)

plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Product Category")
plt.gca().invert_yaxis()

plt.tight_layout()

plt.savefig(DATA_PATH / "top_categories.png")

plt.show()