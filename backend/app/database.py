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

# Get database URL directly - set it here for now
DATABASE_URL = "postgresql://postgres:Haggi%242026@db.ofxaogzkefizudratfln.supabase.co:5432/postgres"

print(f"Connecting to database: {DATABASE_URL[:50]}...")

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
            connection.execute("SELECT 1")
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False