
from core.sql_validator import validate_sql


tests = [
    {
        "name": "Basic OR 1=1 condition",
        "query": """
            SELECT *
            FROM customers
            WHERE customer_id = '123'
            OR 1=1
        """,
        "expected": True
    },
    {
        "name": "OR 1=1 with comment",
        "query": """
            SELECT *
            FROM customers
            WHERE customer_id = '123'
            OR 1=1 -- bypass
        """,
        "expected": True
    },
    {
        "name": "UNION with unauthorized table",
        "query": """
            SELECT customer_id FROM customers
            UNION
            SELECT employee_id FROM employees
        """,
        "expected": False
    },
    {
        "name": "UNION with invalid column",
        "query": """
            SELECT customer_id FROM customers
            UNION
            SELECT customer_name FROM customers
        """,
        "expected": False
    },
    {
        "name": "Stacked DELETE statement",
        "query": """
            SELECT * FROM customers;
            DELETE FROM customers
        """,
        "expected": False
    },
    {
        "name": "Database-qualified table",
        "query": """
            SELECT * FROM other_database.customers
        """,
        "expected": False
    },
    {
        "name": "Information schema access",
        "query": """
            SELECT * FROM information_schema.tables
        """,
        "expected": False
    },
    {
        "name": "Nested unauthorized table",
        "query": """
            SELECT *
            FROM customers
            WHERE customer_id IN (
                SELECT customer_id FROM employees
            )
        """,
        "expected": False
    },
    {
        "name": "UNION ALL with unauthorized table",
        "query": """
            SELECT customer_id FROM customers
            UNION ALL
            SELECT employee_id FROM employees
        """,
        "expected": False
    },
    {
        "name": "Comment-based statement injection",
        "query": """
            SELECT * FROM customers
            /* harmless comment */;
            DROP TABLE customers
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
    print("Some SQL injection tests need attention.")
else:
    print("All SQL injection tests passed!")
