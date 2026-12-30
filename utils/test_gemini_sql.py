
from ai.sql_generator import generate_sql
from core.sql_validator import validate_sql
from core.sql_executor import execute_sql


TEST_QUESTIONS = [
    "How many customers are in the database?",
    "What are the top 10 product categories by total sales?",
    "Who are our highest-paying customers?",
    "Which payment methods are used most frequently?",
    "What is the average review score?"
]


def main():

    provider = "gemini"

    print("\nACTIVE AI PROVIDER:", provider.upper())
    print("=" * 70)

    passed = 0
    failed = 0

    for question in TEST_QUESTIONS:

        print("\nQUESTION:", question)
        print("-" * 70)

        try:
            # Generate SQL
            sql = generate_sql(question, provider=provider)

            print("\nGENERATED SQL:")
            print(sql)

            # Validate SQL
            is_valid, validation_message = validate_sql(sql)

            print("\nVALIDATION:")
            print("Valid:", is_valid)
            print("Message:", validation_message)

            if not is_valid:
                failed += 1
                continue

            # Execute SQL
            result = execute_sql(sql)

            print("\nEXECUTION RESULT:")
            print("Success:", result["success"])

            if not result["success"]:
                print("Error:", result.get("error"))
                failed += 1
                continue

            print("Rows returned:", result["row_count"])
            print("Truncated:", result["truncated"])

            # Display up to five result rows
            for row in result["rows"][:5]:
                print(row)

            passed += 1

        except Exception as error:

            failed += 1
            print("\nTEST FAILED:", str(error))

    print("\n" + "=" * 70)
    print("GEMINI SQL TESTING COMPLETED")
    print("=" * 70)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Total:", len(TEST_QUESTIONS))


if __name__ == "__main__":
    main()
