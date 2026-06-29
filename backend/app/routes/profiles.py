"""
User Profiles endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Profile
from app.schemas import ProfileResponse, ProfileCreate, ProfileUpdate
from app.auth import get_current_user, get_current_user_id
import uuid

router = APIRouter(
    prefix="/api/profiles",
    tags=["profiles"],
)


@router.get("/me", response_model=ProfileResponse)
def get_my_profile(current_user: Profile = Depends(get_current_user)):
    """Get current authenticated user's profile."""
    return current_user


@router.get("/{user_id}", response_model=ProfileResponse)
def get_profile(
    user_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """Get user profile"""
    profile = db.query(Profile).filter(Profile.id == user_id).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return profile


@router.get("/username/{username}", response_model=ProfileResponse)
def get_profile_by_username(
    username: str,
    db: Session = Depends(get_db)
):
    """Get user profile by username"""
    profile = db.query(Profile).filter(Profile.username == username).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    
    return profile


@router.post("/", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    profile: ProfileCreate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Create/complete user profile"""
    
    # Check if profile already exists
    existing = db.query(Profile).filter(Profile.id == current_user).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists"
        )
    
    # Check if username is taken
    if profile.username:
        username_taken = db.query(Profile).filter(
            Profile.username == profile.username
        ).first()
        if username_taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )
    
    db_profile = Profile(id=current_user, **profile.dict())
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    
    return db_profile


@router.put("/me", response_model=ProfileResponse)
def update_profile(
    profile_update: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Update current user's profile"""
    db_profile = db.query(Profile).filter(Profile.id == current_user).first()
    
    if not db_profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    # Check if new username is taken (if changed)
    if profile_update.username and profile_update.username != db_profile.username:
        existing = db.query(Profile).filter(
            Profile.username == profile_update.username
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )
    
    update_data = profile_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_profile, field, value)
    
    db.commit()
    db.refresh(db_profile)
    
    return db_profile


@router.get("/me/profile", response_model=ProfileResponse)
def get_current_profile(
    current_user: Profile = Depends(get_current_user)
):
    """Get current user's profile (legacy path)."""
    return current_user
