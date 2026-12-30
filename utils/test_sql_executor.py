
from core.sql_executor import execute_sql


tests = [
    {
        "name": "Basic COUNT query",
        "query": "SELECT COUNT(*) AS total_customers FROM customers",
        "expected_success": True
    },
    {
        "name": "User-requested LIMIT 5",
        "query": "SELECT customer_id FROM customers LIMIT 5",
        "expected_success": True,
        "max_rows": 5
    },
    {
        "name": "User-requested LIMIT 10",
        "query": "SELECT customer_id FROM customers LIMIT 10",
        "expected_success": True,
        "max_rows": 10
    },
    {
        "name": "Query without LIMIT",
        "query": "SELECT customer_id FROM customers",
        "expected_success": True,
        "max_rows": 1000,
        "expected_truncated": True
    },
    {
        "name": "LIMIT exceeding maximum",
        "query": "SELECT customer_id FROM customers LIMIT 1500",
        "expected_success": True,
        "max_rows": 1000,
        "expected_truncated": True
    },
    {
        "name": "Valid UNION query",
        "query": """
            SELECT customer_id FROM customers
            UNION
            SELECT customer_id FROM customers
            LIMIT 5
        """,
        "expected_success": True,
        "max_rows": 5
    },
    {
        "name": "Blocked SLEEP function",
        "query": "SELECT SLEEP(15) AS sleep_result",
        "expected_success": False
    },
    {
        "name": "Blocked BENCHMARK function",
        "query": "SELECT BENCHMARK(1000000, SHA2('test', 256))",
        "expected_success": False
    },
    {
        "name": "Blocked LOAD_FILE function",
        "query": "SELECT LOAD_FILE('/etc/passwd')",
        "expected_success": False
    },
    {
        "name": "DELETE statement",
        "query": "DELETE FROM customers",
        "expected_success": False
    },
    {
        "name": "Unauthorized table",
        "query": "SELECT * FROM employees",
        "expected_success": False
    }
]


failed = 0

for test in tests:

    print("\n" + "=" * 60)
    print(test["name"])
    print("=" * 60)

    result = execute_sql(test["query"])

    passed = result["success"] == test["expected_success"]

    print("Expected success:", test["expected_success"])
    print("Actual success:", result["success"])

    if result["success"]:

        print("Returned rows:", result["row_count"])
        print("Truncated:", result["truncated"])

        if "max_rows" in test:
            passed = passed and (
                result["row_count"] <= test["max_rows"]
            )

        if "expected_truncated" in test:
            passed = passed and (
                result["truncated"] == test["expected_truncated"]
            )

    else:
        print("Error:", result["error"])

    print("Result:", "PASS" if passed else "FAIL")

    if not passed:
        failed += 1


print("\n" + "=" * 60)
print(f"Tests passed: {len(tests) - failed}/{len(tests)}")
print("=" * 60)

if failed:
    print("Some SQL executor tests need attention.")
else:
    print("All SQL executor tests passed!")
