
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter

from ai.sql_generator import generate_sql
from core.sql_validator import validate_sql
from core.sql_executor import execute_sql
from utils.evaluation.test_cases import TEST_CASES


PROVIDERS = ["gemini", "ollama"]


def normalize_value(value):
    """Normalize numeric values to two decimal places."""

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    return value


def normalize_rows(rows):
    """
    Normalize rows without depending on column names or column order.

    The number of values in each row is preserved.
    """

    normalized = []

    for row in rows:
        values = [
            normalize_value(value)
            for value in row.values()
        ]

        # Sorting makes column order irrelevant.
        values.sort(
            key=lambda value: (
                type(value).__name__,
                repr(value)
            )
        )

        normalized.append(tuple(values))

    return normalized


def rows_match(actual_rows, expected_rows):
    """
    Compare complete result sets.

    - Column aliases do not matter.
    - Column order does not matter.
    - Row order does not matter.
    - Numeric values are compared to two decimal places.
    - All rows and values must match.
    """

    actual = Counter(normalize_rows(actual_rows))
    expected = Counter(normalize_rows(expected_rows))

    return actual == expected


def get_reference_results(test_case):

    reference_sql = test_case["reference_sql"]

    is_valid, message = validate_sql(reference_sql)

    if not is_valid:
        raise ValueError(
            f"Reference SQL validation failed: {message}"
        )

    execution = execute_sql(reference_sql)

    if not execution.get("success"):
        raise RuntimeError(
            f"Reference SQL execution failed: "
            f"{execution.get('error', 'Unknown error')}"
        )

    if execution.get("truncated"):
        raise RuntimeError(
            "Reference SQL returned truncated results."
        )

    return execution["rows"]


def run_provider_test(provider, question, expected_rows):

    result = {
        "generated": False,
        "valid": False,
        "executed": False,
        "accurate": False,
        "truncated": False,
        "sql": None,
        "rows": [],
        "error": None
    }

    try:

        # Step 1: Generate SQL
        sql = generate_sql(question, provider=provider)

        result["sql"] = sql
        result["generated"] = bool(sql and sql.strip())

        if not result["generated"]:
            result["error"] = "No SQL was generated."
            return result

        # Step 2: Validate SQL
        is_valid, message = validate_sql(sql)

        result["valid"] = is_valid

        if not is_valid:
            result["error"] = message
            return result

        # Step 3: Execute SQL
        execution = execute_sql(sql)

        if not execution.get("success"):
            result["error"] = execution.get(
                "error",
                "SQL execution failed."
            )
            return result

        result["executed"] = True
        result["rows"] = execution["rows"]
        result["truncated"] = execution.get("truncated", False)

        # Step 4: Compare against reference results
        if not result["truncated"]:
            result["accurate"] = rows_match(
                result["rows"],
                expected_rows
            )

    except Exception as error:
        result["error"] = str(error)

    return result


def main():

    summary = {
        provider: {
            "generated": 0,
            "valid": 0,
            "executed": 0,
            "accurate": 0
        }
        for provider in PROVIDERS
    }

    matching_results = 0
    comparable_results = 0
    reference_failures = 0

    total = len(TEST_CASES)

    print("\nQUERYMIND EXPANDED AI ACCURACY EVALUATION")
    print("=" * 80)
    print("Total test cases:", total)
    print("Providers:", ", ".join(PROVIDERS))

    for index, test_case in enumerate(TEST_CASES, start=1):

        question = test_case["question"]

        print("\n" + "=" * 80)
        print(f"TEST {index}/{total}: {question}")
        print("=" * 80)

        # Obtain independent expected results
        try:
            expected_rows = get_reference_results(test_case)

            print("\nREFERENCE EXECUTION: SUCCESS")
            print("EXPECTED ROWS:", len(expected_rows))

        except Exception as error:
            reference_failures += 1

            print("\nREFERENCE EXECUTION: FAILED")
            print("ERROR:", error)

            continue

        provider_results = {}

        # Test each AI provider
        for provider in PROVIDERS:

            print(f"\nTESTING {provider.upper()}")
            print("-" * 80)

            result = run_provider_test(
                provider,
                question,
                expected_rows
            )

            provider_results[provider] = result

            for metric in summary[provider]:

                if result[metric]:
                    summary[provider][metric] += 1

            print("SQL GENERATED:", result["generated"])

            if result["sql"]:
                print("\nGENERATED SQL:")
                print(result["sql"])

            print("\nSQL VALID:", result["valid"])
            print("EXECUTION SUCCESS:", result["executed"])
            print("RESULTS TRUNCATED:", result["truncated"])
            print("EXPECTED RESULTS MATCH:", result["accurate"])

            if result["executed"]:

                print("ROWS RETURNED:", len(result["rows"]))

                for row in result["rows"][:3]:
                    print(row)

            if result["error"]:
                print("ERROR:", result["error"])

        # Compare both providers
        gemini = provider_results["gemini"]
        ollama = provider_results["ollama"]

        print("\nPROVIDER CONSISTENCY")
        print("-" * 80)

        if (
            gemini["executed"]
            and ollama["executed"]
            and not gemini["truncated"]
            and not ollama["truncated"]
        ):

            comparable_results += 1

            if rows_match(gemini["rows"], ollama["rows"]):
                matching_results += 1
                print("RESULT COMPARISON: MATCH")
            else:
                print("RESULT COMPARISON: DIFFERENT")

        else:
            print("RESULT COMPARISON: NOT POSSIBLE")

    # Final report
    print("\n" + "=" * 80)
    print("FINAL ACCURACY REPORT")
    print("=" * 80)

    for provider in PROVIDERS:

        stats = summary[provider]

        print(f"\n{provider.upper()}")
        print("-" * 45)

        print(f"SQL generated:       {stats['generated']}/{total}")
        print(f"SQL validated:       {stats['valid']}/{total}")
        print(f"SQL executed:        {stats['executed']}/{total}")
        print(f"Reference matched:   {stats['accurate']}/{total}")

        accuracy = (stats["accurate"] / total) * 100

        print(f"Accuracy score:      {accuracy:.2f}%")

    print("\n" + "=" * 80)
    print("PROVIDER CONSISTENCY REPORT")
    print("=" * 80)

    print(
        f"Matching results: {matching_results}/{comparable_results}"
    )

    if comparable_results:
        consistency = (
            matching_results / comparable_results
        ) * 100

        print(f"Consistency score: {consistency:.2f}%")

    print(f"\nReference failures: {reference_failures}/{total}")
    print("\nEVALUATION COMPLETED")


if __name__ == "__main__":
    main()
