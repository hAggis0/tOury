"""
Database connection and session management
Connects to Supabase PostgreSQL database
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from typing import Generator
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import text
from config import settings


# Get database URL directly - set it here for now

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
DATABASE_URL = settings.DATABASE_URL

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found")

print(DATABASE_URL)

# Create database engine
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,
    pool_pre_ping=True,
    echo=False
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

# Base class for all models
Base = declarative_base()


def get_db() -> Generator:
    """
    Dependency for getting database session
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def create_all_tables():
    """
    Create all tables in the database
    """
    Base.metadata.create_all(bind=engine)


def drop_all_tables():
    """
    Drop all tables from the database
    """
    Base.metadata.drop_all(bind=engine)


def test_connection():
    """
    Test if database connection works
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


def ensure_auth_columns():
    """Add auth columns to profiles table if they do not exist."""
    try:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE profiles ADD COLUMN IF NOT EXISTS email VARCHAR(255)")
            )
            connection.execute(
                text("ALTER TABLE profiles ADD COLUMN IF NOT EXISTS hashed_password VARCHAR(255)")
            )
            connection.execute(
                text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS idx_profiles_email "
                    "ON profiles (email) WHERE email IS NOT NULL"
                )
            )
    except Exception as e:
        print(f"Auth column migration note: {e}")