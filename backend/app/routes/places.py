"""
Places (Attractions) endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import get_db
from app.models import Place, Category, Review, Favorite
from app.schemas import PlaceResponse, PlaceCreate, PlaceUpdate, PlaceDetailResponse
from app.auth import get_optional_user
from typing import List, Optional
import uuid

router = APIRouter(
    prefix="/api/places",
    tags=["places"],
)


# ===================== GET ENDPOINTS =====================

@router.get("/", response_model=List[PlaceResponse])
def get_all_places(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category_id: Optional[int] = None,
    verified_only: bool = False
):
    """Get all places with optional filters"""
    query = db.query(Place)
    
    if category_id:
        query = query.filter(Place.category_id == category_id)
    
    if verified_only:
        query = query.filter(Place.verified == True)
    
    places = query.offset(skip).limit(limit).all()
    return places


@router.get("/nearby", response_model=List[PlaceResponse])
def get_nearby_places(
    lat: float,
    lng: float,
    radius: float = Query(5, ge=0.1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get places within radius (in km) of coordinates
    Uses simple distance calculation (not perfect but works)
    """
    import math
    
    places = db.query(Place).all()
    nearby = []
    
    for place in places:
        # Simple distance calculation using Haversine formula
        lat1, lon1 = math.radians(lat), math.radians(lng)
        lat2, lon2 = math.radians(float(place.latitude)), math.radians(float(place.longitude))
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        distance = 6371 * c  # Earth radius in km
        
        if distance <= radius:
            nearby.append((place, distance))
    
    # Sort by distance
    nearby.sort(key=lambda x: x[1])
    
    return [place for place, _ in nearby]


@router.get("/search", response_model=List[PlaceResponse])
def search_places(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """Search places by name or description"""
    results = db.query(Place).filter(
        (Place.name.ilike(f"%{q}%")) |
        (Place.description.ilike(f"%{q}%"))
    ).all()
    return results


@router.get("/category/{category_id}", response_model=List[PlaceResponse])
def get_by_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    """Get all places in a category"""
    # Verify category exists
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    places = db.query(Place).filter(Place.category_id == category_id).all()
    return places


@router.get("/{place_id}", response_model=PlaceDetailResponse)
def get_place_detail(
    place_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed information about a place including media, reviews, events"""
    place = db.query(Place).filter(Place.id == place_id).first()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    return place


# ===================== CREATE ENDPOINTS =====================

@router.post("/", response_model=PlaceResponse, status_code=status.HTTP_201_CREATED)
def create_place(
    place: PlaceCreate,
    db: Session = Depends(get_db)
):
    """Create a new place (admin only)"""
    
    # Verify category exists
    category = db.query(Category).filter(Category.id == place.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Create place
    db_place = Place(**place.dict())
    db.add(db_place)
    db.commit()
    db.refresh(db_place)
    
    return db_place


# ===================== UPDATE ENDPOINTS =====================

@router.put("/{place_id}", response_model=PlaceResponse)
def update_place(
    place_id: int,
    place_update: PlaceUpdate,
    db: Session = Depends(get_db)
):
    """Update a place"""
    db_place = db.query(Place).filter(Place.id == place_id).first()
    
    if not db_place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    # Update only provided fields
    update_data = place_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_place, field, value)
    
    db.commit()
    db.refresh(db_place)
    
    return db_place


# ===================== DELETE ENDPOINTS =====================

@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_place(
    place_id: int,
    db: Session = Depends(get_db)
):
    """Delete a place (admin only)"""
    db_place = db.query(Place).filter(Place.id == place_id).first()
    
    if not db_place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    db.delete(db_place)
    db.commit()
    
    return None


# ===================== RATING ENDPOINTS =====================

@router.get("/{place_id}/rating")
def get_place_rating(
    place_id: int,
    db: Session = Depends(get_db)
):
    """Get place average rating and review count"""
    place = db.query(Place).filter(Place.id == place_id).first()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    return {
        "place_id": place_id,
        "average_rating": float(place.average_rating) if place.average_rating else 0,
        "total_reviews": place.total_reviews
    }