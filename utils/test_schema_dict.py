
from ai.schema_context import get_database_schema_dict


schema = get_database_schema_dict()

print("\nDATABASE SCHEMA DICTIONARY")
print("=" * 60)

for table, columns in schema.items():

    print(f"\nTable: {table}")

    for column in sorted(columns):
        print(f"  - {column}")

print("\n" + "=" * 60)
print("Total tables:", len(schema))
