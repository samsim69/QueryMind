
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv()

# Get database URL
database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError("DATABASE_URL was not found in .env")

# Create database engine
engine = create_engine(database_url)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT DATABASE()"))
        database_name = result.scalar()

        print("Database connection successful!")
        print(f"Connected database: {database_name}")

except Exception as e:
    print("Database connection failed!")
    print(f"Error: {e}")

finally:
    engine.dispose()
