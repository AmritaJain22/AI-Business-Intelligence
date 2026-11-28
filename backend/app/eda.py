import pandas as pd
from pathlib import Path

# Dataset folder path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "datasets"

# Load datasets
datasets = {
    "Orders": "olist_orders_dataset.csv",
    "Customers": "olist_customers_dataset.csv",
    "Order Items": "olist_order_items_dataset.csv",
    "Products": "olist_products_dataset.csv",
    "Payments": "olist_order_payments_dataset.csv",
    "Reviews": "olist_order_reviews_dataset.csv"
}

# Perform EDA
for name, file in datasets.items():

    df = pd.read_csv(DATASET_PATH / file)

    print("\n" + "=" * 60)
    print(f"EDA REPORT: {name}")
    print("=" * 60)

    # Dataset dimensions
    print("\nDataset Shape:", df.shape)

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate Rows:", df.duplicated().sum())

    # Data types
    print("\nData Types:")
    print(df.dtypes)

    # Statistical summary
    print("\nStatistical Summary:")
    print(df.describe(include="all"))