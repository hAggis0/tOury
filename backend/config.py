"""
Configuration settings for tOury Tourism API
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings"""
    
    # App info
    APP_NAME = "tOury "
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres.ofxaogzkefizudratfln:QyUlQd5aRpOy77PV@aws-1-eu-west-2.pooler.supabase.com:6543/postgres")
    
    # JWT
    JWT_SECRET = os.getenv("JWT_SECRET", "super12345678slow")
    JWT_ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    
    # CORS
    CORS_ORIGINS = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "*"  # Allow all for development
    ]

settings = Settings()