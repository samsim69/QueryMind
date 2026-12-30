
from pathlib import Path
import pandas as pd

# Location of the original CSV files
DATA_DIR = Path("data/raw/olist_dataset")

# All nine dataset files
csv_files = sorted(DATA_DIR.glob("*.csv"))

print("=" * 70)
print("QUERYMIND - OLIST DATASET INSPECTION")
print("=" * 70)

for file in csv_files:
    df = pd.read_csv(file)

    print(f"\nDataset: {file.name}")
    print("-" * 70)

    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn names:")
    print(list(df.columns))

    print("\nMissing values:")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.any() else "No missing values")

    print(f"\nDuplicate rows: {df.duplicated().sum():,}")

print("\n" + "=" * 70)
print("INSPECTION COMPLETE")
print("=" * 70)


print("\n" + "=" * 70)
print("QUERYMIND - ADDITIONAL DATA QUALITY CHECKS")
print("=" * 70)

# 1. Investigate geolocation duplicates
geo = pd.read_csv(DATA_DIR / "olist_geolocation_dataset.csv")

print("\n1. GEOLOCATION DUPLICATE ANALYSIS")

print(
    "Exact duplicate rows:",
    geo.duplicated().sum()
)

print(
    "Duplicate ZIP prefixes:",
    geo.duplicated(subset=["geolocation_zip_code_prefix"]).sum()
)

print(
    "Duplicate ZIP + coordinates:",
    geo.duplicated(
        subset=[
            "geolocation_zip_code_prefix",
            "geolocation_lat",
            "geolocation_lng"
        ]
    ).sum()
)

# 2. Investigate missing order timestamps
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")

print("\n2. ORDER STATUS ANALYSIS")

print("\nNumber of orders by status:")
print(orders["order_status"].value_counts(dropna=False))

timestamp_columns = [
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

print("\nMissing timestamps grouped by order status:")
print(
    orders.groupby("order_status")[timestamp_columns]
    .agg(lambda column: column.isna().sum())
)

# 3. Investigate missing product information
products = pd.read_csv(DATA_DIR / "olist_products_dataset.csv")

print("\n3. PRODUCT DATA ANALYSIS")

print("Products with missing information:")

print(
    products.isnull().sum()[products.isnull().sum() > 0]
)

print("\n" + "=" * 70)
print("ADDITIONAL CHECKS COMPLETE")
print("=" * 70)
