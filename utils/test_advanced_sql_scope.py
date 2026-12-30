
from core.sql_validator import validate_sql


tests = [
    {
        "name": "Valid basic LIMIT",
        "query": """
            SELECT customer_id, customer_city
            FROM customers
            LIMIT 10
        """,
        "expected": True
    },
    {
        "name": "Valid LIMIT with OFFSET",
        "query": """
            SELECT customer_id, customer_city
            FROM customers
            LIMIT 10 OFFSET 20
        """,
        "expected": True
    },
    {
        "name": "Valid MySQL LIMIT offset, count",
        "query": """
            SELECT customer_id, customer_city
            FROM customers
            LIMIT 20, 10
        """,
        "expected": True
    },
    {
        "name": "Valid LIMIT with ORDER BY",
        "query": """
            SELECT customer_id, customer_city
            FROM customers
            ORDER BY customer_city
            LIMIT 5
        """,
        "expected": True
    },
    {
        "name": "Invalid column with LIMIT",
        "query": """
            SELECT customer_name
            FROM customers
            LIMIT 10
        """,
        "expected": False
    },
    {
        "name": "Negative LIMIT",
        "query": """
            SELECT customer_id
            FROM customers
            LIMIT -10
        """,
        "expected": False
    },
    {
        "name": "Negative OFFSET",
        "query": """
            SELECT customer_id
            FROM customers
            LIMIT 10 OFFSET -5
        """,
        "expected": False
    },
    {
        "name": "Invalid LIMIT expression",
        "query": """
            SELECT customer_id
            FROM customers
            LIMIT 'ten'
        """,
        "expected": False
    }
]


failed = 0

for test in tests:

    valid, message = validate_sql(test["query"])
    passed = valid == test["expected"]

    print("\n" + "=" * 60)
    print(test["name"])
    print("=" * 60)

    print("Expected:", test["expected"])
    print("Actual:", valid)
    print("Message:", message)
    print("Result:", "PASS" if passed else "FAIL")

    if not passed:
        failed += 1


print("\n" + "=" * 60)
print(f"Tests passed: {len(tests) - failed}/{len(tests)}")
print("=" * 60)

if failed:
    print("Some LIMIT / OFFSET tests need attention.")
else:
    print("All LIMIT / OFFSET tests passed!")
