
from sqlalchemy import inspect

from database.connection import engine


# =========================================
# 1. TABLE DESCRIPTIONS
# =========================================

TABLE_DESCRIPTIONS = {
    "customers": (
        "Customer records. customer_id identifies a customer record, "
        "while customer_unique_id identifies the same customer across "
        "multiple orders."
    ),

    "orders": (
        "Order records. Each order has one customer_id and an order_id. "
        "An order can contain multiple order items and payment records."
    ),

    "order_items": (
        "Individual products purchased within orders. An order can have "
        "multiple order items. Contains product price and freight charges."
    ),

    "order_payments": (
        "Payment records associated with orders. An order can have "
        "multiple payment records, such as installments. payment_value "
        "represents the amount paid in each payment record."
    ),

    "order_reviews": (
        "Customer reviews associated with orders. An order may have "
        "multiple review records."
    ),

    "products": (
        "Product catalogue containing product information and category names."
    ),

    "sellers": (
        "Seller records containing seller information."
    ),

    "geolocation": (
        "Geolocation information associated with Brazilian postal code prefixes."
    ),

    "product_category_translation": (
        "Maps Portuguese product category names to their English translations."
    )
}


# =========================================
# 2. IMPORTANT COLUMN DESCRIPTIONS
# =========================================

COLUMN_DESCRIPTIONS = {
    "customers": {
        "customer_id": "Identifier for a customer record.",
        "customer_unique_id": (
            "Unique customer identifier across multiple orders. "
            "Use this when analysing customers across their order history."
        )
    },

    "orders": {
        "order_id": "Unique identifier for an order.",
        "customer_id": "Identifies the customer who placed the order.",
        "order_status": "Current or recorded status of the order."
    },

    "order_items": {
        "order_id": "Identifies the order containing this item.",
        "product_id": "Identifies the purchased product.",
        "seller_id": "Identifies the seller of the item.",
        "price": "Price of the individual product item.",
        "freight_value": "Shipping charge associated with the item."
    },

    "order_payments": {
        "order_id": "Identifies the order associated with the payment.",
        "payment_value": "Amount paid in this individual payment record.",
        "payment_type": "Payment method, such as credit_card or boleto.",
        "payment_installments": "Number of payment installments."
    },

    "order_reviews": {
        "order_id": "Identifies the order associated with the review.",
        "review_score": "Customer rating given to the order."
    },

    "products": {
        "product_id": "Unique identifier for a product.",
        "product_category_name": (
            "Product category name, originally stored in Portuguese."
        )
    },

    "sellers": {
        "seller_id": "Unique identifier for a seller."
    },

    "product_category_translation": {
        "product_category_name": "Original Portuguese category name.",
        "product_category_name_english": "English product category name."
    }
}


# =========================================
# 3. DATABASE RELATIONSHIPS
# =========================================

KNOWN_RELATIONSHIPS = [
    "customers.customer_id = orders.customer_id",

    "orders.order_id = order_items.order_id",

    "products.product_id = order_items.product_id",

    "sellers.seller_id = order_items.seller_id",

    "orders.order_id = order_payments.order_id",

    "orders.order_id = order_reviews.order_id",

    "products.product_category_name = "
    "product_category_translation.product_category_name"
]


# =========================================
# 4. BUSINESS RULES
# =========================================

BUSINESS_RULES = [
    (
        "Total amount paid by customers must use "
        "SUM(order_payments.payment_value)."
    ),

    (
        "Product item sales must use SUM(order_items.price). "
        "Do not automatically include freight_value in product sales."
    ),

    (
        "Customer-level analysis across multiple orders should generally "
        "group by customers.customer_unique_id, not customer_id."
    ),

    (
        "Use COUNT(DISTINCT orders.order_id) when counting orders "
        "after joining tables that may contain multiple rows per order."
    ),

    (
        "An order can have multiple order_items records and multiple "
        "order_payments records."
    ),

    (
        "Do not directly join order_items and order_payments and then "
        "sum their monetary columns without accounting for row multiplication. "
        "Aggregate each table separately when necessary."
    ),

    (
        "Use product_category_translation.product_category_name_english "
        "when English product category names are requested."
    ),

    (
        "Payment method values use database values such as credit_card "
        "and boleto. Do not assume display labels such as Credit Card."
    ),

    (
        "Only use columns and tables that actually exist in the database schema."
    )
]


# =========================================
# 5. GENERATE DATABASE SCHEMA
# =========================================

def get_database_schema():
    """Retrieve database schema with business descriptions."""

    inspector = inspect(engine)

    schema = []

    schema.append("DATABASE TABLES AND COLUMNS")
    schema.append("=" * 50)

    for table in inspector.get_table_names():

        table_lower = table.lower()

        schema.append(f"\nTABLE: {table}")

        description = TABLE_DESCRIPTIONS.get(
            table_lower,
            "No additional table description available."
        )

        schema.append(f"DESCRIPTION: {description}")

        # Retrieve columns
        columns = inspector.get_columns(table)

        schema.append("COLUMNS:")

        for column in columns:

            column_name = column["name"]
            column_type = column["type"]

            column_description = COLUMN_DESCRIPTIONS.get(
                table_lower,
                {}
            ).get(column_name.lower(), "")

            column_info = (
                f"  - {column_name}: {column_type}"
            )

            if column_description:
                column_info += f" | {column_description}"

            schema.append(column_info)

        # Retrieve actual foreign keys
        foreign_keys = inspector.get_foreign_keys(table)

        if foreign_keys:

            schema.append("FOREIGN KEY RELATIONSHIPS:")

            for fk in foreign_keys:

                source_columns = ", ".join(
                    fk["constrained_columns"]
                )

                target_columns = ", ".join(
                    fk["referred_columns"]
                )

                schema.append(
                    f"  - {source_columns} references "
                    f"{fk['referred_table']}({target_columns})"
                )


    # Add known relationships, including relationships that
    # may not be enforced as database foreign keys.
    schema.append("\nKNOWN DATABASE RELATIONSHIPS")
    schema.append("=" * 50)

    for relationship in KNOWN_RELATIONSHIPS:
        schema.append(f"- {relationship}")


    # Add business definitions
    schema.append("\nBUSINESS DEFINITIONS AND QUERY RULES")
    schema.append("=" * 50)

    for rule in BUSINESS_RULES:
        schema.append(f"- {rule}")


    return "\n".join(schema)


# =========================================
# 6. STRUCTURED DATABASE SCHEMA
# =========================================

def get_database_schema_dict():
    """Retrieve database schema as a structured dictionary."""

    inspector = inspect(engine)

    schema = {}

    for table in inspector.get_table_names():

        columns = inspector.get_columns(table)

        schema[table.lower()] = {
            column["name"].lower()
            for column in columns
        }

    return schema
