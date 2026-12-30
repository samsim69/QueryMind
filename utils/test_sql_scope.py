
import sqlglot
from sqlglot.optimizer.scope import traverse_scope


query = """
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(order_id) AS total_orders
    FROM orders
    GROUP BY customer_id
)
SELECT
    c.customer_city,
    co.total_orders
FROM customers c
JOIN customer_orders co
    ON c.customer_id = co.customer_id
WHERE co.total_orders > 1
"""

parsed = sqlglot.parse_one(query, read="mysql")

scopes = traverse_scope(parsed)

print("\nCTE OUTPUT COLUMN ANALYSIS")
print("=" * 60)

for index, scope in enumerate(scopes, start=1):

    print(f"\nScope {index}")
    print("SQL:", scope.expression.sql())

    print("\nExplicit output columns:")
    print(scope.outer_columns)

    print("\nSelected expressions:")

    for selected in scope.expression.selects:
        print(
            "Expression:", selected.sql(),
            "| Output name:", selected.alias_or_name
        )

    print("\nAvailable sources:")

    for name, source in scope.sources.items():
        print(
            name,
            "->",
            type(source).__name__
        )

print("\n" + "=" * 60)
