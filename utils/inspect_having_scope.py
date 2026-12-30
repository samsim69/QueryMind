import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope


query = """
    SELECT customer_id, COUNT(order_id) AS total_orders
    FROM orders
    GROUP BY customer_id
    HAVING customer_name = 'John'
"""

parsed_query = sqlglot.parse_one(query, read="mysql")

print("\nPARSED QUERY")
print("=" * 60)
print(parsed_query)

for scope_number, scope in enumerate(
    traverse_scope(parsed_query), start=1
):
    print("\nSCOPE", scope_number)
    print("=" * 60)

    print("\nScope columns:")
    for column in scope.columns:
        print("-", column.sql())

    print("\nAll columns in scope expression:")
    for column in scope.expression.find_all(exp.Column):
        print("-", column.sql())

    print("\nHAVING expression:")
    having = scope.expression.args.get("having")

    if having:
        print(having.sql())

        print("\nColumns inside HAVING:")
        for column in having.find_all(exp.Column):
            print("-", column.sql())
    else:
        print("No HAVING expression found.")