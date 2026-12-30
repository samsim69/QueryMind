TEST_CASES = [
    # --------------------------------------------------
    # 1. BASIC COUNTS AND AGGREGATIONS
    # --------------------------------------------------

    {
        "id": 1,
        "category": "Basic Aggregation",
        "question": "How many unique customers are in the database?",
        "reference_sql": """
            SELECT COUNT(DISTINCT customer_unique_id) AS total_customers
            FROM customers
        """
    },
    {
        "id": 2,
        "category": "Basic Aggregation",
        "question": "How many orders are in the database?",
        "reference_sql": """
            SELECT COUNT(DISTINCT order_id) AS total_orders
            FROM orders
        """
    },
    {
        "id": 3,
        "category": "Basic Aggregation",
        "question": "What is the average review score?",
        "reference_sql": """
            SELECT ROUND(AVG(review_score), 4) AS average_review_score
            FROM order_reviews
        """
    },
    {
        "id": 4,
        "category": "Basic Aggregation",
        "question": "What is the total payment value across all orders?",
        "reference_sql": """
            SELECT ROUND(SUM(payment_value), 2) AS total_payment_value
            FROM order_payments
        """
    },
    {
        "id": 5,
        "category": "Basic Aggregation",
        "question": "How many products are listed in the database?",
        "reference_sql": """
            SELECT COUNT(*) AS total_products
            FROM products
        """
    },

    # --------------------------------------------------
    # 2. FILTERING AND SORTING
    # --------------------------------------------------

    {
        "id": 6,
        "category": "Filtering and Sorting",
        "question": "How many orders have been delivered?",
        "reference_sql": """
            SELECT COUNT(*) AS delivered_orders
            FROM orders
            WHERE order_status = 'delivered'
        """
    },
    {
        "id": 7,
        "category": "Filtering and Sorting",
        "question": "How many orders were cancelled?",
        "reference_sql": """
            SELECT COUNT(*) AS cancelled_orders
            FROM orders
            WHERE order_status = 'canceled'
        """
    },
    {
        "id": 8,
        "category": "Filtering and Sorting",
        "question": "What are the five most common payment methods?",
        "reference_sql": """
            SELECT
                payment_type,
                COUNT(DISTINCT order_id) AS total_orders
            FROM order_payments
            GROUP BY payment_type
            ORDER BY total_orders DESC
            LIMIT 5
        """
    },
    {
        "id": 9,
        "category": "Filtering and Sorting",
        "question": "What are the ten most expensive products based on their average item price?",
        "reference_sql": """
            SELECT
                product_id,
                ROUND(AVG(price), 2) AS average_price
            FROM order_items
            GROUP BY product_id
            ORDER BY average_price DESC
            LIMIT 10
        """
    },
    {
        "id": 10,
        "category": "Filtering and Sorting",
        "question": "Which five Brazilian states have the most customers?",
        "reference_sql": """
            SELECT
                customer_state,
                COUNT(DISTINCT customer_unique_id) AS total_customers
            FROM customers
            GROUP BY customer_state
            ORDER BY total_customers DESC
            LIMIT 5
        """
    },

    # --------------------------------------------------
    # 3. JOINS AND RELATIONSHIPS
    # --------------------------------------------------

    {
        "id": 11,
        "category": "Joins",
        "question": "What are the top ten product categories by total sales?",
        "reference_sql": """
            SELECT
                pct.product_category_name_english AS product_category,
                ROUND(SUM(oi.price), 2) AS total_sales
            FROM products p
            JOIN order_items oi
                ON p.product_id = oi.product_id
            JOIN product_category_translation pct
                ON p.product_category_name = pct.product_category_name
            GROUP BY pct.product_category_name_english
            ORDER BY total_sales DESC
            LIMIT 10
        """
    },
    {
        "id": 12,
        "category": "Joins",
        "question": "Who are the ten highest-paying customers?",
        "reference_sql": """
            SELECT
                c.customer_unique_id,
                ROUND(SUM(op.payment_value), 2) AS total_paid
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            JOIN order_payments op
                ON o.order_id = op.order_id
            GROUP BY c.customer_unique_id
            ORDER BY total_paid DESC
            LIMIT 10
        """
    },
    {
        "id": 13,
        "category": "Joins",
        "question": "Which ten sellers have the highest total item sales?",
        "reference_sql": """
            SELECT
                s.seller_id,
                ROUND(SUM(oi.price), 2) AS total_sales
            FROM sellers s
            JOIN order_items oi
                ON s.seller_id = oi.seller_id
            GROUP BY s.seller_id
            ORDER BY total_sales DESC
            LIMIT 10
        """
    },
    {
        "id": 14,
        "category": "Joins",
        "question": "What is the average review score for each order status?",
        "reference_sql": """
            SELECT
                o.order_status,
                ROUND(AVG(r.review_score), 4) AS average_review_score
            FROM orders o
            JOIN order_reviews r
                ON o.order_id = r.order_id
            GROUP BY o.order_status
            ORDER BY average_review_score DESC
        """
    },
    {
        "id": 15,
        "category": "Joins",
        "question": "What are the five cities with the most sellers?",
        "reference_sql": """
            SELECT
                seller_city,
                COUNT(*) AS total_sellers
            FROM sellers
            GROUP BY seller_city
            ORDER BY total_sellers DESC
            LIMIT 5
        """
    },

    # --------------------------------------------------
    # 4. CUSTOMER AND SALES ANALYSIS
    # --------------------------------------------------

    {
        "id": 16,
        "category": "Customer Analysis",
        "question": "How many orders has each customer placed? Show the ten customers with the most orders.",
        "reference_sql": """
            SELECT
                c.customer_unique_id,
                COUNT(DISTINCT o.order_id) AS total_orders
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_unique_id
            ORDER BY total_orders DESC
            LIMIT 10
        """
    },
    {
        "id": 17,
        "category": "Customer Analysis",
        "question": "What is the total sales value for each payment method?",
        "reference_sql": """
            SELECT
                payment_type,
                ROUND(SUM(payment_value), 2) AS total_paid
            FROM order_payments
            GROUP BY payment_type
            ORDER BY total_paid DESC
        """
    },
    {
        "id": 18,
        "category": "Customer Analysis",
        "question": "Which five product categories have the most products?",
        "reference_sql": """
            SELECT
                pct.product_category_name_english AS product_category,
                COUNT(*) AS total_products
            FROM products p
            JOIN product_category_translation pct
                ON p.product_category_name = pct.product_category_name
            GROUP BY pct.product_category_name_english
            ORDER BY total_products DESC
            LIMIT 5
        """
    },
    {
        "id": 19,
        "category": "Customer Analysis",
        "question": "What is the average payment installment count for each payment method?",
        "reference_sql": """
            SELECT
                payment_type,
                ROUND(AVG(payment_installments), 2) AS average_installments
            FROM order_payments
            GROUP BY payment_type
            ORDER BY average_installments DESC
        """
    },
    {
        "id": 20,
        "category": "Customer Analysis",
        "question": "What are the five states with the highest average customer review scores?",
        "reference_sql": """
            SELECT
                c.customer_state,
                ROUND(AVG(r.review_score), 4) AS average_review_score
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            JOIN order_reviews r
                ON o.order_id = r.order_id
            GROUP BY c.customer_state
            ORDER BY average_review_score DESC
            LIMIT 5
        """
    },

    # --------------------------------------------------
    # 5. ADVANCED SQL AND DATE ANALYSIS
    # --------------------------------------------------

    {
        "id": 21,
        "category": "Date Analysis",
        "question": "How many orders were placed in each year?",
        "reference_sql": """
            SELECT
                YEAR(order_purchase_timestamp) AS order_year,
                COUNT(*) AS total_orders
            FROM orders
            GROUP BY YEAR(order_purchase_timestamp)
            ORDER BY order_year
        """
    },
    {
        "id": 22,
        "category": "Date Analysis",
        "question": "How many orders were placed in each month of 2018?",
        "reference_sql": """
            SELECT
                DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS order_month,
                COUNT(*) AS total_orders
            FROM orders
            WHERE YEAR(order_purchase_timestamp) = 2018
            GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')
            ORDER BY order_month
        """
    },
    {
        "id": 23,
        "category": "Advanced SQL",
        "question": "Show the customer IDs and their order counts for customers who have placed more than five orders.",
        "reference_sql": """
            SELECT
                c.customer_unique_id,
                COUNT(DISTINCT o.order_id) AS total_orders
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_unique_id
            HAVING COUNT(DISTINCT o.order_id) > 5
            ORDER BY total_orders DESC
        """
    },
    {
        "id": 24,
        "category": "Advanced SQL",
        "question": "Which are the ten products with the highest average item price, considering only products whose average item price is higher than the overall average?",
        "reference_sql": """
            SELECT
                product_id,
                ROUND(AVG(price), 2) AS average_price
            FROM order_items
            GROUP BY product_id
            HAVING AVG(price) > (
                SELECT AVG(price)
                FROM order_items
            )
            ORDER BY average_price DESC
            LIMIT 10
        """
    },
    {
        "id": 25,
        "category": "Advanced SQL",
        "question": "What are the top ten customers by total payment value, considering only delivered orders?",
        "reference_sql": """
            SELECT
                c.customer_unique_id,
                ROUND(SUM(op.payment_value), 2) AS total_paid
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            JOIN order_payments op
                ON o.order_id = op.order_id
            WHERE o.order_status = 'delivered'
            GROUP BY c.customer_unique_id
            ORDER BY total_paid DESC
            LIMIT 10
        """
    }
]