"""
Favorites (Bookmarks) endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Favorite, Place
from app.schemas import FavoriteResponse, PlaceResponse
from app.auth import get_current_user_id
from typing import List
import uuid

router = APIRouter(
    prefix="/api/favorites",
    tags=["favorites"],
)


@router.get("/", response_model=List[PlaceResponse])
def get_user_favorites(
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Get all places favorited by current user"""
    favorites = db.query(Favorite).filter(Favorite.user_id == current_user).all()
    places = [fav.place for fav in favorites]
    return places


@router.post("/{place_id}", status_code=status.HTTP_201_CREATED)
def add_favorite(
    place_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Add place to favorites"""
    
    # Verify place exists
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    # Check if already favorited
    existing = db.query(Favorite).filter(
        (Favorite.user_id == current_user) &
        (Favorite.place_id == place_id)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already in favorites"
        )
    
    # Create favorite
    favorite = Favorite(user_id=current_user, place_id=place_id)
    db.add(favorite)
    db.commit()
    db.refresh(favorite)
    
    return {"message": "Added to favorites", "favorite_id": favorite.id}


@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    place_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Remove place from favorites"""
    favorite = db.query(Favorite).filter(
        (Favorite.user_id == current_user) &
        (Favorite.place_id == place_id)
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="Not in favorites")
    
    db.delete(favorite)
    db.commit()
    
    return None


@router.get("/check/{place_id}")
def check_favorite(
    place_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Check if place is in user's favorites"""
    favorite = db.query(Favorite).filter(
        (Favorite.user_id == current_user) &
        (Favorite.place_id == place_id)
    ).first()
    
    return {"is_favorite": favorite is not None}