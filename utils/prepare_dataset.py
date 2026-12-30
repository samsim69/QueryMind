
from pathlib import Path
import pandas as pd

# Define source and destination folders
RAW_DIR = Path("data/raw/olist_dataset")
PROCESSED_DIR = Path("data/processed")

# Create the destination folder if it doesn't exist
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Postal-code columns must remain strings.
# Otherwise, leading zeros could be lost.
ZIP_COLUMNS = {
    "olist_customers_dataset.csv": {
        "customer_zip_code_prefix": "string"
    },
    "olist_geolocation_dataset.csv": {
        "geolocation_zip_code_prefix": "string"
    },
    "olist_sellers_dataset.csv": {
        "seller_zip_code_prefix": "string"
    }
}

print("=" * 70)
print("QUERYMIND - DATASET PREPARATION")
print("=" * 70)

for file in sorted(RAW_DIR.glob("*.csv")):

    # Read the original dataset
    dtype_config = ZIP_COLUMNS.get(file.name, {})
    df = pd.read_csv(file, dtype=dtype_config)

    original_rows = len(df)

    # Remove exact duplicates only from geolocation
    if file.name == "olist_geolocation_dataset.csv":
        df = df.drop_duplicates()

    # Save the prepared dataset
    output_path = PROCESSED_DIR / file.name
    df.to_csv(output_path, index=False)

    print(f"\nDataset: {file.name}")
    print(f"Original rows: {original_rows:,}")
    print(f"Prepared rows: {len(df):,}")
    print(f"Rows removed: {original_rows - len(df):,}")
    print(f"Saved to: {output_path}")

print("\n" + "=" * 70)
print("DATASET PREPARATION COMPLETE")
print("=" * 70)
