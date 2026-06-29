"""
Authentication utilities
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple
from jose import JWTError, jwt
import bcrypt
from fastapi import Depends, HTTPException, Header, status
from sqlalchemy import text
from sqlalchemy.orm import Session
import uuid

from config import settings
from app.database import get_db
from app.models import Profile


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")


def validate_password(password: str) -> Tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not any(char.isupper() for char in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one number."
    return True, ""


def create_access_token(user_id: uuid.UUID, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = {"sub": str(user_id)}
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> Optional[uuid.UUID]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        return uuid.UUID(user_id)
    except (JWTError, ValueError):
        return None


def get_user_by_email(db: Session, email: str) -> Optional[Profile]:
    return db.query(Profile).filter(Profile.email == email.lower()).first()


def authenticate_user(db: Session, email: str, password: str) -> Optional[Profile]:
    user = get_user_by_email(db, email)
    if not user or not user.hashed_password:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def register_user(db: Session, email: str, password: str) -> Profile:
    normalized_email = email.lower().strip()
    is_valid, message = validate_password(password)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

    if get_user_by_email(db, normalized_email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    username_base = normalized_email.split("@")[0]
    username = username_base
    suffix = 1
    while db.query(Profile).filter(Profile.username == username).first():
        username = f"{username_base}{suffix}"
        suffix += 1

    user_id = uuid.uuid4()
    hashed_password = get_password_hash(password)
    now = datetime.utcnow()

    # Supabase profiles.id FK requires a matching auth.users row
    db.execute(
        text(
            """
            INSERT INTO auth.users (
                id, email, encrypted_password, aud, role, created_at, updated_at
            ) VALUES (
                :id, :email, :encrypted_password, 'authenticated', 'authenticated', :now, :now
            )
            """
        ),
        {
            "id": str(user_id),
            "email": normalized_email,
            "encrypted_password": hashed_password,
            "now": now,
        },
    )

    user = Profile(
        id=user_id,
        email=normalized_email,
        hashed_password=hashed_password,
        username=username,
        full_name=username_base.replace(".", " ").title(),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, email: str, password: str) -> Profile:
    user = authenticate_user(db, email, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return user


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Profile:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing auth header")

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError()
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth header")

    user_id = decode_token(token)
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    user = db.query(Profile).filter(Profile.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


def get_current_user_id(current_user: Profile = Depends(get_current_user)) -> uuid.UUID:
    return current_user.id


def get_optional_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Optional[Profile]:
    if not authorization:
        return None

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
    except ValueError:
        return None

    user_id = decode_token(token)
    if user_id is None:
        return None

    return db.query(Profile).filter(Profile.id == user_id).first()
