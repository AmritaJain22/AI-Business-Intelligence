import pandas as pd
from pathlib import Path

# Get the datasets folder path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "datasets"

# List of CSV files
files = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_products_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv"
]

# Load and inspect each dataset
for file in files:

    file_path = DATASET_PATH / file

    try:
        df = pd.read_csv(file_path)

        print("\n" + "=" * 60)
        print("FILE:", file)
        print("=" * 60)

        print("Shape:", df.shape)

        print("\nColumns:")
        print(df.columns.tolist())

        print("\nFirst 5 Rows:")
        print(df.head())

    except FileNotFoundError:
        print(f"File not found: {file}")