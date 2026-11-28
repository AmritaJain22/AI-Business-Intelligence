import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "datasets"
CLEANED_PATH = DATASET_PATH / "cleaned"

# Create cleaned folder
CLEANED_PATH.mkdir(exist_ok=True)

# Load datasets
orders = pd.read_csv(DATASET_PATH / "olist_orders_dataset.csv")
customers = pd.read_csv(DATASET_PATH / "olist_customers_dataset.csv")
items = pd.read_csv(DATASET_PATH / "olist_order_items_dataset.csv")
products = pd.read_csv(DATASET_PATH / "olist_products_dataset.csv")
payments = pd.read_csv(DATASET_PATH / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(DATASET_PATH / "olist_order_reviews_dataset.csv")


# 1. Convert order date columns
order_date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in order_date_columns:
    orders[column] = pd.to_datetime(orders[column], errors="coerce")


# 2. Convert item shipping date
items["shipping_limit_date"] = pd.to_datetime(
    items["shipping_limit_date"], errors="coerce"
)


# 3. Convert review dates
reviews["review_creation_date"] = pd.to_datetime(
    reviews["review_creation_date"], errors="coerce"
)

reviews["review_answer_timestamp"] = pd.to_datetime(
    reviews["review_answer_timestamp"], errors="coerce"
)


# 4. Handle missing product categories
products["product_category_name"] = (
    products["product_category_name"].fillna("Unknown")
)


# 5. Handle missing review comments
reviews["review_comment_title"] = (
    reviews["review_comment_title"].fillna("")
)

reviews["review_comment_message"] = (
    reviews["review_comment_message"].fillna("")
)


# 6. Save cleaned datasets
cleaned_datasets = {
    "orders": orders,
    "customers": customers,
    "order_items": items,
    "products": products,
    "payments": payments,
    "reviews": reviews
}

for name, df in cleaned_datasets.items():

    output_file = CLEANED_PATH / f"{name}_cleaned.csv"

    df.to_csv(output_file, index=False)

    print(f"{name} cleaned and saved successfully!")

print("\nAll datasets cleaned successfully!")