
from utils.evaluation.test_cases import TEST_CASES
from core.sql_validator import validate_sql
from core.sql_executor import execute_sql


def run_reference_queries():

    passed = 0
    failed = 0

    print("\nQUERYMIND REFERENCE SQL EXECUTION")
    print("=" * 70)

    for test_case in TEST_CASES:

        test_id = test_case["id"]
        question = test_case["question"]
        sql = test_case["reference_sql"]

        print(f"\nTEST {test_id}: {question}")
        print("-" * 70)

        # Step 1: Validate SQL
        is_valid, validation_message = validate_sql(sql)

        if not is_valid:
            print("VALIDATION FAILED:", validation_message)
            failed += 1
            continue

        # Step 2: Execute SQL
        result = execute_sql(sql)

        if not result.get("success"):
            print("EXECUTION FAILED:", result.get("error", "Unknown error"))
            failed += 1
            continue

        passed += 1

        print("EXECUTION: SUCCESS")
        print("ROWS RETURNED:", result.get("row_count", 0))
        print("TRUNCATED:", result.get("truncated", False))

        # Display up to three rows as a preview
        rows = result.get("rows", [])

        print("\nRESULT PREVIEW:")

        for row in rows[:3]:
            print(row)

        if len(rows) > 3:
            print(f"... and {len(rows) - 3} more rows")

    print("\n" + "=" * 70)
    print("REFERENCE SQL EXECUTION SUMMARY")
    print("=" * 70)

    print(f"Successful: {passed}/{len(TEST_CASES)}")
    print(f"Failed: {failed}/{len(TEST_CASES)}")

    if failed == 0:
        print("\nAll reference queries executed successfully.")
    else:
        print("\nSome reference queries failed execution.")

    return failed == 0


if __name__ == "__main__":
    run_reference_queries()
