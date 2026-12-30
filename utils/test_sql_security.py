
from core.sql_validator import validate_sql


tests = [
    {
        "name": "Valid SELECT with single-line comment",
        "query": """
            SELECT customer_id
            FROM customers
            -- This is a harmless comment
        """,
        "expected": True
    },
    {
        "name": "Valid SELECT with inline comment",
        "query": """
            SELECT customer_id -- customer identifier
            FROM customers
        """,
        "expected": True
    },
    {
        "name": "Valid SELECT with block comment",
        "query": """
            SELECT /* customer information */
                   customer_id
            FROM customers
        """,
        "expected": True
    },
    {
        "name": "Unauthorized table after block comment",
        "query": """
            SELECT *
            FROM /* hidden table reference */ employees
        """,
        "expected": False
    },
    {
        "name": "Multiple statements separated by comment",
        "query": """
            SELECT * FROM customers;
            -- Another statement follows
            DROP TABLE customers
        """,
        "expected": False
    },
    {
        "name": "Blocked function with comment",
        "query": """
            SELECT SLEEP /* delay function */ (10)
        """,
        "expected": False
    },
    {
        "name": "Unauthorized table with comment before name",
        "query": """
            SELECT *
            FROM /* comment */ employees
        """,
        "expected": False
    },
    {
        "name": "Valid query with comment containing blocked keyword",
        "query": """
            SELECT customer_id
            FROM customers
            /* SLEEP, DROP, DELETE are only comments */
        """,
        "expected": True
    },
    {
        "name": "Unauthorized table hidden after line comment",
        "query": """
            SELECT *
            FROM customers
            -- employees is mentioned here
        """,
        "expected": True
    },
    {
        "name": "Multiple statements with trailing comment",
        "query": """
            SELECT * FROM customers;
            /* harmless-looking comment */
            DELETE FROM customers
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
    print("Some SQL security tests need attention.")
else:
    print("All SQL security tests passed!")
