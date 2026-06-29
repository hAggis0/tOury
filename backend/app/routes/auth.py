"""
Authentication endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import create_access_token, login_user, register_user
from app.database import get_db
from app.schemas import ProfileResponse, Token, UserLogin, UserSignup

router = APIRouter(
    prefix="/api/auth",
    tags=["auth"],
)


def _token_response(user) -> Token:
    """Build a JWT token response with serialized user info."""
    return Token(
        access_token=create_access_token(user.id),
        token_type="bearer",
        user=ProfileResponse.model_validate(user),
    )


@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """Register a new user with email and password."""
    try:
        user = register_user(db, user_data.email, user_data.password)
        return _token_response(user)
    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create account. Please try again.",
        )


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token."""
    try:
        user = login_user(db, credentials.email, credentials.password)
        return _token_response(user)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again.",
        )
