
from core.sql_validator import validate_sql


test_queries = [
    # Basic valid queries
    ("SELECT * FROM customers", True),
    ("SELECT COUNT(*) FROM orders", True),
    ("SELECT customer_id FROM customers", True),

    # Table aliases and joins
    ("SELECT c.customer_city FROM customers c", True),
    (
        "SELECT c.customer_id, o.order_status "
        "FROM customers c "
        "JOIN orders o ON c.customer_id = o.customer_id",
        True
    ),

    # Invalid table columns
    ("SELECT customer_name FROM customers", False),
    ("SELECT c.customer_name FROM customers c", False),
    ("SELECT o.customer_city FROM orders o", False),

    # Unknown alias
    ("SELECT x.customer_id FROM customers c", False),

    # Ambiguous column
    (
        "SELECT customer_id "
        "FROM customers c "
        "JOIN orders o ON c.customer_id = o.customer_id",
        False
    ),

    # Valid CTE
    (
        """
        WITH customer_orders AS (
            SELECT customer_id, COUNT(order_id) AS total_orders
            FROM orders
            GROUP BY customer_id
        )
        SELECT co.total_orders
        FROM customer_orders co
        """,
        True
    ),

    # Invalid CTE output column
    (
        """
        WITH customer_orders AS (
            SELECT customer_id, COUNT(order_id) AS total_orders
            FROM orders
            GROUP BY customer_id
        )
        SELECT co.customer_name
        FROM customer_orders co
        """,
        False
    ),

    # Valid nested subquery
    (
        """
        SELECT x.customer_city
        FROM (
            SELECT customer_city
            FROM customers
        ) x
        """,
        True
    ),

    # Invalid nested subquery output column
    (
        """
        SELECT x.customer_name
        FROM (
            SELECT customer_city
            FROM customers
        ) x
        """,
        False
    ),

    # Invalid SQL operations
    ("DELETE FROM customers", False),
    ("DROP TABLE orders", False),
    ("UPDATE customers SET customer_city = 'Delhi'", False),

    # Multiple statements
    ("SELECT * FROM orders; DROP TABLE customers", False),

    # Unauthorized table and database
    ("SELECT * FROM employees", False),
    ("SELECT * FROM another_database.customers", False),

    # Locking query
    ("SELECT * FROM orders FOR UPDATE", False),

    # Blocked functions
    ("SELECT SLEEP(15)", False),
    ("SELECT BENCHMARK(1000000, SHA2('test', 256))", False),
    ("SELECT LOAD_FILE('/etc/passwd')", False),
]


for query, expected in test_queries:

    is_valid, message = validate_sql(query)

    print("\nQuery:", query.strip())
    print("Expected:", expected)
    print("Valid:", is_valid)
    print("Message:", message)

    assert is_valid == expected, (
        f"Test failed! Expected {expected}, got {is_valid}"
    )


print("\n" + "=" * 50)
print("All", len(test_queries), "tests passed!")
