
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw/olist_dataset")
PROCESSED_DIR = Path("data/processed")

expected_rows = {
    "olist_customers_dataset.csv": 99441,
    "olist_geolocation_dataset.csv": 738332,
    "olist_order_items_dataset.csv": 112650,
    "olist_order_payments_dataset.csv": 103886,
    "olist_order_reviews_dataset.csv": 99224,
    "olist_orders_dataset.csv": 99441,
    "olist_products_dataset.csv": 32951,
    "olist_sellers_dataset.csv": 3095,
    "product_category_name_translation.csv": 71
}

zip_columns = {
    "olist_customers_dataset.csv": "customer_zip_code_prefix",
    "olist_geolocation_dataset.csv": "geolocation_zip_code_prefix",
    "olist_sellers_dataset.csv": "seller_zip_code_prefix"
}

print("=" * 70)
print("QUERYMIND - PROCESSED DATA VERIFICATION")
print("=" * 70)

all_passed = True

for filename, expected_count in expected_rows.items():

    raw_file = RAW_DIR / filename
    processed_file = PROCESSED_DIR / filename

    raw = pd.read_csv(
        raw_file,
        dtype={zip_columns[filename]: "string"}
        if filename in zip_columns else None
    )

    processed = pd.read_csv(
        processed_file,
        dtype={zip_columns[filename]: "string"}
        if filename in zip_columns else None
    )

    row_check = len(processed) == expected_count
    column_check = list(raw.columns) == list(processed.columns)

    print(f"\n{filename}")
    print(f"Expected rows: {expected_count:,}")
    print(f"Actual rows:   {len(processed):,}")
    print(f"Row count:     {'PASS' if row_check else 'FAIL'}")
    print(f"Columns:       {'PASS' if column_check else 'FAIL'}")

    if filename in zip_columns:
        column = zip_columns[filename]

        raw_zeros = raw[column].str.startswith("0").sum()
        processed_zeros = processed[column].str.startswith("0").sum()

        print(f"Raw ZIP prefixes starting with 0: {raw_zeros:,}")
        print(f"Processed ZIP prefixes starting with 0: {processed_zeros:,}")

        # These tables were not deduplicated.
        if filename != "olist_geolocation_dataset.csv":
            zip_check = raw[column].equals(processed[column])
            print(f"ZIP preservation: {'PASS' if zip_check else 'FAIL'}")
            all_passed = all_passed and zip_check

    all_passed = all_passed and row_check and column_check

print("\n" + "=" * 70)
print(f"OVERALL RESULT: {'ALL CHECKS PASSED' if all_passed else 'CHECKS FAILED'}")
print("=" * 70)
