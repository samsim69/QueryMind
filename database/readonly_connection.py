import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

READONLY_DATABASE_URL = os.getenv("READONLY_DATABASE_URL")

if not READONLY_DATABASE_URL:
    raise ValueError("READONLY_DATABASE_URL not found in .env")

readonly_engine = create_engine(
    READONLY_DATABASE_URL,
    pool_pre_ping=True
)

ReadOnlySessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=readonly_engine
)


def get_readonly_db():
    db = ReadOnlySessionLocal()
    try:
        yield db
    finally:
        db.close()