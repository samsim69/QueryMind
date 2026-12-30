
from sqlalchemy import inspect
from database.connection import engine

inspector = inspect(engine)

tables = inspector.get_table_names()

print("\nQUERYMIND DATABASE SCHEMA")
print("=" * 60)

for table in tables:
    print(f"\nTABLE: {table}")
    print("-" * 60)

    columns = inspector.get_columns(table)

    for column in columns:
        print(
            f"Column: {column['name']:<40} "
            f"Type: {column['type']}"
        )

    foreign_keys = inspector.get_foreign_keys(table)

    if foreign_keys:
        print("\nForeign Keys:")

        for fk in foreign_keys:
            print(
                f"{fk['constrained_columns']} "
                f"-> {fk['referred_table']}."
                f"{fk['referred_columns']}"
            )
