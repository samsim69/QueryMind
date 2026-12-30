
import sqlglot
from sqlglot import exp


queries = {
    "Valid LIMIT": """
        SELECT customer_id FROM customers LIMIT 10
    """,
    "Negative LIMIT": """
        SELECT customer_id FROM customers LIMIT -10
    """,
    "Valid OFFSET": """
        SELECT customer_id FROM customers LIMIT 10 OFFSET 20
    """,
    "Negative OFFSET": """
        SELECT customer_id FROM customers LIMIT 10 OFFSET -5
    """,
    "String LIMIT": """
        SELECT customer_id FROM customers LIMIT 'ten'
    """
}


for name, query in queries.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    parsed = sqlglot.parse_one(query, read="mysql")

    limit = parsed.args.get("limit")
    offset = parsed.args.get("offset")

    if limit:
        print("\nLIMIT:")
        print("Expression:", limit)
        print("Expression type:", type(limit.expression).__name__)
        print("Expression SQL:", limit.expression.sql())
    else:
        print("\nLIMIT: Not found")

    if offset:
        print("\nOFFSET:")
        print("Expression:", offset)
        print("Expression type:", type(offset.expression).__name__)
        print("Expression SQL:", offset.expression.sql())
    else:
        print("\nOFFSET: Not found")
