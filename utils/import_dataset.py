
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env")

# Create database connection
engine = create_engine(DATABASE_URL)

# CSV file and corresponding MySQL table
DATASETS = {
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "product_category_translation": "product_category_name_translation.csv"
}

DATA_FOLDER = "data/processed"
BATCH_SIZE = 5000


def import_dataset(table_name, file_name):
    file_path = os.path.join(DATA_FOLDER, file_name)

    print(f"\nImporting {table_name}...")

    total_imported = 0

    for chunk in pd.read_csv(file_path, chunksize=BATCH_SIZE):

        chunk.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False,
            method="multi"
        )

        total_imported += len(chunk)

        print(f"Imported {total_imported:,} rows into {table_name}")

    print(f"Completed {table_name}: {total_imported:,} rows")


def main():
    try:
        for table_name, file_name in DATASETS.items():
            import_dataset(table_name, file_name)

        print("\nAll datasets imported successfully!")

    except Exception as e:
        print("\nImport failed!")
        print(f"Error: {e}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
