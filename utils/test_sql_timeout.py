
import time

from core.sql_executor import execute_sql, MAX_EXECUTION_TIME_MS


query = """
    SELECT
        SUM(
            LENGTH(
                SHA2(
                    CONCAT(
                        c.customer_id,
                        c2.customer_id,
                        c3.customer_id
                    ),
                    256
                )
            )
        ) AS computation_result
    FROM customers c
    CROSS JOIN customers c2
    CROSS JOIN customers c3
"""


print("=" * 60)
print("SQL EXECUTION TIMEOUT TEST")
print("=" * 60)

print("Configured timeout:", MAX_EXECUTION_TIME_MS, "ms")

start_time = time.perf_counter()

result = execute_sql(query)

elapsed_time = time.perf_counter() - start_time

print("Elapsed time:", round(elapsed_time, 2), "seconds")
print("Success:", result["success"])

if result["success"]:
    print("Rows:", result["rows"])
else:
    print("Error:", result["error"])

print("=" * 60)
