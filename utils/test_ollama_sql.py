from ai.provider_config import AI_PROVIDER
from ai.sql_generator import generate_sql
from core.sql_validator import validate_sql
from core.sql_executor import execute_sql


questions = [
    "How many customers are in the database?",
    "What are the top 10 product categories by total sales?"
]


print("\nACTIVE AI PROVIDER:", AI_PROVIDER.upper())


for question in questions:

    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    # Step 1: Generate SQL
    sql = generate_sql(question)

    print("\nGENERATED SQL:")
    print("-" * 70)
    print(sql)

    # Step 2: Validate SQL
    is_valid, message = validate_sql(sql)

    print("\nVALIDATION:")
    print("Valid:", is_valid)
    print("Message:", message)

    if not is_valid:
        print("\nExecution skipped because validation failed.")
        continue

    # Step 3: Execute SQL safely
    result = execute_sql(sql)

    print("\nEXECUTION RESULT:")
    print("-" * 70)

    if result["success"]:

        print("Success: True")
        print("Rows returned:", result["row_count"])
        print("Truncated:", result["truncated"])
        print("\nColumns:", result["columns"])

        for row in result["rows"][:10]:
            print(row)

    else:

        print("Success: False")
        print("Error:", result["error"])


print("\n" + "=" * 70)
print("UNIFIED AI SQL TESTING COMPLETED")
print("=" * 70)