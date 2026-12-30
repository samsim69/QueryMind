from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database.readonly_connection import readonly_engine

try:
    with readonly_engine.connect() as connection:

        # Test 1: Read data
        result = connection.execute(
            text("SELECT COUNT(*) FROM customers")
        ).scalar()

        print("SELECT test passed!")
        print("Customer records:", result)

        # Test 2: Attempt to modify data
        try:
            connection.execute(
                text("UPDATE customers SET customer_city = 'Test' "
                     "WHERE customer_id = 'invalid_id'")
            )
            connection.commit()

            print("WARNING: UPDATE was allowed!")

        except SQLAlchemyError:
            print("UPDATE test passed!")
            print("MySQL correctly rejected the modification.")

finally:
    readonly_engine.dispose()