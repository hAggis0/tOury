"""
Place Tags endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import PlaceTag, Place
from app.schemas import PlaceTagResponse, PlaceTagCreate
from typing import List

router = APIRouter(
    prefix="/api/place-tags",
    tags=["place-tags"],
)


@router.get("/place/{place_id}", response_model=List[PlaceTagResponse])
def get_place_tags(
    place_id: int,
    db: Session = Depends(get_db)
):
    """Get all tags for a place"""
    
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    tags = db.query(PlaceTag).filter(PlaceTag.place_id == place_id).all()
    return tags


@router.post("/", response_model=PlaceTagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(
    tag: PlaceTagCreate,
    db: Session = Depends(get_db)
):
    """Add a tag to a place"""
    
    place = db.query(Place).filter(Place.id == tag.place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    # Check if tag already exists for this place
    existing = db.query(PlaceTag).filter(
        (PlaceTag.place_id == tag.place_id) &
        (PlaceTag.tag == tag.tag)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tag already exists for this place"
        )
    
    db_tag = PlaceTag(**tag.dict())
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)
    
    return db_tag


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db)
):
    """Delete a tag"""
    db_tag = db.query(PlaceTag).filter(PlaceTag.id == tag_id).first()
    
    if not db_tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    db.delete(db_tag)
    db.commit()
    
    return None


@router.get("/search/{tag_name}")
def search_by_tag(
    tag_name: str,
    db: Session = Depends(get_db)
):
    """Get all places with a specific tag"""
    tags = db.query(PlaceTag).filter(PlaceTag.tag.ilike(f"%{tag_name}%")).all()
    place_ids = [tag.place_id for tag in tags]
    
    places = db.query(Place).filter(Place.id.in_(place_ids)).all()
    return places